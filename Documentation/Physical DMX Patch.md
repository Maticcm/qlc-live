# Physical DMX patch

Audience left to right, universe 1. Retain the photographed addresses. Slots below are one-based. No changes to fixture menus were needed.

| # | Fixture | Display | Reserved | Current evidence |
|---|---|---|---|---|
|1|Fractal Mini LED Gobo Spot 60 W|A161|161–172|12 CH reported, extended layout observed|
|2|Fractal 12×3 W|A121|121–128|8 per manufacturer, master and RGBW tested|
|3|Fractal 18×1 W|A101|101–107|7 per manufacturer, master and RGB tested|
|4|PicoSpot 45|A225|225–235|11 confirmed|
|5|Superfly XS|A141|141–145|5 confirmed|
|6|Wookie 200R|d301|301–309|9 CH per d prefix, local operator cue only|
|7|PicoSpot 45|A257|257–267|11 confirmed|
|8|Eurolite PARty Spot|d111|111–116|6 per manual, RGBW tested|
|9|Fractal Mini LED Gobo Spot 60 W|A193|193–204|Short layout observed, exact menu count pending|

Live.qxw remains the logical bus for Capture, scenes and sequences. SchoolRig::render in the Live Micro plugin creates a fresh 512-byte universe. It ignores unassigned channels and virtual beams. Never send the logical Art-Net bus to a real node. The DLL only applies this translation when launched by QLC Live with QLC_LIVE_DESK set. Use the QLC Live shortcut.

The extra editable QXF files describe the usable subset. They are for inspection. Keep them separate from the logical workspace. QLC+ already includes Cameo Wookie series, 9 Channel (150G/200R/600B).

The installed physical.json requests Micro on launch under blackout with playback stopped. Check Streaming before releasing blackout. The conventional intensity ceiling is 255. This profile is specific to the photographed rig. On the development PC keep the Micro disconnected for visualization or set preferMicro to false in the deployed copy.
