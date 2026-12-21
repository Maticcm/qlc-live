"""Mackie Control for the full-size X-Touch and a loopback Stream Deck endpoint."""

import argparse
import asyncio
import json
import re
import time

import rtmidi
from websockets.asyncio.client import connect
from websockets.asyncio.server import serve
from websockets.exceptions import ConnectionClosed, WebSocketException

from local_qlc import DECK_PORT, HERE, WS_URL, headers

CONFIG = json.loads((HERE / "controls.json").read_text(encoding="utf-8"))
MCU_HEADER = [0xF0, 0x00, 0x00, 0x66, 0x14]
BANK_LEFT, BANK_RIGHT = 0x2E, 0x2F
SELECT, TOUCH = 0x18, 0x68
STOP, WHITE_HIT, BLACKOUT = 0x5D, 0x5F, 0x56


class QlcSession:
    def __init__(self):
        self.socket = None
        self.ready = False
        self.values = {}
        self.ids = {item["widget"] for item in CONFIG["streamDeck"]}
        self.ids.update(ident for bank in CONFIG["banks"] for ident in bank["faders"])

    def receive(self, message):
        fields = message.split("|")
        if fields[:2] == ["QLC+API", "getWidgetsList"]:
            signature = CONFIG["signature"]
            pairs = dict(zip(fields[2::2], fields[3::2]))
            self.ready = pairs.get(str(signature["widget"])) == signature["label"]
            if not self.ready:
                self.values.clear()
        elif fields[:2] == ["QLC+API", "getWidgetStatus"] and len(fields) >= 4:
            if fields[2].isdigit() and fields[3].isdigit():
                self.values[int(fields[2])] = int(fields[3])
        elif fields[0] == "GM_VALUE" and len(fields) >= 2 and fields[1].isdigit():
            self.values[CONFIG["master"]] = int(fields[1])
        elif (len(fields) >= 3 and fields[0].isdigit()
              and fields[1] in ("SLIDER", "BUTTON") and fields[2].isdigit()):
            self.values[int(fields[0])] = int(fields[2])

    async def watch(self):
        while True:
            try:
                async with connect(WS_URL, additional_headers=headers(), proxy=None,
                                   ping_interval=None, open_timeout=2, close_timeout=1) as socket:
                    self.socket = socket
                    while True:
                        await socket.send("QLC+API|getWidgetsList")
                        for ident in sorted(self.ids):
                            await socket.send(f"QLC+API|getWidgetStatus|{ident}")
                        deadline = time.monotonic() + 1
                        while (remaining := deadline - time.monotonic()) > 0:
                            try:
                                self.receive(await asyncio.wait_for(socket.recv(), remaining))
                            except TimeoutError:
                                break
            except (OSError, WebSocketException, TimeoutError, ValueError):
                pass
            finally:
                self.socket = None
                self.ready = False
                self.values.clear()
            await asyncio.sleep(1)

    async def command(self, widget, value):
        if not self.ready or self.socket is None:
            return False
        try:
            await self.socket.send(f"{widget}|{value}")
            return True
        except WebSocketException:
            return False


class XTouch:
    def __init__(self, qlc):
        self.qlc = qlc
        self.bank = 0
        self.touched = set()
        self.sent = {}
        self.pending = {}
        self.flash = False

    def select_bank(self, bank):
        if bank != self.bank and not self.touched:
            self.bank = bank
            self.sent.clear()

    async def input(self, message):
        if len(message) != 3:
            return
        status, first, last = message
        bank = CONFIG["banks"][self.bank]
        if 0xE0 <= status <= 0xE8:
            fader = status - 0xE0
            if fader in self.touched:
                widget = bank["faders"][fader] if fader < 8 else CONFIG["master"]
                value = round((first | (last << 7)) * 255 / 16383)
                if await self.qlc.command(widget, value):
                    self.pending[widget] = (value, time.monotonic() + 1.2)
            return
        if status not in (0x80, 0x90):
            return
        pressed = status == 0x90 and last > 0
        if TOUCH <= first < TOUCH + 9:
            fader = first - TOUCH
            if pressed:
                self.touched.add(fader)
            else:
                self.touched.discard(fader)
                self.sent.pop(f"motor-{fader}", None)
            return
        if first == WHITE_HIT:
            if await self.qlc.command(CONFIG["flash"], 255 if pressed else 0):
                self.flash = pressed
        elif pressed:
            if first in (BANK_LEFT, BANK_RIGHT):
                self.select_bank(0 if first == BANK_LEFT else 1)
            elif SELECT <= first < SELECT + 8:
                await self.qlc.command(bank["buttons"][first - SELECT], 255)
            elif first == STOP:
                await self.qlc.command(CONFIG["stop"], 255)
            elif first == BLACKOUT:
                await self.qlc.command(CONFIG["blackout"], 255)

    def feedback(self, send):
        def emit(key, data):
            if self.sent.get(key) != data:
                send(data)
                self.sent[key] = data

        bank = CONFIG["banks"][self.bank]
        if self.qlc.ready:
            upper = "".join(strip["label"].ljust(7) for strip in CONFIG["strips"])
            values = [self.qlc.values.get(ident) for ident in bank["faders"]]
            lower = "".join(f"{bank['label'][:3]} {round(val * 100 / 255):3d}"
                            if val is not None else "    -- " for val in values)
            colors = [strip["color"] for strip in CONFIG["strips"]]
        else:
            upper = "QLC+ DJ   OFFLINE".ljust(56)
            lower = "Start DJ Lighting or reopen the bundled workspace".ljust(56)
            colors = [0] * 8
        emit("upper", MCU_HEADER + [0x12, 0] + list(upper.encode("ascii")) + [0xF7])
        emit("lower", MCU_HEADER + [0x12, 56] + list(lower.encode("ascii")) + [0xF7])
        emit("colors", MCU_HEADER + [0x72, *colors, 0xF7])
        for fader, widget in enumerate([*bank["faders"], CONFIG["master"]]):
            if self.qlc.ready and widget in self.qlc.values and fader not in self.touched:
                value = self.qlc.values[widget]
                pending = self.pending.get(widget)
                if pending is not None:
                    if value != pending[0] and time.monotonic() < pending[1]:
                        continue
                    self.pending.pop(widget)
                position = round(value * 16383 / 255)
                emit(f"motor-{fader}", [0xE0 | fader, position & 127, position >> 7])
        for strip, button in enumerate(bank["buttons"]):
            active = self.qlc.ready and self.qlc.values.get(button, 0)
            emit(f"select-{strip}", [0x90, SELECT + strip, 127 if active else 0])
        for note, active in ((BANK_LEFT, self.bank == 0), (BANK_RIGHT, self.bank == 1),
                             (WHITE_HIT, self.qlc.ready and self.qlc.values.get(CONFIG["flash"], 0))):
            emit(f"led-{note}", [0x90, note, 127 if active else 0])


def midi_port(device, query):
    normalize = lambda name: re.sub("[^a-z0-9]", "", name.casefold())
    target = normalize(query)
    for index, name in enumerate(device.get_ports()):
        if target in normalize(name) and (query != "X-TOUCH" or "ext" not in name.casefold()):
            return index, name
    return None


def nightshift_active():
    # The full-size MIDI ports are exclusive on Windows. Leave Deck routing intact.
    import socket
    with socket.socket() as test:
        try:
            test.bind(("127.0.0.1",18494))
        except OSError:
            return True
    return False


async def midi_loop(qlc, input_name, output_name):
    surface = XTouch(qlc)
    while True:
        if nightshift_active():
            await asyncio.sleep(1)
            continue
        incoming, outgoing = rtmidi.MidiIn(), rtmidi.MidiOut()
        try:
            source, destination = midi_port(incoming, input_name), midi_port(outgoing, output_name)
            if source and destination:
                incoming.open_port(source[0], "QLC DJ X-Touch input")
                outgoing.open_port(destination[0], "QLC DJ X-Touch feedback")
                surface.sent.clear()
                surface.touched.clear()
                surface.pending.clear()
                print(f"MIDI connected: {source[1]} / {destination[1]}", flush=True)
                next_scan = time.monotonic() + 1
                while True:
                    for _ in range(64):
                        event = incoming.get_message()
                        if event is None:
                            break
                        await surface.input(event[0])
                    surface.feedback(outgoing.send_message)
                    if time.monotonic() >= next_scan:
                        if nightshift_active() or source[1] not in incoming.get_ports() or destination[1] not in outgoing.get_ports():
                            break
                        next_scan = time.monotonic() + 1
                    await asyncio.sleep(0.02)
        except (rtmidi.SystemError, RuntimeError) as error:
            print(f"MIDI retry: {error}", flush=True)
        finally:
            if surface.flash:
                await qlc.command(CONFIG["flash"], 0)
                surface.flash = False
            incoming.close_port()
            outgoing.close_port()
        await asyncio.sleep(1)


async def stream_deck(qlc, socket):
    held = set()

    async def send_state():
        last = None
        while True:
            state = json.dumps({"ready": qlc.ready, "values": qlc.values}, sort_keys=True)
            if state != last:
                await socket.send(state)
                last = state
            await asyncio.sleep(0.07)

    feedback = asyncio.create_task(send_state())
    try:
        async for message in socket:
            try:
                event = json.loads(message)
                key, down = event["key"], event["down"]
                if type(key) is not int or type(down) is not bool or not 0 <= key < 32:
                    continue
            except (KeyError, TypeError, ValueError):
                continue
            control = CONFIG["streamDeck"][key]
            widget = control["widget"]
            if control.get("hold"):
                if await qlc.command(widget, 255 if down else 0):
                    held.add(widget) if down else held.discard(widget)
            elif down:
                value = control.get("value", 255)
                if control.get("switch") and qlc.values.get(widget, 0):
                    value = 0
                await qlc.command(widget, value)
    except ConnectionClosed:
        pass
    finally:
        feedback.cancel()
        await asyncio.gather(feedback, return_exceptions=True)
        for widget in held:
            await qlc.command(widget, 0)


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--midi-in", default="X-TOUCH")
    parser.add_argument("--midi-out", default="X-TOUCH")
    options = parser.parse_args()
    qlc = QlcSession()
    async with serve(lambda socket: stream_deck(qlc, socket), "127.0.0.1", DECK_PORT,
                     origins=[None], max_size=512):
        print(f"Stream Deck endpoint ready on 127.0.0.1:{DECK_PORT}", flush=True)
        await asyncio.gather(qlc.watch(), midi_loop(qlc, options.midi_in, options.midi_out))


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
