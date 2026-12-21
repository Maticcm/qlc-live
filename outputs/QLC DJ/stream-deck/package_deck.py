"""Package the 32-key Stream Deck XL profile and its local SDK plug-in."""

import json
import struct
import uuid
import zipfile
import zlib
from pathlib import Path

SOURCE = Path(__file__).resolve().parent
ROOT = SOURCE.parent
PLUGIN = "local.qlc.djlighting"
ACTION = f"{PLUGIN}.key"
PROFILE_NAME = "QLC DJ Lighting XL"
KEYS = json.loads((ROOT / "controls.json").read_text(encoding="utf-8"))["streamDeck"]


def json_bytes(item):
    return json.dumps(item, indent=2, ensure_ascii=False).encode("utf-8") + b"\n"


def identifier(name):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"qlc-dj-lighting/{name}")).upper()


def tile(size, background, lit=False, icon=False):
    def chunk(name, data):
        return struct.pack(">I", len(data)) + name + data + struct.pack(">I", zlib.crc32(name + data))

    color = tuple(int(background[i:i + 2], 16) for i in (0, 2, 4))
    dark = tuple(round(v * (0.67 if lit else 0.45)) for v in color)
    stripe = tuple(min(255, round(v * (1.4 if lit else 1.05) + (45 if lit else 12))) for v in color)
    pixels = bytearray()
    for row in range(size):
        pixels.append(0)
        y = 72 * row / size
        for column in range(size):
            x = 72 * column / size
            pixel = dark
            if x < 3 or x >= 69 or y < 3 or y >= 69:
                pixel = (11, 16, 29)
            elif 5 <= y < 10:
                pixel = stripe
            elif icon and (24 <= x < 29 and 25 <= y < 52 or 34 <= x < 39 and 18 <= y < 52
                           or 44 <= x < 49 and 33 <= y < 52):
                pixel = (220, 232, 252)
            elif lit and 63 <= y < 66 and 23 <= x < 49:
                pixel = stripe
            pixels.extend(pixel)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(pixels, 9)) + chunk(b"IEND", b""))


def profile(path):
    root = identifier("xl-profile") + ".sdProfile"
    page_id = identifier("xl-page")
    manifest = {"Device": {"Model": "20GAT9901", "UUID": ""}, "Name": PROFILE_NAME,
                "Pages": {"Current": page_id, "Default": page_id, "Pages": [page_id]},
                "Version": "3.0"}
    actions = {}
    for i, control in enumerate(KEYS):
        actions[f"{i % 8},{i // 8}"] = {
            "ActionID": identifier(f"xl-key-{i}"), "LinkedTitle": True, "Name": "DJ Lighting key",
            "Plugin": {"Name": "QLC DJ Lighting", "UUID": PLUGIN, "Version": "1.0.0.0"},
            "Settings": {"key": i}, "State": 0, "States": [{"Title": control["title"],
                "ShowTitle": True, "TitleAlignment": "middle", "FontSize": 12}],
            "UUID": ACTION,
        }
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as bundle:
        bundle.writestr(f"{root}/manifest.json", json_bytes(manifest))
        bundle.writestr(f"{root}/Profiles/{page_id}/manifest.json",
                        json_bytes({"Controllers": [{"Type": "Keypad", "Actions": actions}]}))


def package():
    profile_file = ROOT / f"{PROFILE_NAME}.streamDeckProfile"
    profile(profile_file)
    manifest = {
        "$schema": "https://schemas.elgato.com/streamdeck/plugins/manifest.json",
        "UUID": PLUGIN, "Name": "QLC DJ Lighting", "Author": "DJ Lighting",
        "Description": "QLC+ DJ Lighting console keys with live feedback.", "Version": "1.0.0.0",
        "CodePath": "plugin.mjs", "Icon": "images/plugin", "Category": "QLC DJ Lighting",
        "CategoryIcon": "images/action", "SDKVersion": 2, "Nodejs": {"Version": "24"},
        "Software": {"MinimumVersion": "7.1"}, "OS": [{"Platform": "windows", "MinimumVersion": "10"}],
        "Profiles": [{"Name": PROFILE_NAME, "DeviceType": 2, "AutoInstall": True,
                      "DontAutoSwitchWhenInstalled": True}],
        "Actions": [{"UUID": ACTION, "Name": "DJ Lighting key", "Icon": "images/action",
                     "Tooltip": "Runs the mapped QLC+ DJ Lighting key.",
                     "Controllers": ["Keypad"], "SupportedInMultiActions": False,
                     "States": [{"Image": "images/offline", "TitleAlignment": "middle"}]}],
    }
    prefix = PLUGIN + ".sdPlugin/"
    with zipfile.ZipFile(ROOT / "QLC DJ Lighting.streamDeckPlugin", "w", zipfile.ZIP_DEFLATED) as bundle:
        bundle.writestr(prefix + "manifest.json", json_bytes(manifest))
        bundle.writestr(prefix + "keys.json", json_bytes(KEYS))
        bundle.write(SOURCE / "plugin.mjs", prefix + "plugin.mjs")
        bundle.write(profile_file, prefix + profile_file.name)
        for name, size in (("plugin", 256), ("plugin@2x", 512), ("action", 20), ("action@2x", 40)):
            bundle.writestr(prefix + f"images/{name}.png", tile(size, "42558b", icon=True))
        bundle.writestr(prefix + "images/offline.png", tile(72, "303747"))
        bundle.writestr(prefix + "images/offline@2x.png", tile(144, "303747"))
        for i, key in enumerate(KEYS):
            bundle.writestr(prefix + f"images/{i}-off.png", tile(72, key["color"]))
            bundle.writestr(prefix + f"images/{i}-on.png", tile(72, key["color"], lit=True))


if __name__ == "__main__":
    package()
