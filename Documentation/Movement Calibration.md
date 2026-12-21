# Movement calibration

Live/physical.json stores one center and two signed spans per head. The plugin reads the file on first output after launch. F1, P4, P7 and F9 correspond to physical positions. Negative spans invert an axis. The current anchors are camera-tested positions, not surveyed room coordinates. The frontal camera showed that F1 required the opposite pan sign. Common left, center and right commands and two tilt changes confirmed matching directions after correction. Fan opened and cross reversed the head order. A camera on the dance floor saw glare in cross. Check that landing point before audience use.

| Head | Pan center | Signed span | Tilt center | Signed span |
|---|---|---|---|---|
| F1 | 180 | +21 | 40 | +31 |
| P4 and P7 | 170 | −21 | 40 | +31 |
| F9 | 180 | −21 | 40 | +31 |

These are coarse DMX values. Only the PicoSpots receive fine channels. Commands stop at the span boundaries. This avoids commanding the full mechanical travel. Recheck after remounting or changing inversion in a fixture menu.

Before increasing intensity, clear the room and check mechanical clearance. Aim one head at a time at a marked floor center. Record pan, tilt, direction and near/far limits from a side or overhead view. Repeat with pairs and verify that the fan, cross, diagonals, aerial and wave stay within limits at all XY extremes. Save the settings and restart under blackout. The frontal view cannot establish throw distance, ceiling clearance, gobo detail or final symmetry.
