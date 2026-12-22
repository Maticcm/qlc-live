# Regression record · QLC Live 1.5.3

## 1.5.3 playback and motion review

The two local WAVs ran end to end in muted QLC+ with all physical outputs removed. The hidden RTX 3080 wall reported a median 60 fps. The desk returned to Live and then Stop gave zero output. Samples are periodic readbacks, not a count of DMX packets.

| Show | Fresh / stale | Wall cues | Written rests | Peak angular acceleration before / after |
|---|---:|---:|---:|---:|
| [Faded](QA/faded-153.jpg) | 831 / 0 | 10 / 10 | 9 | 1,475 / 361 °/s² |
| [Save The World](QA/winson-153.jpg) | 762 / 0 | 16 / 16 | 14 | 2,626 / 361 °/s² |

Peak estimates use the largest absolute second difference of the encoded 16-bit pan and tilt channels at 25 steps per second. They describe the target trajectory only. The first run exposed a 61 to 101 ms wait for the dark channel readback to clear at four drops. Several long dissolves start under intentional darkness. The last correction uses transport time on those four hits. Replayed all four around their cues at 50 fps on the GPU with data delayed by 100 ms. Each preceding frame was black, each target frame was lit and separate master-off and blackout tests stayed black. [Drop sequence samples](QA/drops-153.jpg) show the lead-in, preceding frame, 120 ms and 1.12 seconds after each hit. The final correction received targeted replays, not another full-length run.

- [24 AutoLoops](QA/loops-153.jpg) played across their end joins through the desk and hidden GL renderer. The four traces show pan and tilt. The lower strips show eight dimmers. The 144 BPM first revision still missed a bar target by about 23 degrees. After adjusting anticipations, maximum angular error at native bar lines measured 1.25 degrees or less at 90, 144, 155 and double and quadruple 144 BPM in the [desk cadence test](../work/qa/arrivals.py). These are default settings with no physical feedback.
- [33 wall scenes](QA/scenes-153.jpg), ten transitions, 13 motion settings including still, 11 formations, ten rhythm settings, five color modes and 12 looks played in accelerated frame-by-frame simulation at 60 samples per second. Reviewed sampled images and motion traces. [Twelve red fan shapes](QA/fan-153.png) were sampled through complete cycles in software. Real laser channels remain off.
- The Qt suite, all 10,190 sequence frames, simulated X-Touch and XL controls passed. A busy-port test initially collided with the test instance on 18495 and passed after the host closed. Both original songs migrate separately. A modified Faded sequence stayed byte-identical while the original WINSON sequence updated. A second migration changed neither.

### Earlier evidence

## 1.5.2 release checks

The reference build was 914e72b. No hardware was driven. The development workstation used a separate profile and muted QLC+ workspace with all outputs removed for the full playbacks. The two shorter Art-Net runs used unicast to 127.0.0.2. The complete passes ran during the UI work, before the final keyboard and tempo changes. The desk interaction tests cover those later changes.

| Full playback | Readbacks | Stale | Wall scene entries | Largest launch-relative delay | Median reported wall rate |
|---|---:|---:|---:|---:|---:|
| [Faded](QA/live-61.jpg) | 829 | 0 | 10/10 | 52 ms | 60 fps |
| [Save The World](QA/live-161.jpg) | 762 | 0 | 16/16 | 26 ms | 60 fps |

The renderer logged the first packet timestamp on each scene change. The largest delay occurred at the start of the final 2.3-second Faded dissolve. Each hard cut was within 17 ms of the marker. Inspected one image after each transition. The last transport returned to Live, then Stop produced zero levels. These timings exclude projection, loudspeakers and optical response.

- At zero base intensity, all four local moving-head dimmers previously reached 189 after pressing Hold while stopped and taking Live. The same test now reads zero. Blackout release also returned zero. Disabling the desk connection cleared Solo and Hold. Checked independent releases with simulated MCU messages.
- Changing selection between streamed samples previously sent the final XY coordinates to the inner pair instead of the outer pair. Repeated with real QML calls against the embedded console, including RGB A/B and spots/PAR selection. The new targets kept their previous values.
- Qt Quick tests issued real Qt pointer, key and wheel events to a temporary copy of the console with an isolated mixer. Eight rapid steps gave one change before correction and eight afterward. Six rapid tempo clicks changed the tempo by one before correction and six afterward. Checked all page tabs, the five Visuals tabs, loss of a visible held control, XY, mute, master, pulse, tap/hold strobe logic and wall blackout. No visible flashing or stage output.
- Fresh setup with an existing Python installation, update from 1.5.1, missing-plugin recovery, retained user files and a second run use isolated TestPlugins. Restored 1,420 XL files in an isolated folder and confirmed a second upgrade changed zero files. The first CMD launch inherited PowerShell 7 modules and failed before writing the desk. Both launchers now clear that variable locally. Repeating the CMD launch verified the hashes and completed. MSI, shortcuts and driver behavior require the actual show environment.

To repeat the pointer test in the source checkout, set QT_ROOT to the Qt 6.10.2 MinGW x64 directory and VIDEO_ROOT to a prepared Live folder containing the WallVideo module. Include the MinGW compiler bin directory in PATH. Use the same Python environment as check_live.py.

```powershell
& $py -B -X utf8 work/qa/qt_live.py
```

## 1.5.1 follow-up

Baseline 1a3716c. First repeat the [check_live.py](../outputs/Live/check_live.py) tests and [XL simulation](../work/xl/simulate.py) with the desk closed. In a provisioned copy, run `python -B render_wall.py --test` from Live for the hidden GL checks. These tests run without stage output.

- Holding two pads, lifting the earlier one first, clearing only part of the rig and losing an XL release no longer strand temporary assignments. A second press on a queued replacement leaves the current loop intact. The simulation includes a real Node plugin talking to an isolated local mixer. MCU input and output remain simulated.
- A real muted QLC+ pass switched from a live Ricochet to Faded, WINSON, Take Live, rapid show changes, blackout and stop. Before the fix the old track still displayed 2.012 s during the next launch. Afterward the new readout stayed at zero until launch. In the repeated first-head handoff the last local Art-Net position before Take Live was +4.16°, the first dark sample was +4.16° and the next lit sample was +4.10°. This is a channel measurement.
- The GPU check exercised 7,200 frames and a 90-frame interrupted take plus ceiling reduction. Quicksilver → Fracture → Fold previously produced a mean absolute channel step of 7.45/255 at frame 72. The same transition now starts at 0.00/255 difference. Reducing the cap to 10% brought the first peak down from 191 to 25. An interrupted transition deliberately dissolves from the clean displayed composite. Normal transitions keep their selected style.
- Matched visual samples below use 640×360 Core OpenGL with no visible output. Frames in reading order are 59, 68, 71, 72, 73, 78, 97, 128, 169, 208, 210 and 215. The ceiling changes at frame 210. The loop sheet shows one sample per pad after roughly 1.83 seconds at 128 BPM, including fixture-driven cube and ribbon geometry.

[Before](QA/wall-before.png) · [After](QA/wall-after.png) · [24 linked looks](QA/wall-loops.png)

Both full-length muted playbacks completed and returned control. Faded had 829 readbacks and WINSON had 762. Zero stale samples across both runs. The oldest readback was 69.33 ms. Observed ends at 212.753 s and 195.631 s include launch settling, polling and 250 ms sampling. Median reported wall rate was 60 fps in both runs. The complete passes recorded fixture data before the revised wall sequences. The updated sequences then ran through a separate GPU replay at 30 frames per song second with the sampled levels, RGB and positions held between readings. Inspected one image per cue. All 6,372 and 5,858 frames rendered without GL errors. This checks composition and timing logic. It cannot measure end-to-end sound or projection latency.

[Faded · 10 cues](QA/faded-score.jpg) · [WINSON · 16 cues](QA/winson-score.jpg)

The final QLC+ short pass with the revised sequences repeated the switches and blackout. The next lit first-head sample after +4.16° was +4.09°. Both Python test suites passed, including 24 phrases and 10,190 sequence steps. The XL simulator exercised 275 images and 11 tempo titles. A clean private test installation passed the updated per-scene check.

### Device discovery and receive timing

A dedicated UDP receiver timestamped universe 0 at 127.0.0.2 while an isolated QLC+ session ran a hidden wall, 100 edits, live AutoLoop and palette changes. Compare the same live window from 1.5 to 28 seconds after the first mixer frame. Show transport switches fall outside this interval. All packets carried 512 slots. This isolates recurring lateness from the earlier screenshot stress run.

| Configuration | Intervals | Median | p95 | Longest | Above 40 ms |
|---|---:|---:|---:|---:|---:|
| Original plugin | 1,316 | 19.98 ms | 21.41 ms | 57.02 ms | 13 |
| Isolated copy without plugin | 1,325 | 20.00 ms | 21.54 ms | 24.6 ms | 0 |
| Rebuilt plugin | 1,325 | 20.05 ms | 21.35 ms | 25.2 ms | 0 |

The original pauses coincided with the two-second Windows device scan. Startup still restores bindings synchronously. A single background query now gathers identities while the plugin thread applies changes. ABI, protocol, duplicate refresh, unloading during a scan, school translation and both native replays passed without hardware. The updated HTTP command round-trip p95 was 1.63 ms, excluding display and fixture latency. Measure again on the show PC under real USB load. This result does not account for every outlier under screenshot stress.

## Previous 1.5 verification

Tests ran on the Windows development PC with Python 3.12, QLC+ 5.3.0 and an RTX 3080. Repeat on an isolated desk with no real outputs. Use the private runtime for integrated checks. The public tree excludes the music and vendor application.

| Check | Result and boundary |
|---|---|
| Baseline 9d32574 | School replay and native tests passed. XL simulation failed during initial paint. Text level could break frame processing. Invalid memory recall disturbed a loop. Baseline show meters stayed dark. |
| check_school.py | Pass. 24 loops, controls, tempo and 10,190 sequence steps. Checked selected masters, phase, depth, strobe base values and FX state. |
| check_live.py | Pass. Masks, eight selects, palette, pairs, 12 looks, 11 formations, 13 paths, 10 rhythms, six zones and gobos, link rates, six position slots, eight scenes, undo and invalid values. Tested tap, roll, drop, queue, group release, temporary override, navigation, disconnect and blackout. |
| AutoLoops | Pass in simulation. Advanced all 24 full phrases through wrap with linked scores. Peak sampled first-head speed 84.52°/s pan and 58.6°/s tilt at test settings. This checks trajectory bounds, not motor capability or perceived smoothness at every tempo. |
| Timing | Pass on a synthetic 120 BPM hour, absolute error about 5.2 × 10⁻⁹ beat. Synthetic 90, 120, 128 and 140 BPM kicks returned the reference tempo, 155 returned 154.9. Silence returned no tempo. No claim about exclusive ASIO or live DJ audio. |
| X-Touch | Pass with virtual MCU messages. Eight banks, 64 strip fader mappings plus MAIN, 64 encoder assignments, 24 loop pads, wall cues, two optional switches, touch/bank exclusion, motor echo, LCD and ring messages, disconnect release. |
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
