"""QLC+ 5.3 workspace primitives shared by the demo and the MCP tools."""

import os
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

NAMESPACE = "http://www.qlcplus.org/Workspace"
NO_FUNCTION = 4294967295


def node(parent, tag, value=None, **attributes):
    child = ET.SubElement(parent, tag, {key: str(val) for key, val in attributes.items()})
    if value is not None:
        child.text = str(value)
    return child


def load(path):
    parser = ET.XMLParser(target=ET.TreeBuilder(insert_comments=True))
    root = ET.parse(path, parser=parser).getroot()
    if root.tag not in ("Workspace", f"{{{NAMESPACE}}}Workspace"):
        raise ValueError("Select a QLC+ workspace file.")
    for element in root.iter():
        if isinstance(element.tag, str):
            element.tag = element.tag.removeprefix(f"{{{NAMESPACE}}}")
    root.attrib.pop("xmlns", None)
    return root


def save(root, path, exclusive=False):
    path = Path(path)
    previous = root.get("xmlns")
    root.set("xmlns", NAMESPACE)
    # Keep existing element order and opaque content in user workspaces.
    ET.indent(root, space="  ")
    payload = (b'<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE Workspace>\n'
               + ET.tostring(root, encoding="utf-8") + b"\n")
    if previous is None:
        root.attrib.pop("xmlns")
    else:
        root.set("xmlns", previous)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as output:
        temporary = Path(output.name)
        output.write(payload)
    try:
        if exclusive:
            os.link(temporary, path)
        else:
            os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def fixture(engine, ident, name, manufacturer, model, mode, universe, address, channels):
    item = node(engine, "Fixture")
    for field, value in (("Manufacturer", manufacturer), ("Model", model), ("Mode", mode),
                         ("ID", ident), ("Name", name), ("Universe", universe - 1),
                         ("Address", address - 1), ("Channels", channels)):
        node(item, field, value)
    return item


def function(engine, ident, name, kind):
    return node(engine, "Function", ID=ident, Name=name, Type=kind)


def scene(engine, ident, name, values, fade=400):
    result = function(engine, ident, name, "Scene")
    node(result, "Speed", FadeIn=fade, FadeOut=0, Duration=0)
    for fixture_id, channels in values.items():
        serialized = ",".join(f"{channel},{value}" for channel, value in sorted(channels.items()))
        node(result, "FixtureVal", serialized, ID=fixture_id)
    return result


def chaser(engine, ident, name, steps, order="Loop", direction="Forward", tempo="Time"):
    result = function(engine, ident, name, "Chaser")
    node(result, "Tempo", tempo)
    node(result, "Speed", FadeIn=0, FadeOut=0, Duration=1000)
    node(result, "Direction", direction)
    node(result, "RunOrder", order)
    node(result, "SpeedModes", FadeIn="PerStep", FadeOut="PerStep", Duration="PerStep")
    for index, (function_id, fade, hold, out) in enumerate(steps):
        node(result, "Step", function_id, Number=index, FadeIn=fade, Hold=hold, FadeOut=out)
    return result


def argb(color):
    return str(0xFF000000 | int(color.removeprefix("#"), 16))


def widget(parent, kind, ident, name, bounds, background="20283a", foreground="eef2ff", size=11):
    attributes = {"Caption": name, "ID": ident}
    if kind == "Slider":
        attributes.update(WidgetStyle="Slider", InvertedAppearance="false")
    result = node(parent, kind, **attributes)
    x, y, width, height = bounds
    node(result, "WindowState", Visible="True", X=x, Y=y, Width=width, Height=height)
    appearance = node(result, "Appearance")
    node(appearance, "FrameStyle", "None")
    node(appearance, "ForegroundColor", argb(foreground))
    node(appearance, "BackgroundColor", argb(background))
    node(appearance, "BackgroundImage", "None")
    node(appearance, "Font", f"Segoe UI,{size},-1,5,600,0,0,0,0,0,0,0,0,0,0,1")
    return result


def button(parent, ident, name, bounds, function_id=NO_FUNCTION, action="Toggle", **style):
    result = widget(parent, "Button", ident, name, bounds, **style)
    node(result, "Function", ID=function_id)
    node(result, "Action", action)
    node(result, "Intensity", 100, Adjust="False")
    return result


def slider(parent, ident, name, bounds, mode="Level", channels=(), value=0, **style):
    result = widget(parent, "Slider", ident, name, bounds, **style)
    node(result, "SliderMode", mode, ValueDisplayStyle="Percentage")
    level = node(result, "Level", LowLimit=0, HighLimit=255, Value=value)
    for fixture_id, channel in channels:
        node(level, "Channel", channel, Fixture=fixture_id)
    return result
