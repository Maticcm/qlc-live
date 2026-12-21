import asyncio
import ctypes
import queue
import sys
from pathlib import Path

sys.path.insert(0, str(Path("outputs/QLC DJ").resolve()))
from controllers import QlcSession, midi_loop

library = ctypes.WinDLL("teVirtualMIDI.dll", use_last_error=True)
callback_type = ctypes.WINFUNCTYPE(None, ctypes.c_void_p, ctypes.POINTER(ctypes.c_ubyte),
                                  ctypes.c_ulong, ctypes.c_size_t)
library.virtualMIDICreatePortEx2.argtypes = [ctypes.c_wchar_p, callback_type, ctypes.c_size_t,
                                           ctypes.c_ulong, ctypes.c_ulong]
library.virtualMIDICreatePortEx2.restype = ctypes.c_void_p
library.virtualMIDISendData.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_ubyte), ctypes.c_ulong]
library.virtualMIDISendData.restype = ctypes.c_bool
library.virtualMIDIClosePort.argtypes = [ctypes.c_void_p]
library.virtualMIDIClosePort.restype = None

messages = queue.SimpleQueue()


@callback_type
def collect(_port, data, size, _instance):
    if data and size:
        messages.put(bytes(data[:size]))


def send(port, message):
    buffer = (ctypes.c_ubyte * len(message))(*message)
    if not library.virtualMIDISendData(port, buffer, len(message)):
        raise ctypes.WinError(ctypes.get_last_error())


async def wait_for(predicate, description):
    async with asyncio.timeout(7):
        while not predicate():
            await asyncio.sleep(.035)
    print(description, flush=True)


async def capture(predicate):
    messages_seen = []

    def check():
        while not messages.empty():
            messages_seen.append(messages.get())
        return predicate(messages_seen)

    await wait_for(check, "Received expected MIDI feedback")
    return messages_seen


async def run():
    input_name, output_name = "QLC DJ Sim Tx", "QLC DJ Sim Rx"
    ports = [library.virtualMIDICreatePortEx2(name, collect, 0, 2048, 1)
             for name in (input_name, output_name)]
    if not all(ports):
        raise ctypes.WinError(ctypes.get_last_error())
    qlc = QlcSession()
    session = asyncio.create_task(qlc.watch())
    surface = asyncio.create_task(midi_loop(qlc, input_name, output_name))
    try:
        await wait_for(lambda: qlc.ready, "Authorized QLC+ session ready")
        initial = await capture(lambda ms: any(x[:6] == b"\xf0\x00\x00\x66\x14\x72" for x in ms))
        assert any(x[:7] == b"\xf0\x00\x00\x66\x14\x12\x00" for x in initial)
        assert any(x[:7] == b"\xf0\x00\x00\x66\x14\x12\x38" for x in initial)
        send(ports[0], [0x90, 0x68, 127])
        send(ports[0], [0xE0, 0, 64])
        send(ports[0], [0x90, 0x68, 0])
        await wait_for(lambda: qlc.values.get(1300) == 128, "MCU fader moved QLC+ dimmer to 128")
        await qlc.command(1300, 200)
        position = round(200 * 16383 / 255)
        await capture(lambda ms: bytes([0xE0, position & 127, position >> 7]) in ms)
        send(ports[0], [0x90, 0x2F, 127])
        await capture(lambda ms: b"\x90\x2f\x7f" in ms and any(b"WHI" in x for x in ms))
        send(ports[0], [0x90, 0x18, 127])
        await wait_for(lambda: qlc.values.get(1220) == 255, "MCU selected Chase on bank 2")
        await capture(lambda ms: b"\x90\x18\x7f" in ms)
        await qlc.command(1300, 0)
        await qlc.command(1102, 255)
    finally:
        session.cancel()
        surface.cancel()
        await asyncio.gather(session, surface, return_exceptions=True)
        for port in ports:
            library.virtualMIDIClosePort(port)


asyncio.run(run())
