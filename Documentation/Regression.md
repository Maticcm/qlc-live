# Regression record · QLC Live 1.5

Tests ran on the Windows development PC with Python 3.12, QLC+ 5.3.0 and an RTX 3080. Repeat on an isolated desk with no real outputs. Use the private runtime for integrated checks. The public tree excludes the music and vendor application.

| Check | Result and boundary |
|---|---|
| Baseline 9d32574 | School replay and native tests passed. XL simulation failed during initial paint. Text level could break frame processing. Invalid memory recall disturbed a loop. Baseline show meters stayed dark. |
| check_school.py | Pass. 24 loops, controls, tempo and 10,190 sequence steps. Checked selected masters, phase, depth, strobe base values and FX state. |
| check_live.py | Pass. Masks, eight selects, palette, pairs, 12 looks, 11 formations, 13 paths, 10 rhythms, six zones and gobos, link rates, six position slots, eight scenes, undo and invalid values. Tested tap, roll, drop, queue, group release, temporary override, navigation, disconnect and blackout. |
| AutoLoops | Pass in simulation. Advanced all 24 full phrases through wrap with linked scores. Peak sampled first-head speed 84.52°/s pan and 58.6°/s tilt at test settings. This checks trajectory bounds, not motor capability or perceived smoothness at every tempo. |
| Timing | Pass on a synthetic 120 BPM hour, absolute error about 5.2 × 10⁻⁹ beat. Synthetic 90, 120, 128 and 140 BPM kicks returned the reference tempo, 155 returned 154.9. Silence returned no tempo. No claim about exclusive ASIO or live DJ audio. |
| X-Touch | Pass with virtual MCU messages. Six banks, 48 strip fader mappings, 96 row choices, eight encoders, touch/bank exclusion, motor echo, LCD and ring messages, disconnect release. |
| XL | Pass with isolated Node WebSocket host and real plugin code. 320 positions plus alternate 32, 275 action images and 11 tempo readouts. Checked binding and image availability stopped, live and during playback. Tested page return, loop hold, color override, cancel, BPM follow, token rotation, offline press discard and reconnection. Native host and device behavior remain to be checked. |
| Native | Pass on clean Qt 6.10.2 MinGW build. Protocol tests, no-device plugin smoke, school translation, replay. Tests cover dark input, non-master bytes, cue timeout/reset and translation. No physical writes confirmed. |
| Wall | Pass. GPU 1080p simulation produced 7,200 frames in 4.315 s unpaced, GL_NO_ERROR. Reviewed the 33-scene library sheet. Tested all cue selections, corrupt bindings, old masks, a mocked worker failing three times and operator restart. Fresh-cache test initially failed and passed after the directory fix. |
| QLC+ | Pass with private, muted, instrumented workspace. Both shows completed, with 831 and 762 readbacks and no stale sample. Maximum sample age 73 ms. Observed ends at 212.946 and 195.695 seconds against 212.427 and 195.140 second WAVs. Launch settle, transport polling and 250 ms sampling contribute to these times. They do not measure audio drift. Verified return to Live and zero after stop. |
| Routing | Pass with local unicast destination 127.0.0.2 to avoid the existing Capture receiver. 1,130 ArtDMX packets at port-address 0 with 512 channels, sampled laser block dark. Repeated start, blackout, release and stop. No physical adapter or external network test. |
| UI | Inspected rendered Qt pages before and after at 2560×1364, 1920×1008 and 1366×720 content sizes. Each pass covers ten console screens, five Visuals tabs, laser, output and MCU overlays. Final small-size pass checked playback meters after an additional sidebar correction. Offscreen QLC+ rendering used the installed Windows fonts. |
| Faults | Pass. Busy ports 18490/18495, malformed memories, invalid mixer and wall commands, absent and short WAVs, stopped/black/lost FX conditions and mocked renderer failure. No machine-level power-loss or forced device-driver test. |
| Distribution | Passed isolated full install into a new Windows folder with existing Python and a separate test plugin directory. Applied update, forced missing-media rollback, compared sentinel, rejected an incorrect ZIP digest. Production driver, signed Python download, MSI install and desktop shortcuts were not executed. |

## Repeatable commands

Run from the repository root with the dependencies in README. Use the installed runtime path for the first three commands in a provisioned folder. Keep controller ports free during the failure tests.

```powershell
& $py -B -X utf8 outputs/Live/check_school.py
& $py -B -X utf8 outputs/Live/check_live.py
& $py -B -X utf8 outputs/prepare.py --check
Push-Location work/xl
& $py -B -X utf8 simulate.py
Pop-Location
```

Use the native build instructions in the README. For setup testing use `Setup.ps1 -TestRoot <new directory>` in a complete private kit. Pass that same directory to `Update.ps1 -Root`. The QA screenshot and real-time transport captures used a temporary instrumented copy. The public tests do not automate the desktop or reproduce every gesture.

## Outstanding coverage

Manual pointer capture, keyboard focus, every display scale, all simultaneous hardware interactions, optical latency, camera flicker, real GPU hot-plug and event-duration reliability remain open. No optical, electrical or venue approval is implied.
