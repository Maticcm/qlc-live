"""Stdio MCP server for authoring QLC+ 5 workspaces and operating the running console."""

import functools
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from local_qlc import APP, WS_URL, headers
from showfile import NO_FUNCTION, button, chaser, fixture, function, load, node, save, scene, slider


def integer(value, low, high, label):
    if type(value) is not int or not low <= value <= high:
        raise ValueError(f"{label} must be an integer from {low} to {high}.")
    return value


def label(value):
    if not isinstance(value, str) or not value.strip() or "|" in value or len(value) > 160:
        raise ValueError("Provide a nonempty name up to 160 characters without a pipe.")
    return value.strip()


def workspace_path(text):
    path = Path(text).expanduser().resolve()
    if path.suffix.casefold() != ".qxw":
        raise ValueError("Use a .qxw workspace path.")
    return path


@functools.lru_cache(maxsize=1)
def catalog():
    definitions = {}
    for path in (APP / "Fixtures").rglob("*.qxf"):
        try:
            fixture_root = ET.parse(path).getroot()
        except ET.ParseError:
            continue
        for element in fixture_root.iter():
            element.tag = element.tag.rsplit("}", 1)[-1]
        manufacturer, model = fixture_root.findtext("Manufacturer"), fixture_root.findtext("Model")
        for mode in fixture_root.findall("Mode"):
            names = [entry.text for entry in sorted(mode.findall("Channel"),
                                                    key=lambda item: int(item.get("Number", 0)))]
            if names and manufacturer and model:
                definitions[manufacturer, model, mode.get("Name")] = names
    return definitions


def find_fixtures(query, limit=20):
    terms = query.casefold().split()
    return [{"manufacturer": manufacturer, "model": model, "mode": mode, "channels": channels}
            for (manufacturer, model, mode), channels in sorted(catalog().items())
            if all(word in f"{manufacturer} {model} {mode}".casefold() for word in terms)][:limit]


def inspect_workspace(workspace):
    root = load(workspace_path(workspace))
    engine = root.find("Engine")
    if engine is None:
        raise ValueError("Workspace has no Engine element.")
    return {
        "fixtures": [{"id": int(f.findtext("ID")), "name": f.findtext("Name"),
                      "manufacturer": f.findtext("Manufacturer"), "model": f.findtext("Model"),
                      "mode": f.findtext("Mode"), "channels": int(f.findtext("Channels")),
                      "universe": int(f.findtext("Universe")) + 1,
                      "address": int(f.findtext("Address")) + 1} for f in engine.findall("Fixture")],
        "functions": [{"id": int(f.get("ID")), "type": f.get("Type"), "name": f.get("Name")}
                      for f in engine.findall("Function")],
        "widgets": [{"id": int(w.get("ID")), "type": w.tag, "name": w.get("Caption"),
                     "midi": w.find("Input").attrib if w.find("Input") is not None else None}
                    for w in root.findall(".//VirtualConsole//*[@Caption]") if w.get("ID")],
    }


class Programming:
    def __init__(self, root, reserved_ids=()):
        self.root = root
        self.engine = root.find("Engine")
        self.vc = root.find("VirtualConsole")
        if self.engine is None or self.vc is None or self.vc.find("Frame") is None:
            raise ValueError("Choose a QLC+ 5 workspace with a Virtual Console page.")
        self.patch = self.engine.find("InputOutputMap")
        if self.patch is None:
            self.patch = node(self.engine, "InputOutputMap")
        self.next_generated_function = max(
            [0, *reserved_ids, *[int(entry.get("ID")) for entry in self.engine.findall("Function")]]
        ) + 1

    def universe(self, number):
        index = integer(number, 1, 256, "Universe") - 1
        result = self.patch.find(f"Universe[@ID='{index}']")
        if result is None:
            result = node(self.patch, "Universe", Name=f"Universe {number}", ID=index)
        return result

    def existing_fixture(self, ident):
        result = self.engine.find(f"Fixture/ID[.='{integer(ident, 0, 65534, 'Fixture ID')}']/..")
        if result is None:
            raise ValueError(f"Fixture {ident} does not exist.")
        return result

    def existing_function(self, ident):
        result = self.engine.find(f"Function[@ID='{integer(ident, 0, 2147483647, 'Function ID')}']")
        if result is None:
            raise ValueError(f"Function {ident} does not exist. Create referenced functions first.")
        return result

    def new_function_id(self, ident, kind=None, replace=False):
        integer(ident, 0, 2147483647, "Function ID")
        existing = self.engine.find(f"Function[@ID='{ident}']")
        if existing is not None:
            if not replace or existing.get("Type") != kind:
                raise ValueError(f"Function ID {ident} already exists. Replace only the same function type.")
            self.engine.remove(existing)
        return ident

    def widget(self, ident):
        return self.vc.find(f".//*[@ID='{integer(ident, 0, 2147483647, 'Widget ID')}'][@Caption]")

    def channels(self, ident, mapping):
        width = int(self.existing_fixture(ident).findtext("Channels"))
        if not isinstance(mapping, dict) or not mapping:
            raise ValueError("Specify a nonempty object mapping one-based channel numbers to values.")
        return {integer(int(channel), 1, width, "Fixture channel") - 1:
                integer(value, 0, 255, "DMX value") for channel, value in mapping.items()}

    def patch_fixture(self, op):
        ident = integer(op["id"], 0, 65534, "Fixture ID")
        universe = integer(op["universe"], 1, 256, "Universe")
        address = integer(op["address"], 1, 512, "DMX address")
        key = tuple(label(op[k]) for k in ("manufacturer", "model", "mode"))
        channels = catalog().get(key)
        if not channels:
            raise ValueError("Fixture mode was not found. Use fixture_catalog for its exact names.")
        end = address + len(channels) - 1
        integer(end, address, 512, "Last occupied address")
        current = None
        for other in self.engine.findall("Fixture"):
            other_id = int(other.findtext("ID"))
            if other_id == ident:
                current = other
                continue
            start = int(other.findtext("Address")) + 1
            if int(other.findtext("Universe")) + 1 == universe and start <= end and (
                    address < start + int(other.findtext("Channels"))):
                raise ValueError(f"Fixture {ident} overlaps fixture {other_id} in universe {universe}.")
        if current is None:
            fixture(self.engine, ident, label(op["name"]), *key, universe, address, len(channels))
        else:
            old_key = tuple(current.findtext(k) for k in ("Manufacturer", "Model", "Mode"))
            if old_key != key:
                raise ValueError("Use a new fixture ID for a different mode so existing slot assignments stay valid.")
            for field, value in (("Name", label(op["name"])), ("Universe", universe - 1),
                                 ("Address", address - 1)):
                current.find(field).text = str(value)
        self.universe(universe)

    def make_scene(self, op):
        values = {int(ident): self.channels(int(ident), channels)
                  for ident, channels in op["values"].items()}
        if not values:
            raise ValueError("A scene requires fixture values.")
        scene(self.engine, self.new_function_id(op["id"], "Scene", op.get("replace", False)),
              label(op["name"]), values,
              integer(op.get("fade_ms", 400), 0, 3600000, "Scene fade"))

    def steps(self, rows):
        if not rows:
            raise ValueError("Add at least one step.")
        result = []
        for row in rows:
            self.existing_function(row["function"])
            result.append((row["function"],
                           integer(row.get("fade_ms", 0), 0, 3600000, "Fade in"),
                           integer(row.get("hold_ms", 500), 1, 3600000, "Hold"),
                           integer(row.get("fade_out_ms", 0), 0, 3600000, "Fade out")))
        return result

    def make_chase(self, op):
        order = op.get("order", "Loop")
        direction = op.get("direction", "Forward")
        if order not in ("Loop", "SingleShot", "PingPong") or direction not in ("Forward", "Backward"):
            raise ValueError("Use Loop, SingleShot, or PingPong with Forward or Backward.")
        steps = self.steps(op["steps"])
        if any(step[0] == op["id"] for step in steps):
            raise ValueError("A chase cannot contain itself.")
        chaser(self.engine, self.new_function_id(op["id"], "Chaser", op.get("replace", False)),
               label(op["name"]), steps, order, direction)

    def make_effect(self, op):
        # A channel animation uses native scenes and a chaser, including on fixtures with custom modes.
        ident = integer(op["id"], 0, 2147483647, "Function ID")
        name = label(op["name"])
        frames = op["frames"]
        if not 2 <= len(frames) <= 128:
            raise ValueError("An effect needs 2 to 128 keyframes.")
        instructions = []
        for i, frame in enumerate(frames):
            step_id = self.new_function_id(self.next_generated_function)
            self.next_generated_function += 1
            self.make_scene({"id": step_id, "name": f"{name} · {i + 1}", "values": frame["values"],
                             "fade_ms": 0})
            instructions.append({**frame, "function": step_id})
        self.make_chase({**op, "steps": instructions})

    def make_collection(self, op):
        ident = self.new_function_id(op["id"], "Collection", op.get("replace", False))
        result = function(self.engine, ident, label(op["name"]), "Collection")
        if not op["functions"]:
            raise ValueError("A collection requires functions.")
        for ident in op["functions"]:
            target = self.existing_function(ident)
            if target is result:
                raise ValueError("A collection cannot contain itself.")
            node(result, "Step", ident)

    def make_timeline(self, op):
        ident = self.new_function_id(op["id"], "Show", op.get("replace", False))
        result = function(self.engine, ident, label(op["name"]), "Show")
        node(result, "TimeDivision", Type="Time", BPM=integer(op.get("bpm", 120), 20, 400, "BPM"))
        if not op["tracks"]:
            raise ValueError("A timeline requires tracks.")
        for i, source in enumerate(op["tracks"]):
            track = node(result, "Track", ID=i, Name=label(source["name"]), isMute=0)
            for cue in source["cues"]:
                target = self.existing_function(cue["function"])
                if target.get("Type") == "Show":
                    raise ValueError("A Show timeline cannot contain another Show timeline.")
                node(track, "ShowFunction", ID=cue["function"],
                     StartTime=integer(cue["start_ms"], 0, 86400000, "Cue start"),
                     Duration=integer(cue["duration_ms"], 1, 86400000, "Cue duration"))

    def add_widget(self, op):
        ident = op["id"]
        if self.widget(ident) is not None:
            raise ValueError(f"Widget ID {ident} already exists.")
        parent = self.widget(op.get("parent", 0))
        if parent is None or parent.tag not in ("Frame", "SoloFrame"):
            raise ValueError("Parent must be a Virtual Console frame ID.")
        x, y, w, h = op["bounds"]
        bounds = (integer(x, 0, 10000, "X"), integer(y, 0, 10000, "Y"),
                  integer(w, 16, 2000, "Width"), integer(h, 16, 2000, "Height"))
        if op["kind"] == "button":
            action = op.get("action", "Toggle")
            if action not in ("Toggle", "Flash", "StopAll", "Blackout"):
                raise ValueError("Unsupported button action.")
            target = op.get("function", NO_FUNCTION)
            if action in ("Toggle", "Flash"):
                self.existing_function(target)
            button(parent, ident, label(op["name"]), bounds, target, action)
        elif op["kind"] == "slider":
            channels = []
            for fixture_id, channel in op["channels"]:
                mapped = self.channels(fixture_id, {str(channel): 0})
                channels.append((fixture_id, next(iter(mapped))))
            if not channels:
                raise ValueError("A level slider requires at least one fixture/channel pair.")
            slider(parent, ident, label(op["name"]), bounds, channels=channels)
        else:
            raise ValueError("Widget kind must be button or slider.")

    def midi_port(self, op):
        universe = self.universe(op["universe"])
        direction = op.get("direction", "Input")
        if direction not in ("Input", "Feedback"):
            raise ValueError("MIDI direction must be Input or Feedback.")
        for old in list(universe.findall(direction)):
            universe.remove(old)
        port = node(universe, direction, Plugin="MIDI", Name=label(op["name"]), UID=op.get("uid", ""),
                    Line=integer(op["line"], 0, 255, "QLC+ MIDI input line"))
        if direction == "Input" and op.get("profile"):
            port.set("Profile", label(op["profile"]))

    def midi_mapping(self, op):
        target = self.widget(op["widget"])
        if target is None or target.tag not in ("Slider", "Button"):
            raise ValueError("Provide a slider or button ID.")
        channel = integer(op["qlc_channel"], 0, 65535, "QLC+ encoded MIDI channel")
        old = target.find("Input")
        if old is not None:
            target.remove(old)
        node(target, "Input", Universe=integer(op["universe"], 1, 256, "Input universe") - 1,
             Channel=channel)

    def micro_output(self, op):
        universe = self.universe(op["universe"])
        for item in list(universe.findall("Output")):
            if item.get("Plugin") == "SoundSwitch Hardware" and "Micro" in item.get("Name", ""):
                universe.remove(item)
        port = node(universe, "Output", Plugin="SoundSwitch Hardware",
                    Name=op.get("name", "SoundSwitch Micro — DMX"), UID=op.get("uid", ""),
                    Line=integer(op.get("line", 0), 0, 255, "QLC+ output line"))
        node(port, "PluginParameters", UniverseChannels=512)

    def motion_effect(self, op):
        algorithm = op.get("algorithm", "Circle")
        if algorithm not in ("Circle", "Eight", "Line"):
            raise ValueError("Motion algorithm must be Circle, Eight, or Line.")
        if not op["fixtures"]:
            raise ValueError("Motion requires fixtures with Pan and Tilt channels.")
        ident = self.new_function_id(op["id"], "EFX", op.get("replace", False))
        result = function(self.engine, ident, label(op["name"]), "EFX")
        for target in op["fixtures"]:
            patched = self.existing_fixture(target)
            mode = tuple(patched.findtext(field) for field in ("Manufacturer", "Model", "Mode"))
            names = " ".join(catalog().get(mode, ())).casefold()
            if not re.search(r"\bpan\b", names) or not re.search(r"\btilt\b", names):
                raise ValueError(f"Fixture {target} needs Pan and Tilt channels.")
            item = node(result, "Fixture")
            for key, value in (("ID", target), ("Head", 0), ("Mode", 0),
                               ("Direction", "Forward"), ("StartOffset", 0)):
                node(item, key, value)
        node(result, "PropagationMode", "Parallel")
        node(result, "Tempo", "Time")
        node(result, "Speed", FadeIn=0, FadeOut=0,
             Duration=integer(op.get("period_ms", 6000), 250, 3600000, "Motion period"))
        for key, value in (("Direction", "Forward"), ("RunOrder", "Loop"), ("Algorithm", algorithm),
                           ("Width", integer(op.get("width", 35), 0, 127, "Pan width")),
                           ("Height", integer(op.get("height", 25), 0, 127, "Tilt height")),
                           ("Rotation", 0), ("StartOffset", 0), ("IsRelative", 0), ("DimmerControl", 0)):
            node(result, key, value)
        for name, offset in (("X", op.get("pan_center", 127)), ("Y", op.get("tilt_center", 127))):
            axis = node(result, "Axis", Name=name)
            node(axis, "Offset", integer(offset, 0, 255, "Motion center"))
            node(axis, "Frequency", 1)
            node(axis, "Phase", 0)

    def validate_functions(self):
        graph = {}
        for entry in self.engine.findall("Function"):
            kind = entry.get("Type")
            if kind in ("Chaser", "Collection"):
                refs = [int(step.text) for step in entry.findall("Step")]
            elif kind == "Show":
                refs = [int(cue.get("ID")) for cue in entry.findall("Track/ShowFunction")]
            else:
                refs = []
            graph[int(entry.get("ID"))] = refs

        visited, active = set(), set()

        def visit(ident):
            if ident in active:
                raise ValueError(f"Function {ident} has a circular playback dependency.")
            if ident in visited:
                return
            active.add(ident)
            for target in graph.get(ident, ()):
                if target not in graph:
                    raise ValueError(f"Function {ident} references missing function {target}.")
                visit(target)
            active.remove(ident)
            visited.add(ident)

        for ident in graph:
            visit(ident)

    def apply(self, op):
        methods = {"fixture": self.patch_fixture, "scene": self.make_scene,
                   "chase": self.make_chase, "effect": self.make_effect,
                   "motion": self.motion_effect, "collection": self.make_collection, "timeline": self.make_timeline,
                   "widget": self.add_widget, "midi_port": self.midi_port,
                   "midi_mapping": self.midi_mapping, "micro_output": self.micro_output}
        if op.get("op") not in methods:
            raise ValueError(f"Unknown operation {op.get('op')!r}.")
        methods[op["op"]](op)


def apply_workspace(source, output, operations):
    source_path, output_path = workspace_path(source), workspace_path(output)
    if source_path == output_path or output_path.exists():
        raise ValueError("Choose a new output .qxw path to preserve the source and existing work.")
    if not 1 <= len(operations) <= 256:
        raise ValueError("Provide 1 to 256 operations.")
    root = load(source_path)
    function_ops = {"scene", "chase", "effect", "motion", "collection", "timeline"}
    reserved_ids = [op["id"] for op in operations if isinstance(op, dict)
                    and op.get("op") in function_ops and type(op.get("id")) is int]
    authoring = Programming(root, reserved_ids)
    for index, op in enumerate(operations, 1):
        try:
            authoring.apply(op)
        except (ValueError, KeyError, TypeError, AttributeError) as error:
            kind = op.get("op", "?") if isinstance(op, dict) else "?"
            raise ValueError(f"Operation {index} ({kind}): {error}") from error
    authoring.validate_functions()
    save(root, output_path, exclusive=True)
    return {"workspace": str(output_path), "operations": len(operations),
            "fixtureCount": len(authoring.engine.findall("Fixture")),
            "functionCount": len(authoring.engine.findall("Function"))}


def live_query(query, *args):
    from websockets.sync.client import connect
    with connect(WS_URL, additional_headers=headers(), proxy=None, ping_interval=None,
                 open_timeout=2, close_timeout=1) as socket:
        socket.send("|".join(map(str, ["QLC+API", query, *args])))
        for _ in range(50):
            message = socket.recv(timeout=2)
            if message.startswith(f"QLC+API|{query}|"):
                return message.split("|")[2:]
    raise ValueError(f"QLC+ did not answer {query}.")


def live_status(widget=None):
    if widget is not None:
        return live_query("getWidgetStatus", integer(widget, 0, 2147483647, "Widget ID"))
    functions, widgets = live_query("getFunctionsList"), live_query("getWidgetsList")
    return {"functions": dict(zip(functions[::2], functions[1::2])),
            "widgets": dict(zip(widgets[::2], widgets[1::2]))}


def live_control(widget, value):
    from websockets.sync.client import connect
    integer(widget, 0, 2147483647, "Widget ID")
    integer(value, 0, 255, "Value")
    kind = live_query("getWidgetType", widget)
    if len(kind) != 2 or kind[1] not in ("Button", "Slider"):
        raise ValueError("Choose a running QLC+ button or slider.")
    with connect(WS_URL, additional_headers=headers(), proxy=None, ping_interval=None,
                 open_timeout=2, close_timeout=1) as socket:
        socket.send(f"{widget}|{value}")
        socket.send(f"QLC+API|getWidgetStatus|{widget}")
        for _ in range(50):
            message = socket.recv(timeout=2)
            if message.startswith(f"QLC+API|getWidgetStatus|{widget}|"):
                return {"widget": widget, "reported": int(message.rsplit("|", 1)[1])}
    raise ValueError("QLC+ did not confirm the widget value.")


def tool(name, summary, call, fields, required=()):
    return name, ({"name": name, "description": summary,
                   "inputSchema": {"type": "object", "properties": fields,
                                   "required": list(required), "additionalProperties": False}}, call)


STRING = {"type": "string"}
INTEGER = {"type": "integer"}
TOOLS = dict([
    tool("fixture_catalog", "Find exact QLC+ fixture definitions and channel names.", find_fixtures,
         {"query": STRING, "limit": {"type": "integer", "minimum": 1, "maximum": 100}}, ["query"]),
    tool("workspace_inspect", "Read fixture, function, widget, and MIDI IDs from a .qxw.", inspect_workspace,
         {"workspace": STRING}, ["workspace"]),
    tool("workspace_apply", "Apply ordered edits and write a new .qxw. Ops: fixture, scene, chase, effect (channel keyframes), motion (native moving-head EFX), collection, timeline, widget, midi_port, midi_mapping, micro_output. See MCP operations in README.md.",
         apply_workspace, {"source": STRING, "output": STRING,
                           "operations": {"type": "array", "items": {"type": "object", "required": ["op"],
                                          "properties": {"op": STRING}}}}, ["source", "output", "operations"]),
    tool("live_status", "Read live Virtual Console IDs, or a single widget status.", live_status,
         {"widget": INTEGER}),
    tool("live_control", "Operate a running QLC+ button or slider. Toggle/blackout/stop use one press (255). Flash uses 255 to press and 0 to release. Sliders accept 0–255.",
         live_control, {"widget": INTEGER, "value": INTEGER}, ["widget", "value"]),
])


def respond(request):
    method = request.get("method")
    params = request.get("params", {})
    if method == "initialize":
        supported = ("2024-11-05", "2025-03-26", "2025-06-18", "2025-11-25")
        version = params.get("protocolVersion")
        return {"protocolVersion": version if version in supported else supported[-1],
                "serverInfo": {"name": "qlc-dj", "version": "1.0.0"}, "capabilities": {"tools": {}},
                "instructions": "Inspect IDs before editing. Workspace programming writes a new .qxw. Source and operations examples are in the bundled README.md."}
    if method == "ping":
        return {}
    if method == "tools/list":
        return {"tools": [entry[0] for entry in TOOLS.values()]}
    if method == "tools/call":
        try:
            _, call = TOOLS[params["name"]]
            result = call(**params.get("arguments", {}))
            return {"content": [{"type": "text", "text": json.dumps(result, ensure_ascii=False)}]}
        except Exception as error:
            return {"isError": True, "content": [{"type": "text", "text": str(error)}]}
    raise LookupError(f"Unknown method {method}")


if __name__ == "__main__":
    for line in sys.stdin:
        request_id = None
        try:
            request = json.loads(line)
            if not isinstance(request, dict) or request.get("jsonrpc") != "2.0":
                raise ValueError("Expected a JSON-RPC 2.0 request.")
            if "id" not in request:
                continue
            request_id = request["id"]
            result = {"result": respond(request)}
        except json.JSONDecodeError:
            result = {"error": {"code": -32700, "message": "Parse error."}}
        except LookupError as error:
            result = {"error": {"code": -32601, "message": str(error)}}
        except Exception as error:
            result = {"error": {"code": -32602, "message": str(error)}}
        print(json.dumps({"jsonrpc": "2.0", "id": request_id, **result}), flush=True)
