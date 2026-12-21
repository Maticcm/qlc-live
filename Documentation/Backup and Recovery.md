# Build, deployment and rollback

Use the original Windows x64 QLC Live transfer kit with QLC+ 5.3.0 and Qt 6.10.2. Keep the installed music, runtime, QML modules and private state. This repository does not contain a complete runtime.

With Qt 6.10.2 MinGW x64 (qtbase and qtdeclarative), MinGW 13.1, Ninja and CMake on PATH, set QTDIR to the Qt prefix. From the repository root in PowerShell run

```powershell
cmake -S work/plugin-build-source -B build -G Ninja -DCMAKE_BUILD_TYPE=Release "-DCMAKE_PREFIX_PATH=$env:QTDIR"
cmake --build build --target soundswitch school_test school_replay soundswitch_protocol_tests ss_smoke
& ./build/soundswitch/school_test.exe
& ./build/soundswitch/school_replay.exe outputs/Live/physical.json outputs/Live/Live.qxw
& ./build/soundswitch/soundswitch_protocol_tests.exe
& ./build/soundswitch/soundswitch_plugin_smoke_tests.exe (Resolve-Path ./build/soundswitch/soundswitch.dll) --allow-no-hardware
```

With the rig isolated and applications closed, back up the entire installation, personal QLC+ settings, QLC DJ state and XL plugin. Copy the new DLL into App/Plugins. Copy Deck.qml, live.py, motion.py, playback_tempo.py, engine.py, mix.py, surface.py, check_school.py, physical.json and Fixtures from outputs/Live into Live. Use the installed runtime to run check_school.py with -B -X utf8. Copy bindings.cjs, keys.json and plugin.mjs from work/xl/local.qlc.livexl.sdPlugin to the corresponding Stream Deck plugin folder. Restart Stream Deck when idle. Keep Live.qxw as the logical patch. Never substitute the old Micro updater DLL for this build.

For rollback, isolate DMX, stop and close Live and Stream Deck. Preserve any newer edits first. Restore the complete saved installation tree, the XL copy and the QLC DJ state from the local rollback directory. The registry export is only for restoring affected QLC+ preferences if needed. The original simulator DLL is unsuitable for this physical patch. Keep the cable disconnected and launch on localhost. No driver rollback is required.
