# QLC Live

A Windows lighting console built into QLC+ 5.3.0 with a synchronized GPU LED wall, 24 AutoLoops, a Behringer X-Touch surface, a ten-page Stream Deck XL profile and two timecoded workspaces. This edition runs independently of Capture.

**1.5.8** · [Wookie default cue](outputs/Live/Operator%20guide.md#superfly-and-position-cues) supports local save and disarmed recall across restarts.

**1.5.7** · Superfly now follows strip 8 throughout all 24 AutoLoops on the Micro.

**1.5.6** · [Superfly strobe options and Wookie position cues](outputs/Live/Operator%20guide.md#superfly-and-position-cues) include a slow rotation default, optional FX blackout during strobe and local cue recall.

**1.5.5** · [X-Touch strobe and pulse controls](outputs/Live/X-Touch.md) add GROUP tap and hold, SCRUB + jog rate preset and live Hz adjustment.

**1.5.4** · [X-Touch bank diagrams](outputs/Live/X-Touch.md) cover eight banks, including AutoLoops and LED wall control. The XL stays at 1.5.2.0.

**1.5.3** · Both native shows now have eased direction changes, scored rests and drop cues. AutoLoops anticipate the next formation and all wall scenes share the new beat response. [Playback and verification](Documentation/Regression.md) · [Install or update](Documentation/Updates.md)

**1.5.2** · Use [Install or Update.cmd](installer/Install%20or%20Update.cmd) in the full private kit for a new PC or an existing school installation. This release fixes transient lights after blackout, simultaneous control gestures and missed wheel, key and tempo steps. [Results](Documentation/Regression.md)

**1.5.1** · Background USB discovery removes a periodic Art-Net stall. Playback handoff follows the final measured pose. Temporary loop keys recover after controller loss. Both native shows now have scored wall sequences under Autopilot. [Release evidence](QUALITY_REPORT.md)

**Existing school installation** • Close QLC+ and exit Stream Deck, then run [Update.cmd](installer/Update.cmd) from a checkout or use [Update.ps1](installer/Update.ps1) by itself. See [update and rollback](Documentation/Updates.md). This updates the current Windows x64 per-user kit. For a new PC, run INSTALL.cmd in the private transfer kit. Python 3.12 x64 is detected or downloaded by the installer. Music, credentials, the QLC+ application, graphics dependencies and vendor installers are private.

[Quality report](QUALITY_REPORT.md) · [Issue register](QUALITY_AUDIT.md) · [Control inventory](Documentation/Inventory.md) · [Regression results](Documentation/Regression.md) · [Physical checklist](Documentation/Commissioning.md)

## Run the desk

Use the QLC Live shortcut. Opening Live.qxw alone bypasses the controller. **Live** runs the desk, **Shows** starts native timecode, and **Visuals** controls the wall. QLC+ sends the logical patch on loopback Art-Net port-address 0. The school profile can select a single ready Micro at startup with the rig stopped under blackout. Switching to USB requires Stop all and Blackout. A failed Micro needs operator recovery. Streaming does not prove optical output.

The [physical rig](Documentation/Physical%20DMX%20Patch.md) has four moving heads, three PARs, Superfly and a separately inhibited Wookie. Go Live enables the colored derby on strip 8 by default. FX OFF keeps it silent across loop changes and blackout restores. The physical laser never follows preview graphics or AutoLoops. Use the school plugin built from this tree. The historical MicroV2 updater, SHOW-PC handoff, legacy DJ Lighting project and standalone show launchers predate this release. Do not install those over Live.

- [Operator guide](outputs/Live/Operator%20guide.md) and [AutoLoop mappings](outputs/Live/AutoLoops.md)
- [Wall controls](outputs/Live/Visuals.md) and [scene director](outputs/Live/director.py)
- [X-Touch control map](outputs/Live/X-Touch.md) and [Stream Deck XL](outputs/Stream%20Deck%20XL/Guide.md)
- [MCP authoring tools](outputs/QLC%20DJ/README.md) and [workspace compiler](outputs/Live/build.py)

## Build from a clean checkout

Use a short checkout path on 64-bit Windows. The commands below run in PowerShell from the repository root. The private app folder must be writable because the theme loader prepares a QML extension there at launch.

1. Extract the Windows x64 distribution of [QLC+ 5.3.0](https://github.com/mcallegari/qlcplus/tree/f0f302f901b0bb56c2e8d5d6838c3aeed20013c0) into `outputs/App` with `qlcplus5.exe` directly inside it. The matching version of Qt is 6.10.2 MinGW x64. Keep the fixture definitions, QML, platform plugins, audio and network libraries together.
2. Install Qt in `work/qt/6.10.2/mingw_64` and MinGW 13.1.0 in `work/qt/Tools/mingw1310_64`. Install CMake and Ninja. Build both native modules.

```powershell
$qt = (Resolve-Path work/qt/6.10.2/mingw_64).Path
$cc = (Resolve-Path work/qt/Tools/mingw1310_64/bin).Path
$env:PATH = "$cc;$qt/bin;$env:PATH"
cmake -S work/plugin-build-source -B work/plugin-build -G Ninja "-DCMAKE_PREFIX_PATH=$qt" -DCMAKE_BUILD_TYPE=Release
cmake --build work/plugin-build --target soundswitch school_test school_replay soundswitch_protocol_tests ss_smoke
Copy-Item work/plugin-build/soundswitch/soundswitch.dll outputs/App/Plugins
& work/plugin-build/soundswitch/soundswitch_protocol_tests.exe
& work/plugin-build/soundswitch/soundswitch_plugin_smoke_tests.exe (Resolve-Path outputs/App/Plugins/soundswitch.dll).Path --allow-no-hardware
& ./outputs/Live/WallVideo/build.ps1
```

3. Supply the original synchronized PCM WAVs at `outputs/Faded/Faded.wav` and `outputs/Save The World/Save The World.wav`. Keep the original track starts and edits. The expected lengths are approximately 212.43 and 195.14 seconds. The repository includes compiled cue data and the two show generators. Regenerating cues requires SciPy, NumPy and soundfile. Playback uses the existing cues.
4. Install the dependencies and package the controller profile. The XL image states are included, so the profile build needs only Python. To regenerate icons, install the Node dependencies with `npm ci --prefix work/manual` and run `node art.cjs` from `work/xl`.

```powershell
py -3.12 -m venv outputs/runtime
$py = (Resolve-Path outputs/runtime/Scripts/python.exe).Path
& $py -m pip install -r requirements.txt
Push-Location work/xl
& $py pack.py
Pop-Location
```

5. For a development run, use `outputs/Check system.cmd` after copying `outputs/App/qml/QtQuick/Controls/Basic` into `outputs/App/QtQuick/Controls/Basic`, or run `& $py -X utf8 outputs/prepare.py --install` in a **local working copy**. That mode resolves music paths for the current machine. Keep the relative paths in version control. Launch `outputs/Start Live.cmd`. The app uses localhost ports 18490, 18494 and 18495. Avoid competing instances. Keep controller session files private.
6. For separate installation media, use a clean populated tree before the first launch. Place the signed Stream Deck 7.5.1.22901 MSI and Microsoft Visual C++ x64 14.44.35211 runtime under `installer/Packages` as `StreamDeck.msi` and `VC_redist.x64.exe`. Review the hashes in Setup.ps1 if you build different binaries. Run `py -3.12 installer/build_media.py`. Use the tested native DLL hash or verify a fresh build and pin its digest first. The builder creates Lighting.zip and updates the kit hash in Setup.ps1. Keep private media off GitHub.

The X-Touch uses MC over USB. Use the plugin-installed **QLC Live XL** profile to enable two-way page control. The supplied native SoundSwitch module uses WinUSB. Test hardware separately in an appropriate workspace before considering physical use. See the commissioning checklist before connecting any output.

## Source and notices

The [native plugin](work/plugin-build-source) derives from [QLC+ SoundSwitch integration](https://github.com/jloops412/qlcplus-soundswitch-integration/tree/14f2d64958ef0455402fcaeadd9509f3be68fde9) with build files and interface sources matched to QLC+ 5.3.0. See the [upstream license](work/plugin-build-source/LICENSE), [notices](work/plugin-build-source/THIRD_PARTY_NOTICES.md) and [QLC+ license](work/plugin-build-source/interfaces/COPYING). The USB archive includes the matching QLC+ source tree separately. [Lucide notices](outputs/Live/Glyphs/LICENSE.txt) apply to the icon artwork. Vendor applications, music, controller photos, workstation credentials, local history and private configuration are excluded from this repository.
