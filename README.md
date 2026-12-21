# QLC Live

A Windows lighting console built into QLC+ 5.3.0 with a synchronized GPU LED wall, 24 AutoLoops, a Behringer X-Touch surface, a ten-page Stream Deck XL profile and two timecoded workspaces. This edition runs independently of Capture.

**The public repository contains source code.** The private transfer kit contains the tested application binaries and local music files. To use that kit on Windows 11 x64, run **INSTALL.cmd** in its root as the normal desktop user. The installer finds Python 3.12 x64 or downloads the signed 3.12.10 installer. It creates a private environment, checks both tracks, runs the GPU check and adds a **QLC Live** shortcut.

## Run the desk

Start with the desktop shortcut. Opening the QXW file in a stock QLC+ installation skips the Python controller and custom UI. Use **Live** for performance, **Visuals** for the GPU wall and **Shows** for synchronized playback. Strobe starts off. Full depth can produce full-screen flashes. The tested patch uses four spots, four PARs and a simulated laser. Each launch starts on localhost Art-Net port-address 0. Open **Art-Net / DMX** at the top right of any page. A connected SoundSwitch Micro appears automatically. Choose **SoundSwitch Micro** to send the current mix to USB. Selecting Art-Net closes USB. The same Micro reconnects automatically while selected. Confirm the actual fixture modes and addresses before enabling physical output. The USB path sends only the eight patched lights and zeros the simulated laser and all other slots. Physical DMX and hot-plug behavior still need hardware verification.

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
cmake --build work/plugin-build --target soundswitch soundswitch_protocol_tests ss_smoke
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
6. For separate installation media, use a clean populated tree before the first launch. Place the signed Stream Deck 7.5.1.22901 MSI and Microsoft Visual C++ x64 14.44.35211 runtime under `installer/Packages` as `StreamDeck.msi` and `VC_redist.x64.exe`. Review the hashes in Setup.ps1 if you build different binaries. Run `py -3.12 installer/build_media.py`. The builder creates Lighting.zip and updates the kit hash in Setup.ps1. Keep private media off GitHub.

The X-Touch uses MC over USB. Use the plugin-installed **QLC Live XL** profile to enable two-way page control. The supplied native SoundSwitch module uses WinUSB. Test hardware separately in an appropriate workspace before considering physical use. The laser simulation is a preview only.

## Source and notices

The [native plugin](work/plugin-build-source) derives from [QLC+ SoundSwitch integration](https://github.com/jloops412/qlcplus-soundswitch-integration/tree/14f2d64958ef0455402fcaeadd9509f3be68fde9) with build files and interface sources matched to QLC+ 5.3.0. See the [upstream license](work/plugin-build-source/LICENSE), [notices](work/plugin-build-source/THIRD_PARTY_NOTICES.md) and [QLC+ license](work/plugin-build-source/interfaces/COPYING). The USB archive includes the matching QLC+ source tree separately. [Lucide notices](outputs/Live/Glyphs/LICENSE.txt) apply to the icon artwork. Vendor applications, music, controller photos, workstation credentials, local history and private configuration are excluded from this repository.
