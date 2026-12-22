# QLC Live 1.5.8 · Wookie default recall

Offscreen Qt tests cover the incomplete starter, save and recall with synthetic data, unchanged disarmed state and restoration in a fresh mixer. The installer excludes local cue data. No projector output was tested.

## QLC Live 1.5.7 · Superfly live mix

The mixer regression checks strip 8 outside the first beat of each eight-beat phrase in all 24 AutoLoops, blackout restore, explicit FX OFF and USB loss. The camera recorded Superfly flashes at a requested 9.9 Hz with 100% depth and 25 ms lead. A 30 fps feed cannot establish 25 ms alignment or verify full extinction on every cycle.

## QLC Live 1.5.6 · Superfly timing and position cues

The operator confirmed slow Superfly rotation on the Micro after switching from Static to Slow. Native frame tests exercised 6.0–20.0 Hz requests at 0.1 Hz increments with three white lead offsets and FX blackout. Qt tests covered position association, unarmed recall, unmatched positions, Sync FX and timing choices. The camera was unavailable for high-speed optical verification. No physical Wookie emission test was performed.

## 1.5.5 · X-Touch strobe and pulse

Offline MCU regression passed for SCRUB and jog preset, tempo isolation, GROUP tap and hold, release, cancellation, blackout, disconnect and pulse subdivision limits. The XL keeps its cancel-only key. These checks do not measure physical light output.

## 1.5.4 · X-Touch update

The eight-bank surface passed simulated MCU input and feedback tests, including remote pickup, changed bank during a held loop, jog, show handoff, wall control and reinitialization. Qt interaction tests ran offscreen. The busy-port regression uses an ephemeral loopback socket so an active production listener cannot mask the result. No physical X-Touch was connected. Motor travel, capacitive touch, LCD colors, lamp timing and actual USB reconnect need hardware acceptance. See the X-Touch mapping reference in the Live folder.

## 1.5.3 baseline

[Playback evidence](Documentation/Regression.md) · [Register](QUALITY_AUDIT.md) · [Installation](Documentation/Updates.md) · [Physical checks](Documentation/Commissioning.md)

The 1.5.3 pass addresses Q44 through Q49. The stock scores now anticipate tight reversals and restore 23 rests. AutoLoops approach formations ahead of the downbeat. The wall takes its four scored drop entries from the transport clock. XL stays at 1.5.2.0.

Both full muted shows returned to live with 1,593 fresh readings in total. After those runs the four cuts were rechecked on the GPU with delayed channel data. Desk, school patch, Qt and controller simulations passed. An initial busy-port test conflicted with the isolated playback host and passed on its own. Real device reload and Qt diagnostics remain open under Q27 and Q25. No physical output, projection or acoustic sync was tested.

## 1.5.2 · release candidate

**Software and isolated installation checks passed. Physical commissioning remains open.** [Installer](Documentation/Updates.md) · [Test record](Documentation/Regression.md) · [Issue register](QUALITY_AUDIT.md) · [Site checklist](Documentation/Commissioning.md)

The follow-up to 914e72b resolves seven additional issues. Across 43 entries, 39 corrections were rechecked, two visual changes reviewed and two observations remain open. Q25 concerns Qt startup diagnostics. Q27 concerns reloading the real Stream Deck host. Exit it through the tray before setup. No physical output was used for this release.

- Hold no longer survives blackout or waits for the next Go Live. Independent console and X-Touch holds release separately. Late XY, level and RGB edits no longer affect a different selection or color side.
- Rapid fader, dial, keyboard and tempo input passed the [Qt Quick test](work/qa/tst_live.qml). Both native shows ran with all 26 wall scene entries in sequence. Captured frames appear in the test record.
- [Install or Update.cmd](installer/Install%20or%20Update.cmd) handles a fresh private kit or an existing installation. The public update excludes music and vendor software.

## Previous 1.5.1 verification

**Software checks passed. Physical commissioning is outstanding.** [Audit](QUALITY_AUDIT.md) · [Regression results](Documentation/Regression.md) · [Update](Documentation/Updates.md) · [Show PC checklist](Documentation/Commissioning.md)

The follow-up to 1a3716c adds nine verified corrections including Q26 and one creative refinement. Across 36 entries, 32 corrections were rechecked, two visual changes reviewed and two observations remain open. No P0 or P1 issue remains reproducible in the tested software configuration.

- Rechecked queue cancellation, temporary overrides and XL disconnects in simulation. Repeated blackout, rapid track changes and return to Live through QLC+ on loopback. Both muted songs completed with zero stale readings across 1,591 samples.
- Inspected [interrupted takes before](Documentation/QA/wall-before.png) and [after](Documentation/QA/wall-after.png), [24 AutoLoops](Documentation/QA/wall-loops.png) and the new Autopilot cues for [Faded](Documentation/QA/faded-score.jpg) and [WINSON](Documentation/QA/winson-score.jpg). These are GPU renders. The score sheets use recorded telemetry.
- Moving recurring SoundSwitch discovery off the main thread eliminated all 13 Art-Net gaps above 40 ms in a matched loopback test. The maximum fell from 57.0 to 25.2 ms. Recheck under production load.
- Q25 and Q27 remain open. Vendor Qt diagnostics persist and the running Stream Deck host could retain the old plugin. Quit it from the tray and relaunch before use. Verify the USB adapter, real fixtures, controllers, projection, audio latency and emergency controls on site.

## Previous 1.5 verification

**Software regression passed. Event sign-off remains open.** Compared with 9d32574 on Windows x64, QLC+ 5.3.0 and an RTX 3080. [Issue register](QUALITY_AUDIT.md) · [Test record](Documentation/Regression.md) · [Inventory](Documentation/Inventory.md) · [Update](Documentation/Updates.md) · [Commissioning](Documentation/Commissioning.md)

## Decisions and evidence

- 27 entries. 23 confirmed issues corrected and rechecked at the software, simulation or document level. One visual refinement compared by eye. Three open observations concern vendor diagnostics, receive timing and host reload.
- The two P0 fixes prevent a stale transient cue from relighting zero output and stop pan data alone from enabling Superfly white. Native replay and zero-input assertions passed. Physical performance is unverified.
- Desk startup checks conflicts before touching QLC+. Invalid recalls and malformed controls no longer disrupt running loops. The affected show is unavailable if its audio is missing or damaged. AutoLoops start at their own musical origin. The wall link defaults off for a new configuration. Explicit choices survive migration.
- Both muted shows completed under QLC+ with 1,593 sampled readbacks. The initial repair exposed a remaining QML meter suppression during playback. After correcting that branch the second pass showed fixture color, level, track position and tempo. A stopped output and blackout produced zero sampled levels.
- The XL simulator initially failed, then passed after feedback settling, updated mapping assertions and regenerated graphics. The real host reported a restart but retained its prior process. Restart Stream Deck through the tray before relying on 1.5. Controller devices, USB output, production displays and audio latency were not tested physically.
- Isolated installation, update, rollback on a deliberately missing WAV and checksum rejection passed. Private media, calibration and session files are excluded from the public update. The full installation kit remains private.

## Measurements

| Measurement | Baseline | Updated |
|---|---:|---:|
| Startup to UI probe, including 500 ms settle | 2.594 s | 2.632 s |
| 100 local control requests, median / p95 | 1.038 / 1.340 ms | 0.996 / 1.419 ms |
| QLC+ and controller CPU, median | 56.2% / 4.7% in capture pass | 13.8% / 6.1% during playback |
| QLC+ and controller working set | 252 / 44 MiB in capture pass | 201–202 / 46–47 MiB during playback |

The CPU and memory rows use different workloads and cannot establish an improvement. CPU is expressed relative to one logical core. Timing is local request/response, without fixture latency. During playback the wall reported median 60 fps, 16.67 ms frame time and 0.16 ms GPU time. System GPU load was about 35% median with other applications present. These samples do not demonstrate event-length thermal or memory stability.

The screenshot harness observed 1,130 loopback packets with p95 gap 47.46 ms and max 136.81 ms. A separate blocking receiver without screenshot traffic captured 1,296 packets at 50.1/s, median 19.92 ms, p95 21.78 ms and max 64.14 ms. All packets in that second capture used address 0 and 512 channels with the preview laser block dark. The tail requires show-PC measurement. Neither test measured a physical DMX bus.

## Rendered comparisons

Same 1366×720 console area in a private QLC+ test copy. Frame content varies with the running cue. Original controls, status and typography are visible at full size.

| Before | After |
|---|---|
| ![Show with blank fixture meters](Documentation/QA/show-before.png) | ![Updated timecode and live fixture feedback](Documentation/QA/show-after.png) |
| ![Rhythm and undersized legend](Documentation/QA/rhythm-before.png) | ![Rhythm with clearer labels and selection](Documentation/QA/rhythm-after.png) |

See [remaining test boundaries](Documentation/Regression.md#outstanding-coverage). Historical commissioning notes are preserved separately from this release.
