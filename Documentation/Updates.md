# Updating the school PC to QLC Live 1.5.3

**One launcher for a new or existing PC**
Close QLC+ and exit Stream Deck through the tray. Double-click **Install or Update.cmd** in the full private kit. INSTALL.cmd calls the same launcher. It looks for the desktop shortcut and installed kit marker before using the default folder. With several marked installations and no matching shortcut it asks for an explicit folder. Run from a local folder or a USB drive.

- On a new machine it verifies the private packages, installs the Windows runtime and Stream Deck host if missing, uses Python 3.12 x64 or downloads the signed installer, creates the per-user console, configures both shows, the LED engine, SoundSwitch plugin, X-Touch support, XL plugin and bundled profile, and creates shortcuts.
- On a provisioned machine it updates changed software, restores a missing XL plugin, verifies its files and saves rollback copies. Standard vendor prerequisite installers and shortcuts run during fresh setup. The private launcher can also install the missing Stream Deck host during an update. A driver or firmware change is outside this installer. Existing show audio, calibration, custom media, memories and personal Elgato profiles stay in place.
- On completion open Stream Deck and select **QLC Live XL**. Use **Check system.cmd** on the installed desk. If Stream Deck starts during host installation, quit it from the tray and run the same launcher again.
- GitHub excludes the full Windows runtime and copyrighted audio. For an existing installation the standalone updater below works without the private kit.

Use the Windows account that runs the show. The updater is for the private Windows x64 QLC Live 5.3.0 school kit with a complete runtime, local media, Live/physical.json and the original application layout. A Git checkout alone cannot run the desk. A development installation with Capture uses different paths.

1. Stop all output, engage blackout, leave the workspace on loopback Art-Net, close QLC+ and exit Stream Deck through the system tray. Let Live finish saving.
2. Run **installer/Update.cmd** from the updated checkout or the new kit. To use only [Update.ps1](https://raw.githubusercontent.com/Maticcm/qlc-live/main/installer/Update.ps1), save it in an empty directory and run the first command below there. The second command selects a specific installed folder if several copies exist.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\Update.ps1
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\Update.ps1 -Root "D:\QLC Live"
```

3. Wait for **Verified QLC Live 1.5.3**. Start Stream Deck, select the plugin-provided QLC Live XL profile and launch the QLC Live shortcut. The installer restores the plugin if missing. The .streamDeckPlugin file remains available for manual recovery. A previously imported static profile may still display the old layout. The plugin-provided profile supports page following. Keep the existing personal profiles.
4. Check the output route before taking live. The updater preserves the existing preferMicro setting. Complete the [commissioning checks](Commissioning.md).

The desktop QLC Live shortcut takes precedence over the default folder under LocalAppData/Programs. Use -Root if the intended shortcut is dated. The script prefers the adjacent QLC-Live-1.5.3.zip. Without it, it fetches the archive from this repository. For offline use copy the matching PS1 and ZIP together. SHA-256 is checked before extraction. No elevation, driver installation, permanent execution-policy change or Python download is needed for an update.

The XL plugin and profile stay at 1.5.2.0 for this console release. Turn on Visuals Autopilot to follow the two songs. Enable loop linking for live material.

### Recovery

- A checksum error means the ZIP and script do not match. Obtain both from the same commit. A missing dependency or mismatched QLC+ executable requires the complete private school kit.
- If the route needs repair, close all senders and launch the original Live shortcut in isolation to restore the known loopback patch. Close cleanly before retrying. Do not edit the fixture addresses to bypass the check.
- Files replaced during the update are backed up in `Backups/Pre-1.5.3-…` inside the installation. Failure during installation or validation runs a file rollback. Abrupt power loss or locked files can interrupt rollback. Keep the backup until commissioning is complete.
- To revert after success, close both apps. Copy the contents of the backup's app folder back over the installation and the plugin folder over `%APPDATA%\Elgato\StreamDeck\Plugins\local.qlc.livexl.sdPlugin`. Consult changes.json for newly added files without predecessors. Preserve local changes before removing any such file.
- The update changes application code, the project-built SoundSwitch module, XL files and manuals. It upgrades the two stock shows independently. A matching original sequence signature allows changes to those step values only. Edited sequences are skipped. The installer backs up Live.qxw when changing it. It excludes media, calibration, memories, saved mix, custom colors, wall settings, credentials and unrelated Elgato profiles. Keep custom source edits under version control. The backup includes changed source files.

### Release build

Rebuild the plugin and profile with work/xl/pack.py. After independently verifying and pinning the native build in Setup.ps1, run `py -3.12 installer/build_update.py path\to\soundswitch.dll`. Commit the generated archive and matching Update.ps1 together. Use Install or Update.cmd in the private kit on a fresh machine or for an in-place upgrade.
