# QLC Live — Complete physical lighting rig integration and commissioning

## Objective

Act as a senior professional lighting programmer, DMX engineer, Windows software developer and concert lighting designer.

You are operating directly on the **actual show PC connected to the physical lighting installation** for a school dance. Autonomously configure, troubleshoot, adapt and commission the existing custom QLC Live system for the real equipment.

This is a production environment. Prioritize functionality, stability, responsiveness, visual quality and reliability. The console was developed extensively on another PC using simulated fixtures. Adapt that existing system to the physical hardware while preserving its functionality. **Do not rebuild everything from scratch.**

Read this complete handoff and inspect both reference images before changing the patch. Begin with read-only checks and a backup. Keep physical output dark during setup. Work until the system is operational, requesting my assistance only when physical interaction, observation or genuinely missing information requires it.

## Reference images

The order runs from left to right **as seen by the audience facing the DJ**. Use both images together. Open the full-size PNGs if your Markdown viewer does not display them.

### Original fixture list

![Original fixture list headed Luci Leva-Desna, with the nine lights in physical order](https://raw.githubusercontent.com/Maticcm/qlc-live/main/docs/show-pc/fixture-list.png)

[Open the fixture list at full size](https://raw.githubusercontent.com/Maticcm/qlc-live/main/docs/show-pc/fixture-list.png)

### Installed rig

![Audience view of the actual black overhead structure, four moving heads, three PARs and two central effects](https://raw.githubusercontent.com/Maticcm/qlc-live/main/docs/show-pc/rig-audience-view.png)

[Open the rig photograph at full size](https://raw.githubusercontent.com/Maticcm/qlc-live/main/docs/show-pc/rig-audience-view.png)

## 1. Existing project and installation

- [Complete custom QLC Live source code](https://github.com/Maticcm/qlc-live)
- [Original native SoundSwitch integration](https://github.com/jloops412/qlcplus-soundswitch-integration)
- [Micro V2 compatibility and driver repair package](https://raw.githubusercontent.com/Maticcm/qlc-live/03684f304db74aded0ceca3fc2defa4b63d988d8/installer/MicroV2/QLC-Live-Micro-V2.zip)
- [Micro V2 package instructions and scripts](https://github.com/Maticcm/qlc-live/tree/03684f304db74aded0ceca3fc2defa4b63d988d8/installer/MicroV2)

The expected Windows installation directory is `%LOCALAPPDATA%\Programs\QLC Live`. There may be newer timestamped directories. Inspect desktop and Start menu shortcut targets, running processes and installation directories to identify the active copy. Use the actual show user's account for per-user files.

The transfer USB may contain the following structure. Do not assume its drive letter.

```text
QLC Live\
    INSTALL.cmd
    Setup.ps1
    READ ME FIRST.txt
    Packages\
    Optional\
    Source\
```

The transfer installation contains local application binaries and music intentionally excluded from the public GitHub repository. Preserve these files. **Create a complete backup of the current working installation, configuration and source before modifying anything.** Keep a usable rollback path.

### Existing software architecture

- QLC+ 5.3.0 and Qt 6.10.2 MinGW x64
- Custom native SoundSwitch USB output plugin
- Python 3.12 environment
- Custom QML Virtual Console and WebSocket communication
- Real-time lighting engine and Windows playback audio analysis
- Custom GPU LED wall renderer
- Stream Deck XL plugin and X-Touch MIDI integration

Inspect the actual implementation first. The installed layout may differ from the source tree.

```text
outputs/
    Live/
        live.py
        mix.py
        engine.py
        autoloops.py
        laser.py
        wall.py
        director.py
        playback_tempo.py
        Deck.qml
        OutputRoute.qml
        Visuals.qml
        Live.qxw
    QLC DJ/
    Stream Deck XL/
    Faded/
    Save The World/
work/
    plugin-build-source/
        soundswitch/
installer/
    MicroV2/
```

### Preserve all existing functionality

- Integrated QLC+ Virtual Console and modern performance dashboard
- Fixture selection, individual controls, groups, XY positioning, movement effects and position presets
- Color palettes, independent color layers and performance looks
- All 24 AutoLoops, queueing and transitions
- Windows playback BPM detection, Spotify and rekordbox synchronization, manual BPM override, tap tempo, beat resync and tempo multipliers
- Pulse rolls, buildups, drops, strobe controls, blackout and grand master
- LED wall visual engine
- Stream Deck XL and Behringer X-Touch integrations, bidirectional feedback and synchronized navigation
- Art-Net and SoundSwitch USB switching
- WINSON – Save The World and Alan Walker – Faded timecoded shows
- QLC+ MCP server

## 2. SoundSwitch Micro V2 — critical hardware issue

The connected USB interface has already been positively identified. The following is the last observed state on the show PC. Read the current state before attempting repairs.

```text
Device: SoundSwitch DMX Micro Interface
Model: SoundSwitch Micro V2
VID: 15E4
PID: 005A
InstanceId pattern: USB\VID_15E4&PID_005A\*
Status: Error
ConfigManagerErrorCode: CM_PROB_FAILED_INSTALL
Service: (empty)
```

This is Windows Device Manager Code 28. The official SoundSwitch installer previously produced this error.

```text
Creating USB device: "SoundSwitch DMX Micro V2" (15E4:005A)
libwdi:error [wdi_prepare_driver]
failed to create file: usb_driver\libusb_device.inf
```

The previous development agent prepared a targeted driver repair and native plugin update. Neither step was confirmed on the show PC. Inspect the scripts and determine what has already been done. The pinned ZIP above has SHA-256 `6ca69fe36564a890e0d1b3a4587ef347df51bfeb10f9bffff5f898b82842cbce`.

### Driver repair

Perform the necessary troubleshooting and installation yourself.

- Inspect Windows PnP devices through PowerShell, connected hardware IDs, active driver and service, driver store and relevant SetupAPI logs.
- Inspect the Micro V2 repair scripts and their version checks. If Code 28 is still present, use the targeted repair where appropriate. It expects the original SoundSwitch 2.11.2 SSUSB helpers. Do not remove the hash checks to force a mismatched version.
- Use the official SoundSwitch driver installation tools. Resolve the failed INF creation. Prefer installing only the required driver components where practical.
- Verify that Windows reports a working device with WinUSB bound, an accessible device interface path and no errors. Check for competing applications claiming the dongle.

The original driver tools may be under `C:\Program Files\SoundSwitch\SSUSB\`. The [official SoundSwitch Windows installer](https://cdn.inmusicbrands.com/soundswitch/files/SoundSwitchSetup64.exe) is available if needed.

QLC Live must operate independently of the SoundSwitch desktop application and without a SoundSwitch subscription. Do not disable Windows security protections or driver signature enforcement. Leave unrelated USB drivers alone. Elevate only where necessary.

### Native plugin compatibility

The original integration supported `VID_15E4&PID_0053`. The actual dongle is `VID_15E4&PID_005A`.

An experimental native plugin adds V2 recognition and reuses the original Micro packet format. **Physical V2 protocol compatibility has not been verified.** The updater was tested against an isolated copy of the transfer kit. It expects the matching QLC Live installation with the output selector.

Ensure the correct plugin is installed and loaded by the correct QLC+ executable. Inspect enumeration, USB interface GUIDs, WinUSB initialization, configuration descriptors, interface selection, endpoints, bulk transfer sizes, initialization packets, DMX packet structure, continuous output, timeouts, reconnection and shutdown.

Use existing implementations and reputable technical documentation. If necessary, modify and rebuild the native plugin against the exact installed QLC+ and Qt versions. Recognizing the new product ID alone does not demonstrate DMX output.

### Expected behavior

- Automatically detect connection and disconnection, with clear device and output status.
- Recover reliably after reconnecting. Prevent unintended output or hazardous effects from resuming.
- Maintain continuous DMX output at a stable supported refresh rate.
- Switch between localhost Art-Net and SoundSwitch Micro directly in the console.
- Keep the system free of separate bridges, competing DMX senders and unnecessary background processes.
- Start dark. Connecting the dongle must not itself switch the console to physical output.

## 3. Actual physical lighting equipment

Use the photographs above. Count from the audience's left to right.

| Position | Manufacturer | Fixture | Type |
|---|---|---|---|
| 1 | Fractal Lights | Mini LED Gobo Spot | Moving head |
| 2 | Fractal Lights | PAR LED 12×3W | PAR |
| 3 | Fractal Lights | LED PAR 18×1W | PAR |
| 4 | Fun Generation | PicoSpot 45 | Moving head |
| 5 | Cameo | Superfly XS | Multi-beam effect |
| 6 | Cameo | Wookie 200R | Red laser |
| 7 | Fun Generation | PicoSpot 45 | Moving head |
| 8 | Eurolite | LED PARty Spot | PAR |
| 9 | Fractal Lights | Mini LED Gobo Spot | Moving head |

There are **nine physical fixtures** comprising four moving heads, three PARs, one Superfly XS and one Wookie 200R. Do not introduce additional virtual fixtures into the physical DMX output.

The fixtures are mounted along a horizontal black structure above and behind the DJ booth. The audience and dance floor are in front of the DJ. Use approximately 20 × 10 metres for planning and calibrate against the real room.

The audience is the main visual attraction. The lighting should originate from the DJ area and create visual depth across the dance floor.

## 4. Updated physical DMX channel information

I have inspected some of the physical fixtures. **These findings override earlier development assumptions.**

| Position | Fixture | Actual or current channel mode |
|---|---|---|
| 1 | Fractal Mini LED Gobo Spot | **12-channel mode confirmed** |
| 2 | Fractal PAR LED 12×3W | **Believed to be at factory default, exact mode unknown** |
| 3 | Fractal LED PAR 18×1W | **Believed to be at factory default, exact mode unknown** |
| 4 | Fun Generation PicoSpot 45 | To verify |
| 5 | Cameo Superfly XS | To verify |
| 6 | Cameo Wookie 200R | Reserved and inhibited |
| 7 | Fun Generation PicoSpot 45 | To verify |
| 8 | Eurolite LED PARty Spot | **Believed to be at factory default, exact mode unknown** |
| 9 | Fractal Mini LED Gobo Spot | Possibly 12-channel, verify independently |

The first Fractal moving head is explicitly configured for **12 DMX channels**. Previous research suggested 9-channel or 11-channel versions of similarly named fixtures. These may be different hardware revisions. Do not force an incompatible 11-channel definition onto the 12-channel fixture.

The mode settings on fixtures 2, 3 and 8 were not obvious. Research the actual defaults and verify their current modes. Preserve the existing physical modes wherever practical. Distinguish the DMX starting address, channel mode, automatic program, sound-active mode and master/slave mode.

The wattage and hardware revision of both outer moving heads are uncertain. Use the photographs, manufacturer manuals, displays and model labels. Request a close-up of a specific fixture's display or product label only when necessary. Continue independent work while waiting.

## 5. Fixture research and accurate definitions

Research the exact DMX channel charts for every fixture. Use official manufacturer documentation, QLC+ fixture definitions, Open Fixture Library and other reputable references.

- [Fractal Mini LED Gobo Spot 30W](https://fractallights.com/en/mini-led-gobo-spot-30w/)
- [Fractal Mini LED Gobo Spot 60W](https://fractallights.com/pl/l1910069-mini-led-gobo-spot-60w/)
- [Fractal PAR LED 12×3W](https://fractallights.com/en/par-led-12x3w/)
- [Fractal PAR LED 18×1W](https://fractallights.com/en/par-led-18-x-1w-2/)
- [Fun Generation PicoSpot 45 manual](https://images.thomann.de/pics/atg/atgdata/document/manual/424284_c_424284_en_online.pdf)
- [Eurolite LED PARty Spot](https://www.steinigke.com/mpn42110192-eurolite-led-party-spot.html)
- [Cameo Wookie manual](https://www.cameolight.com/en/downloads/file/id/2051002632)
- [Open Fixture Library](https://open-fixture-library.org/)

These are research starting points. Verify that each manual matches the actual hardware revision. Create accurate, editable `.qxf` definitions wherever necessary.

For every fixture establish its channel count and order, dimmer range, shutter open and closed values, RGB and white channels, color and gobo wheel positions, pan and tilt ranges, fine channels, movement speed, rotation, static positions, built-in effects, reset and calibration ranges, safe default values and blackout behavior.

Never blindly sweep unknown control channels through all 256 values. Unknown channels can trigger resets, automatic programs or unwanted functions. Where documentation is inconclusive, use controlled physical testing to identify the relevant channels.

## 6. DMX addressing and physical patch

The following starting addresses are **proposals only**. They were chosen to remain relatively compatible with the original software architecture.

| Position | Fixture | Proposed start | Channel mode |
|---|---|---:|---|
| 1 | Fractal Gobo Spot L | 161 | **12 CH confirmed** |
| 2 | Fractal PAR 12×3W | 121 | Default, verify |
| 3 | Fractal PAR 18×1W | 101 | Default, verify |
| 4 | PicoSpot 45 L | 225 | Prefer 11 CH if supported |
| 5 | Superfly XS | 141 | Prefer 5 CH if supported |
| 6 | Wookie 200R | 301 | Reserved and inhibited |
| 7 | PicoSpot 45 R | 257 | Prefer 11 CH if supported |
| 8 | Eurolite PARty Spot | 111 | Default, verify |
| 9 | Fractal Gobo Spot R | 193 | Verify 12 CH |

Inspect any readable displays. Preserve valid physical addresses wherever practical and adapt the software accordingly. Do not infer a starting address from an unreadable display.

If changes are necessary, provide one table with the fixture number, location, model, exact menu setting, display value, DMX start and channel mode. For example, fixture 1 would be the far-left moving head at `A161` in `12CH` mode if the exact manual and display confirm this notation.

Only give exact menu instructions after verifying them. I will physically operate the fixture buttons. Ensure no overlaps and use a single DMX universe unless there is a genuine technical reason to do otherwise.

## 7. Adapt the existing lighting engine to the real rig

The console was developed using four Vari-Lite VL3000 Spots in 28-channel mode, four Chauvet COLORdash Par-Quad 7 fixtures in 10-channel mode and a simulated laser. These mappings are incompatible with the physical rig.

**Changing QLC+ fixture profiles alone will not solve this.** The custom Python engine writes directly to DMX channels through QLC+. Adapt actual output generation.

Inspect and correct hardcoded assumptions about fixture counts, addresses, channel offsets and types, RGB and CMY mixing, color and gobo wheels, dimmers, shutters, pan and tilt, limits, fine channels, zoom and focus, physical filtering, laser simulation, timecoded playback, AutoLoop generation, selection masks, controller mappings, workspace validation, startup checks and output routing.

Use a lightweight fixture-specific translation layer where appropriate. Ideally, the existing engine keeps generating normalized intensity, color, pan, tilt, movement, gobo, shutter and effect parameters. Each verified fixture profile should translate those into correct DMX values. Avoid unnecessary abstractions or an excessive rewrite.

Preserve the previous visualization configuration separately as a backup or selectable profile if practical.

### Critical native plugin output filtering

The current native SoundSwitch plugin contains a hardcoded physical output allowlist based on the simulation.

```text
101–140
161–188
193–220
225–252
257–284
```

This excludes the proposed Superfly address and uses outdated channel boundaries. Update the physical filtering to match the **verified** physical patch.

- Transmit a complete 512-channel universe with all verified fixture channels available.
- Keep unpatched channels at zero.
- Exclude Capture-only simulation channels and the old simulated laser proxy.
- Keep physical laser emission independently inhibited.
- Prevent unintended fixture reset values.

Update installation integrity checks and workspace validation where necessary. Do not disable validation globally just to make the application launch.

## 8. Moving-head implementation

The four moving heads are the main visual component of the show. Coordinate the two models despite their different mechanical speeds, optics, channel layouts and color capabilities.

### Color handling

Verify actual color capabilities. For mechanical color wheels, implement accurate DMX positions, nearest available color matching, shared palettes, synchronized changes, independent inside and outside colors, alternating left/right combinations, complementary PAR colors and clean white positions. Hide wheel changes during darkness where appropriate. Avoid uncontrolled rainbow rotation and unintended split colors. Never send RGB values directly to a mechanical color-wheel channel.

### Movement calibration

Calibrate each head individually. Establish physical pan and tilt ranges, inversion, mounting orientation, center, fine-channel behavior, speed, mechanical acceleration and practical movement limits. Store editable per-fixture calibration values.

Mirrored formations must be visually symmetrical. Make both models resolve into intended positions together. Preserve the ability to override an AutoLoop's horizontal and vertical center through the XY pad.

### Required position presets

- Center and straight ahead
- Wide fan and narrow fan
- Cross, double cross and parallel
- Near, middle and far dance floor
- High aerial and ceiling
- Side sweep and vertical wave
- Inside pair and outside pair
- Left diagonal and right diagonal

Calibrate presets against the actual mounting orientation, practical movement limits and clearances.

### Gobos

Implement open spot, individual patterns, gobo selection, supported shake and rotation, coordinated changes and independent inside/outside patterns. Remove or disable unsupported controls. If focus is manual, do not show an electronic focus slider that appears operational.

## 9. PAR lights

Configure the three PARs from their verified channel charts. Fixture 2 is the Fractal 12×3W, fixture 3 the Fractal 18×1W and fixture 8 the Eurolite PARty Spot. Their current modes are believed to be defaults.

Support individual intensity and colors, supported RGB or RGBW channels, master and group dimming, independent control, color matching, alternating patterns, beat pulses, rhythmic chases, ambient dance-floor illumination and colors complementary to the moving heads.

Compensate for differences in brightness, optics and color reproduction. The placement is asymmetrical, with two PARs on the left and one on the right. Design patterns and level trims that keep audience coverage visually balanced. Update console layout, indicators and selection logic for exactly three PARs.

## 10. Cameo Superfly XS integration

The Superfly XS is a dedicated multi-beam effect near the center. Research its exact protocol and integrate it into the custom console.

Implement supported enable and disable functions, color selection, rotation, direction, speed, static looks, rhythmic accents, effect intensity, internal patterns and AutoLoop participation. Expose only parameters supported by the actual model.

Create a dedicated Superfly control area. Use it selectively for drops, buildups, transitions, drum fills, rhythmic accents and performance looks. Avoid leaving it active continuously. Its purpose is to punctuate musical moments and complement the moving heads.

## 11. Cameo Wookie 200R laser

The physical projector is a 200 mW red laser. The former implementation used simulated Capture graphics and virtual proxies. **Never send those simulated channels to the physical projector.**

Create an accurate fixture definition and reserve the address. Keep the projector physically isolated and emission disabled during setup and testing. Do not rely on software blackout or zero DMX values alone to inhibit emission.

Do not enable audience scanning, automatic emission, unattended laser playback, automatic triggering from AutoLoops, emission on startup or emission following USB reconnection.

Physical laser commissioning requires a qualified laser operator to verify mounting, beam termination, exclusion zones, interlocks and applicable safety requirements. The other eight fixtures must remain fully operational with the laser inhibited. Do not let laser commissioning block completion of the rest of the rig.

## 12. AutoLoops and professional lighting choreography

Adapt all 24 AutoLoops to the actual fixture capabilities and placement. Keep the artistic direction inspired by James Hype SYNC, FANTASM, WINSON, NVNS, Ely Oaks and professional festival lighting programming. Prioritize musical interpretation, intentional motion and cohesive visual composition.

### Movement

- Use fast, aggressive movement where musically appropriate, clean geometry, mirrored motion, symmetrical formations, coordinated crossing beams, delayed vertical waves and cascades.
- Resolve movements precisely on musical accents. Use intentional upward and downward sweeps, strong buildup acceleration, dramatic drop reveals and dark pre-positioning.
- Avoid random directions, unmotivated changes, abrupt starts and stops while illuminated, slow generic movement, excessive circles and visible resets between unrelated effects.
- Make the motion itself follow the music. Avoid relying on repetitive intensity pulses.

### Color

Use deliberate palettes and give every AutoLoop a distinct identity. Coordinate mechanical wheel colors and PAR colors. Preserve operator-selected color overrides and independent colors for fixture groups. Avoid excessive white, generic rainbow effects and unintended wheel spinning.

### Rhythm

Synchronize motion to beats and appropriate subdivisions. Preserve immediate pulse triggering, tap BPM, half/double speeds, configurable pulse depth, progressive buildup rolls, manual drop triggering and quantized AutoLoop changes. Use blackouts and negative space deliberately. **Keep strobe disabled during commissioning and for the school audience.**

Keep the LED wall synchronized with lighting. Use the Superfly creatively. Review every AutoLoop individually and adapt effects that no longer make sense with the actual inventory.

## 13. BPM and audio synchronization

Preserve and verify automatic BPM detection from Windows playback, including Spotify, rekordbox, browser audio and other applications using the selected Windows endpoint.

Inspect the actual audio configuration. Select the correct playback or loopback endpoint. Verify all of the following.

- BPM updates dynamically and is not stuck at 155.
- Manual BPM overrides still work. Holding BPM controls restores automatic following.
- Tap tempo immediately changes phase. Pulse activation begins on the button press.
- Beat resynchronization, half-time and double-time controls work consistently.
- AutoLoops follow the intended BPM.
- Analysis does not interrupt lighting performance. Playback remains stable when audio stops.

If rekordbox uses exclusive ASIO output that Windows loopback cannot capture, investigate appropriate available monitoring or routing solutions. Do not add latency to the DJ's master output.

## 14. Controller integration

### Behringer X-Touch

Adapt the X-Touch mappings to the actual rig. Use the following suggested fader arrangement.

| Fader | Assignment |
|---|---|
| 1 | Outer left Fractal moving head |
| 2 | Inner left PicoSpot |
| 3 | Inner right PicoSpot |
| 4 | Outer right Fractal moving head |
| 5 | Fractal PAR 12×3W |
| 6 | Fractal PAR 18×1W |
| 7 | Eurolite PARty Spot |
| 8 | Superfly XS effect parameter |
| Main | Grand master |

Update motorized feedback, bidirectional MIDI, LCD labels and colors, encoder rings, button LEDs, selection, mute and solo, bank switching, parameter editing and performance controls. Use the eighth fader for a meaningful supported effect parameter if the Superfly lacks a dimmer.

### Elgato Stream Deck XL

Preserve the existing custom plugin and 32-key layout. Adapt it to the real groups. Keep all ten pages — Live, Fixtures, Colors, Positions, Movement, Rhythm, Tempo, Presets, AutoLoops and Shows.

Maintain one-button access to Live and essential controls. Preserve dynamic feedback, BPM, active effects, selection, synchronized navigation, effect multipliers, color indication, hold and press actions.

**QLC+ must remain the single source of truth.** If either controller is missing, complete software configuration and validate the mappings virtually. Missing controllers must not block other work.

## 15. LED wall integration

Preserve the custom LED wall visual engine and verify that it launches on this computer. Inspect the GPU, monitors, display resolutions and refresh rates. Configure the renderer for the available hardware.

Verify smooth rendering, correct display selection, independent preview and program output, synchronized AutoLoop changes, colors and BPM, reliable blackout, correct master intensity and stable fullscreen operation. Minimize GPU load and prevent interference with DJ audio or DMX output.

Preserve the visual effects and scene library. Do not install Capture unless explicitly requested. The physical lighting rig and LED wall are the primary outputs on this computer.

## 16. Adapt the existing timecoded shows

Adapt **WINSON – Save The World** and **Alan Walker – Faded** to the real fixture definitions.

Preserve audio synchronization, cue timing, musical accents, choreography, formations, color relationships, movement direction, buildups, drops, blackouts and LED wall synchronization.

Inspect the actual QLC+ functions and scenes for old DMX values. Correct them or implement appropriate fixture translation. Updating the live engine may leave timecoded scenes unchanged. Preserve original audio files and timing. Keep both performances launchable through the Shows page.

## 17. Physical commissioning and testing

Proceed progressively. Confirm the real patch and keep the laser isolated before connecting the rig. Keep strobe disabled throughout. Verify the software route with the DMX cable disconnected first. Use one known fixture at low intensity before connecting a full rig.

### Phase A — Computer and USB

1. Inspect QLC Live and identify the correct executable.
2. Resolve the Micro V2 driver issue and verify Windows reports a working device.
3. Verify native plugin loading, enumeration, opening and successful USB transfers.
4. Verify continuous output and dark startup.

### Phase B — Fixture identification

1. Verify model revisions, channel modes and physical starting addresses.
2. Identify overlaps. Check the DMX cabling arrangement.
3. Verify DMX mode and compare the patch to the correct manufacturer documentation.

### Phase C — Individual fixture testing

Begin with one PAR at low intensity. Check dimmer, red, green, blue, white where supported and blackout. Repeat independently for the remaining PARs.

For each moving head check dimmer, shutter, open white, individual wheel colors, static gobos, pan, tilt, movement speed, fine movement, center, inversion and blackout. Test the Superfly separately. Use adequate mechanical clearance with no audience present.

### Phase D — Group testing

Verify all moving heads, inner pair, outer pair, left pair, right pair, all PARs, individual selection, mirrored formations, movement effects, shared and independent colors, master intensity, blackout, Stop All, AutoLoops, BPM synchronization, controller feedback and LED wall synchronization.

### Phase E — Reliability

Verify unplugging and reconnecting the USB interface, application restart, startup state, unexpected audio loss, controller disconnection, output switching, emergency blackout and recovery from failed USB transfers. Conduct loss tests on an isolated test fixture before relying on them with the rig.

**Streaming is the USB writer state. It cannot confirm physical DMX at a fixture.** Require actual confirmation of the correct physical response and record what was observed.

## 18. How to communicate with me during testing

You have direct access to the show PC. Perform all computer-side work yourself. When physical interaction is needed, give me short, specific instructions. Examples follow.

> Set the far-left moving head to address 161 and keep it in 12-channel mode.

> I am testing the second fixture at low intensity. Tell me whether it turns red.

> I am testing the two inner moving heads. Tell me whether they move symmetrically toward the center.

Do not ask me to execute PowerShell commands you can run, locate files you can find or edit XML, Python, QML, fixture definitions or configuration files manually. Work iteratively with me on physical observations until behavior is correct. Continue unrelated technical work while waiting for answers.

## 19. Performance and reliability requirements

Ensure immediate console response, smooth XY pad movement and slider dragging, stable continuous DMX, reliable detection and controller reconnection, and predictable recovery. Keep CPU and GPU load low. Eliminate flicker and intermittent artifacts.

Prevent process conflicts, unintended resets, automatic programs, competing DMX senders and startup output. Keep blackout immediately accessible. The event must run offline without unnecessary background applications.

Keep the system simple. Avoid unnecessary frameworks, services, dependencies and tests that contribute little to the final result.

## 20. Final deliverables

Complete and install the working configuration directly on the show PC.

- Working Micro V2 Windows driver, verified native plugin and confirmed hardware detection and reconnection
- Accurate physical fixture definitions and channel mappings
- Corrected QLC+ workspace, live lighting engine and integrated Virtual Console
- Calibrated positions and movement, accurate color wheels and gobos
- Three correctly configured PAR fixtures and integrated Superfly XS
- Independently inhibited laser configuration
- Adapted AutoLoops, performance presets and both timecoded shows
- Updated X-Touch and Stream Deck XL mappings
- Working LED wall integration and BPM synchronization
- Physical patch and calibration documentation, backup and rollback instructions
- A desktop shortcut named **QLC Live** with reliable one-action startup

Create an organized documentation directory.

```text
Documentation/
    Physical DMX Patch.md
    Fixture Channel Maps.md
    Movement Calibration.md
    Controller Mappings.md
    Hardware Verification.md
    Show Day Checklist.md
    Troubleshooting.md
    Backup and Recovery.md
```

### Required GitHub handoff to the development PC

**You are authorized and required to commit and push all project changes made on the show PC to [Maticcm/qlc-live](https://github.com/Maticcm/qlc-live).** The development PC must be able to pull the completed work later. Preserve the original installation and rollback backup locally.

1. At the start, locate or clone the repository, verify the remote URL and fetch the latest `main`. Preserve existing local edits. If you work directly in the installed application, copy your final changes back into the corresponding source files in the checkout.
2. Include all changes to the console, engine, native plugin source, fixture definitions, DMX patch, calibration values, QLC+ workspaces, controller mappings, AutoLoops, shows, LED wall, installer, build scripts and documentation. Record any driver, rebuild or deployment steps needed to reproduce the working setup on the development PC. Use portable paths and keep the original visualization profile available.
3. Review the staged diff and check for missed new files. This repository is public. Exclude credentials, tokens, private keys, device serials, machine-specific paths, unrelated local changes, music, vendor installers, private backups, logs, caches and incidental build outputs. Keep the source and build instructions needed to reproduce any changed binaries.
4. Commit with descriptive messages and push to `origin/main`. Fetch again before pushing and preserve any newer work. Never force-push. If branch protection or conflicting changes prevent a safe push to `main`, push a separate `show-pc-YYYYMMDD-HHMM` branch and report that it still needs merging.
5. Verify the pushed commit on GitHub against the local commit SHA and check that all intended changes are committed. In the final report, provide the branch, full commit SHA, clickable commit link, exact sync command for the development PC and any required rebuild or installation steps.
6. If authentication or connectivity prevents pushing, keep the local commits, finish independent work and retry. Report any remaining blocker and the exact recovery command. A local commit alone does not complete the GitHub handoff.

## 21. Execution priorities

1. **Fix the SoundSwitch Micro V2 driver.**
2. **Establish actual physical DMX communication on an isolated, verified test fixture.**
3. **Identify and correctly control all eight non-laser fixtures.**
4. **Correct movement, colors, dimmers and channel mappings.**
5. **Adapt the existing live console.**
6. **Make AutoLoops work properly with the physical rig.**
7. Verify BPM synchronization.
8. Verify controller integration.
9. Verify LED wall integration.
10. Adapt the timecoded shows.
11. Complete reliability checks and documentation.
12. **Push all project changes to GitHub and verify the remote commit as required in section 20.** Include completed changes even if some physical checks remain pending, and document their status.

Avoid spending hours polishing secondary functionality while basic physical lighting output is still broken.

## 22. Autonomous working instructions

- Work autonomously. Use the highest available reasoning effort for difficult technical problems.
- Be efficient with time and usage. Script repetitive work. Research exact documentation when necessary.
- Reuse existing implementations, preserve working functionality and avoid unnecessary installations, excessive tests and overengineering.
- Do not silently substitute unsupported features. Never overwrite working configurations without backups.
- Distinguish software validation from physical verification. Report outstanding checks explicitly.
- Ask me only when interaction or missing information genuinely requires my involvement. Continue independent work whenever possible.
- Continue through the driver, fixture definitions, console updates, software checks, physical commissioning and refinement. Do not declare the system ready until the relevant physical checks have been completed.

**The final objective is a fully commissioned, responsive, professional lighting control system running on this show PC and controlling the actual equipment in the reference photographs, ready for the school dance with the laser inhibited.**

Start immediately by inspecting the installed project, connected Micro V2, current Windows driver state, existing native plugin and actual fixture requirements. Then proceed through implementation, physical commissioning and refinement.
