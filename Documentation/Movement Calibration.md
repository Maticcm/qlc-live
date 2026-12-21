# Movement calibration

Live/physical.json stores one center and two signed spans per head. The plugin reads the file on first output after launch. F1, P4, P7 and F9 correspond to physical positions. Negative spans invert an axis. The current anchors are camera-tested positions, not surveyed room coordinates. Outer heads used 32/48 and inner heads 128/120. The inner pair points steeply downward. Logical pan and tilt are clamped to the configured spans.

Before increasing intensity, clear the room and check mechanical clearance. Aim one head at a time at a marked floor center. Record pan, tilt, direction and near/far limits from a side or overhead view. Repeat with pairs and verify that the fan, cross, diagonals, aerial and wave stay within limits at all XY extremes. Save the settings and restart under blackout. The frontal view cannot establish throw distance, ceiling clearance, gobo detail or final symmetry.
