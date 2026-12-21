"""Build the bundled DJ demo and controller map from the same widget IDs."""

import json
import xml.etree.ElementTree as ET
from pathlib import Path

from showfile import button, chaser, fixture, node, save, scene, slider, widget

HERE = Path(__file__).resolve().parent
PALETTES = [
    ("Ember", "EMBER", (255, 54, 6), (255, 125, 10), "6a342c", 1),
    ("Amber", "AMBER", (255, 168, 22), (245, 60, 3), "695021", 3),
    ("Lime", "LIME", (158, 255, 11), (10, 160, 45), "405828", 2),
    ("Mint", "MINT", (12, 255, 124), (16, 105, 235), "255849", 6),
    ("Ice", "ICE", (12, 175, 255), (31, 74, 255), "23536f", 6),
    ("Indigo", "INDIGO", (55, 33, 255), (105, 10, 215), "3e3b81", 4),
    ("Orchid", "ORCHID", (192, 22, 255), (255, 29, 100), "683863", 5),
    ("Pearl", "PEARL", (216, 225, 255), (255, 205, 132), "535e71", 7),
]
LOOPS = ["Chase", "Crossfade", "Breathe", "Orbit", "Sweep", "Cascade", "Split", "Lift"]
FIXTURES = ["Front L", "Front R", "Bar L", "Bar R", "Rear L", "Rear R", "Booth L", "Booth R"]


def colors(color_at):
    return {i: dict(enumerate(color_at(i), start=1)) for i in range(8)}


def panel(parent, ident, bounds, exclusive=False):
    result = widget(parent, "SoloFrame" if exclusive else "Frame", ident, "", bounds, "131a29")
    for key in ("AllowResize", "ShowHeader", "ShowEnableButton", "Collapsed", "Disabled"):
        node(result, key, "False")
    return result


def build():
    root = ET.Element("Workspace", {"CurrentWindow": "VirtualConsole"})
    creator = node(root, "Creator")
    node(creator, "Name", "Q Light Controller Plus")
    node(creator, "Version", "5.3.0")
    node(creator, "Author", "DJ Lighting")
    engine = node(root, "Engine")
    patch = node(engine, "InputOutputMap")
    node(patch, "BeatGenerator", BeatType="Internal", BPM=120)
    node(patch, "Universe", Name="Demo RGBW • Select Micro after patching your rig", ID=0)
    # An unpatched second universe is available for MCP-created MIDI input mappings.
    node(patch, "Universe", Name="Control input", ID=1)
    for i, name in enumerate(FIXTURES):
        fixture(engine, i, name, "Generic", "Generic RGBW", "Dimmer RGBW", 1, i * 8 + 1, 5)

    console = node(root, "VirtualConsole")
    page = node(console, "Frame", Caption="DJ Lighting", ID=0)
    widget(page, "Label", 1000, "DJ LIGHTING", (20, 12, 1095, 58), "121827", size=23)
    transport = panel(page, 1001, (20, 80, 1095, 66))
    master = 1100
    slider(transport, master, "Grand master", (14, 10, 412, 45), "GrandMaster",
           value=255, background="233047")
    button(transport, 1101, "Blackout", (436, 10, 194, 45), action="Blackout", background="693240")
    button(transport, 1102, "Stop all", (642, 10, 194, 45), action="StopAll", background="49324d")
    button(transport, 1103, "White hit", (848, 10, 233, 45), 90, action="Flash", background="404b62")

    widget(page, "Label", 1002, "LIVE LOOKS & LOOPS", (20, 156, 1095, 30), "121827", size=13)
    looks = panel(page, 1003, (20, 193, 1095, 175), True)
    widget(looks, "Label", 1004, "Looks", (14, 5, 245, 25), "131a29")
    widget(looks, "Label", 1005, "Loops", (14, 77, 245, 25), "131a29")
    strip = panel(page, 1006, (20, 411, 1095, 152))
    accent = panel(page, 1007, (20, 601, 1095, 121))
    widget(page, "Label", 1008, "DIMMER MIX", (20, 377, 1095, 29), "121827", size=13)
    widget(page, "Label", 1009, "WHITE ACCENTS", (20, 569, 1095, 27), "121827", size=13)

    scene(engine, 90, "White hit", {i: {1: 245, 2: 247, 3: 255, 4: 180} for i in range(8)}, 0)
    keys, look_buttons, loop_buttons = [], [], []
    for i, (name, short, a, b, color, mcu_color) in enumerate(PALETTES):
        x = 14 + i * 134
        scene(engine, 10 + i, name, colors(lambda f: a if f % 2 == 0 else b))
        button(looks, 1200 + i, name, (x, 30, 126, 43), 10 + i, background=color)
        look_buttons.append(1200 + i)
        keys.append({"title": name, "widget": 1200 + i, "color": color})

        steps = []
        slow = i in (1, 2, 5)
        for n in range(8):
            step_id = 200 + i * 8 + n
            scene(engine, step_id, f"{LOOPS[i]} · Step {n + 1}",
                  colors(lambda f: a if (f * (3 if i % 2 else 1) + n) % 8 <= i % 4
                         else tuple(round(v * (0.28 if i in (0, 3, 5, 7) else 0.62)) for v in b)), 0)
            steps.append((step_id, 430 if slow else 110, 340 if slow else 210, 0))
        chaser(engine, 30 + i, LOOPS[i], steps)
        button(looks, 1220 + i, LOOPS[i], (x, 103, 126, 56), 30 + i, background=color)
        loop_buttons.append(1220 + i)

        slider(strip, 1300 + i, FIXTURES[i], (x, 9, 126, 133), channels=[(i, 0)],
               background="202a3f")
        slider(accent, 1320 + i, FIXTURES[i], (x, 9, 126, 102), channels=[(i, 4)],
               background="27314a")

    keys.extend({"title": name, "widget": 1220 + i, "color": PALETTES[i][4]}
                for i, name in enumerate(LOOPS))
    keys.extend([{"title": "Blackout", "widget": 1101, "color": "a13551", "global": "blackout"},
                 {"title": "Stop all", "widget": 1102, "color": "6e4175"},
                 {"title": "White hit", "widget": 1103, "color": "435774", "hold": True}])
    keys.extend({"title": f"Master {percent}%", "widget": master, "value": round(percent * 2.55),
                 "color": "243655"} for percent in (0, 25, 50, 75, 100))
    keys.extend({"title": name, "widget": 1300 + i, "switch": True, "color": "243655"}
                for i, name in enumerate(FIXTURES))

    stage = function_timeline(engine)
    save(root, HERE / "DJ Lighting.qxw")
    controller = {
        "signature": {"widget": 1000, "label": "DJ LIGHTING"},
        "master": master, "blackout": 1101, "stop": 1102, "flash": 1103,
        "banks": [
            {"label": "DIMMER", "faders": list(range(1300, 1308)), "buttons": look_buttons},
            {"label": "WHITE", "faders": list(range(1320, 1328)), "buttons": loop_buttons},
        ],
        "strips": [{"label": name.replace(" ", "")[:7].upper(), "color": PALETTES[i][5]}
                   for i, name in enumerate(FIXTURES)],
        "streamDeck": keys,
    }
    (HERE / "controls.json").write_text(json.dumps(controller, indent=2) + "\n", encoding="utf-8")
    return stage


def function_timeline(engine):
    from showfile import function
    show = function(engine, 100, "Demo · 32-second cue sequence", "Show")
    node(show, "TimeDivision", Type="Time", BPM=120)
    track = node(show, "Track", ID=0, Name="Looks & loops", isMute=0)
    for i, target in enumerate((10, 33, 14, 36)):
        node(track, "ShowFunction", ID=target, StartTime=8000 * i, Duration=8000)
    return show


if __name__ == "__main__":
    build()
