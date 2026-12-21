import json
import os
import subprocess
import sys
import time
import uuid
from pathlib import Path

root = Path("outputs/QLC DJ").resolve()
sys.path.insert(0, str(root))
from local_qlc import APP, headers, initialize
from qlc_mcp import catalog
from websockets.sync.client import connect

output = Path("work") / f"mcp-verify-{uuid.uuid4().hex[:8]}.qxw"
moving = next(key for key, names in catalog().items()
              if any(n.lower() == "pan" for n in names) and any(n.lower() == "tilt" for n in names))
manufacturer, model, mode = moving
operations = [
    dict(op="fixture", id=8, name="Test head", manufacturer=manufacturer,
         model=model, mode=mode, universe=3, address=1),
    dict(op="scene", id=400, name="MCP look", values={"0": {"1": 125, "2": 255}}),
    dict(op="effect", id=401, name="MCP color motion", frames=[
        {"values": {"0": {"2": 40}}, "hold_ms": 400},
        {"values": {"0": {"2": 200}}, "fade_ms": 140}]),
    dict(op="chase", id=402, name="MCP chase", steps=[{"function": 400}, {"function": 401}]),
    dict(op="motion", id=410, name="MCP native pan tilt", fixtures=[8]),
    dict(op="collection", id=411, name="MCP collection", functions=[400, 410]),
    dict(op="timeline", id=412, name="MCP timeline", tracks=[
        {"name": "Cues", "cues": [{"function": 402, "start_ms": 0, "duration_ms": 2000},
                                 {"function": 411, "start_ms": 2000, "duration_ms": 3000}]}]),
    dict(op="widget", id=2010, name="MCP test button", kind="button", bounds=[10, 745, 160, 45],
         function=412),
    dict(op="midi_mapping", widget=2010, universe=2, qlc_channel=188),
]
def request(i, name, **arguments):
    return {"jsonrpc": "2.0", "id": i, "method": "tools/call",
            "params": {"name": name, "arguments": arguments}}

source = root / "DJ Lighting.qxw"
messages = [
    {"jsonrpc": "2.0", "id": 0, "method": "initialize",
     "params": {"protocolVersion": "2025-11-25"}},
    {"jsonrpc": "2.0", "method": "notifications/initialized"},
    {"jsonrpc": "2.0", "id": 1, "method": "tools/list"},
    request(2, "fixture_catalog", query="Generic RGBW Dimmer", limit=2),
    request(3, "workspace_apply", source=str(source), output=str(output), operations=operations),
    request(4, "workspace_inspect", workspace=str(output)),
    request(5, "workspace_apply", source=str(source), output=str(output), operations=operations),
]
completed = subprocess.run([sys.executable, str(root / "qlc_mcp.py")], check=True,
                           input="".join(json.dumps(message) + "\n" for message in messages),
                           text=True, capture_output=True, timeout=25)
responses = {item["id"]: item["result"] for item in map(json.loads, completed.stdout.splitlines())}
assert len(responses[1]["tools"]) == 5
for i in (2, 3, 4):
    if responses[i].get("isError"):
        raise AssertionError(responses[i])
assert responses[5]["isError"], "Existing workspace was not protected"
new_show = json.loads(responses[4]["content"][0]["text"])
assert any(w["id"] == 2010 and w["midi"]["Channel"] == "188" for w in new_show["widgets"])
print("MCP produced and inspected a new workspace with fixtures, scene, effects, chase, timeline and MIDI mapping")

qt_platforms = Path("work/qt/6.10.2/mingw_64/plugins/platforms").resolve()
env = dict(os.environ, QT_QPA_PLATFORM="offscreen", QT_QUICK_BACKEND="software",
           QT_QPA_PLATFORM_PLUGIN_PATH=str(qt_platforms))
process = subprocess.Popen([str(APP / "qlcplus5.exe"), "--no3d", "--web-port", "18489", "--web-auth",
                            "--web-auth-file", str(initialize()), str(output.resolve())],
                           cwd=APP, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
try:
    for i in range(25):
        try:
            socket = connect("ws://127.0.0.1:18489/qlcplusWS", additional_headers=headers(),
                             proxy=None, ping_interval=None, open_timeout=1, close_timeout=1)
            break
        except OSError:
            time.sleep(.2)
    else:
        raise AssertionError("Offscreen QLC+ instance did not start")
    with socket:
        for ident, expected in [(400, "Scene"), (401, "Chaser"), (402, "Chaser"),
                                (410, "EFX"), (411, "Collection"), (412, "Show")]:
            socket.send(f"QLC+API|getFunctionType|{ident}")
            for _ in range(50):
                reply = socket.recv(timeout=3)
                if reply.startswith("QLC+API|getFunctionType|"):
                    assert reply.endswith(f"|{expected}"), reply
                    break
            else:
                raise AssertionError(f"QLC+ did not report function {ident}")
    print("A separate QLC+ process loaded and identified all MCP-programmed function types")
finally:
    process.terminate()
    process.wait(timeout=8)
