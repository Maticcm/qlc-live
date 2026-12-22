> Transfer edition. Capture is omitted. References to its stage and cameras describe the original workstation. Use the QLC Live desktop shortcut.

# QLC+ Live · Operator guide

[AutoLoops, BPM holds and live Strobe](AutoLoops.md)

[Start Live](Start%20Live.cmd) · [X-Touch](X-Touch.md) · [Stream Deck XL](../Stream%20Deck%20XL/Guide.md)

Use **Start Live.cmd** for the integrated console. Close any other timecode sender first. The launcher opens the private QLC+ 5.3 workspace and LED wall. Leave the engine running. The desk starts on local Art-Net 0.

## Switching DMX output

Use **Art-Net / DMX** at the top right of any page. **Stop all** and **Blackout** remain accessible above the menu.

- **Art-Net** sends logical universe 1 to 127.0.0.1, Art-Net port-address 0. The launcher restores this virtual route before startup.
- **SoundSwitch Micro** requires a valid school patch, one ready device, Stop all and Blackout. With preferMicro enabled the desk requests this automatically at startup. Otherwise open the output menu under blackout and choose Micro.
- **Streaming** describes the writer. It cannot confirm light output. After loss, Stop all, engage Blackout, reconnect, wait for enumeration and use Retry USB if Fault is shown. Restart Live under blackout if needed.
- Physical DMX starts at 161, 225, 257 and 193 for the four heads, 121, 101 and 111 for the PARs, 141 for Superfly and 301 for the independently inhibited Wookie. The Capture proxies cannot address USB. Check the physical patch before launch.
- QLC+ may mark a route change as an edit. You can discard that change on exit. Even if saved, the Live launcher restores the local Art-Net route next time. Always launch through the shortcut.

## Capture cameras

Audience preview · Faded Spot project

Gamma is the centered audience view at 14°. Alpha is a closer front view at 21° and Beta is the side view at 15°. Each camera has 27% bloom and 4% flare. The visualizer uses adaptive quality with a preference for detail. Use the expand arrow on a view header to switch between the large view and the four panes. Camera framing is independent of fixture optics. For this virtual rig, Positions starts at 50% Edge and 35% Zoom. Check focus at the actual throw distance when the fixtures are available.

## Center laser preview on Art-Net only

On Micro, the separate operator panel starts disarmed. Keep it inhibited during general use. Preview rays, formulas and scores below describe the virtual destination only.

With **Go live** active and the grand master above zero, click **Laser FX** under the eight fixture meters. Use a lighting page for the left fixture column. The AutoLoops page also has a shortcut below the pads.

- **Auto** is the default. Start an AutoLoop to drive the laser. **Waiting** means no eligible loop is playing. **Rest** means the score has gone dark or its level has reached zero.
- **Manual** plays the last chosen shape and opens the editor. Clicking any of the twelve shapes also starts Manual immediately. Laser level, width and direction are independent of fixture selection. Manual speed scales the top FX multiplier. In Auto, the speed buttons adjust the shared loop multiplier.
- **Off** silences only the laser. Pick **Auto** to rejoin a running loop on its current beat. **Back** and navigation leave the mode alone.

The active shape appears in the fixture column and the editor shows the seven virtual rays. The schematic uses the emitted channel values. Use Capture for the actual virtual optics. The Wookie is outside the eight lighting selections. Auto follows the latest active loop across unmuted groups. A manual override stays in place through loop changes. Blackout, Stop all, Clear FX, zero master, leaving live mode and timecode cancel manual output and suppress prior Auto cues. After blackout choose Auto again or launch a fresh loop in Auto mode. A deliberate Off remains off. [Laser score for all 24 AutoLoops](AutoLoops.md#laser-score)

| Destination | Patch on QLC+ universe 1, local Art-Net 0 | Purpose |
| --- | --- | --- |
| Cameo Wookie 200 R, ID 301 | 301–309 | [Cameo nine-channel profile](https://www.cameolight.com/en/downloads/file/id/65088370). The Live engine keeps all nine slots at zero. |
| Capture proxy layer | 321–474 | Seven co-located Alpha Beam 700 Standard simulations, units 901–907. These addresses are reserved for rendering only. |

[Capture Student Edition](https://www.capture.se/Downloads/Student-Edition-Fixtures) has no native Wookie. The seven sources at the center of the truss represent a single projector. This is an artistic preview. The scanner patterns, brightness, divergence and physical safety of a real projector cannot be inferred from it. Keep this workspace on loopback. The saved project already contains the rays.

## Performance workspace



The top navigation follows the Stream Deck XL. **Live** corresponds to Home. The left fixture list, top transport, right master and bottom performance controls stay in place. The right-hand **Active layers** rows open the relevant editor. Selection changes the scope of the next edit. Master, blackout, tempo and Stop all are global.

- **Live** shows a schematic aim monitor driven by live positions, colors and levels. Click it for XY control. Use Capture for optical coverage and haze. All twelve looks and two banks of twelve AutoLoops target the current selection. Switch banks without stopping a loop. The running name stays above the pads. Use Now, Beat or Bar to set the next launch. Loop energy is beside the two group masters.
- **Quick color** edits the selected A or B swatch. On a base look, choosing a color also plays that side. With a loop running, Artist colors restores the programmed palette. Use Palette for pairs and detailed mixing.
- **Fixtures** has the eight channel faders in X-Touch order. The cap shows the programmed level and the meter shows estimated output. The tall master meter displays the strongest live channel. **Banks** opens X-Touch assignments and playback trims.
- **Colors** edits A/B, saved colors, pairs and timing. **Positions** combines formations, XY, optics, gobos and memory. **Movement** combines motion paths, order, formation and speed. **Rhythm** includes eight fixture selectors with output meters. Both edit base layers. A running AutoLoop can take precedence. Check Active layers and choose Release selected loops to expose the base.
- **Tempo** controls the Windows source, layer rates, easing and envelopes. **Presets** recalls looks and exposes all eight X-Touch playback levels. **Shows** holds both timecoded tracks and eight stored scenes. The waveforms are static track overviews. During playback the meters and aim display use fresh QLC+ channel readback. They cannot measure optical output.
- **AutoLoops** shows each opening palette and an eight-step accent pattern. The bar under a running pad follows its phrase. Amber marks queued launches. Select Now, Beat or Bar in the inspector. Use Release selected to affect the selection or Stop all loops to release the entire rig.

Drag encoders vertically or use the wheel. The lower strip groups accent, strobe, pulse and Drop from left to right. The grand master stays on the far right. The XL controls share the existing actions and X-Touch MAIN still controls the same master.

## First minute

1. Start with **Grand master** low. After a restart the last tempo returns with output off. To recover the previous mix, press **Shows → Recall last mix** before **Go live**. Check mutes, aim, level and master.
2. Select **All → Vocal** for a warm still focus over a violet floor. Press **Go live**, then bring the master up. Tap **Tap BPM** on four consecutive beats.
3. Choose **Spots → Positions → Fan**, then **Movement → Wave**. Choose **PARs**, set amber and press **Rhythm → Chase**. The moving heads keep their blue or warm color and vertical motion while you edit the PARs.
4. For a build, choose **All → Build**. Eight movement steps bring the shafts together. Tap **Tap pulse** on the first beat, use **Faster ×2** as the music lifts and press **DROP** on the downbeat. Use **End roll** to back out instead.

| Control | What happens |
|---|---|
| Blackout | Suppresses light. The clock and show audio continue. Strobe ends. Press again to reveal the current output. |
| Stop all | Ends show playback and live output. The mix remains available. Check the master before pressing Go live. |
| Clear FX | Removes movement, rhythm, color animation and roll from the selection. Keeps base aim, color A and levels. This also ends strobe. |
| Lost engine | Use **Stop and clear output** on the connection screen or **Show native emergency controls** for QLC+ blackout. A receiver can hold its last frame on signal loss. |
| Reset rig | In Fixtures, confirm the second press to return to defaults with live output off. |

## Build a look

**Select.** The first four entries are spots and the next four are PARs, each in audience order. A mint side mark indicates selection. Press a row to toggle a fixture. Groups replace the selection. **None** clears it without cutting any light. **Invert** selects its complement. With mixed settings, check the layer readouts. A slider shows the first applicable fixture. Editing it gives the selection a common value.

**Color.** The top A/B controls choose which swatch you edit. The lower A/B controls choose what plays. Pairs alternates adjacent fixtures, Wave passes the two colors down the row and Drift blends the row together. **Save color** followed by one of six slots records the edited swatch. Set Color fade to zero for a direct change. RGB controls translate to continuous CMY on this virtual spot.

**Aim.** Select spots. **Movement → Still** returns to the base formation. In **Positions**, Near, Mid and Far target the virtual floor roughly 5, 10 and 18 m forward. The hollow square is the first selected base target. Numbered marks include movement and fan offsets. Drag the pad or use the one-degree nudges. A negative fan crosses, a positive fan opens. **XY / Fast** follows the latest drag with bounded speed. **XY / Move speed** follows the speed setting. Zoom, Edge and Gobo affect the spots only.

**Move.** Pick the base formation, then a path. Travel sets size. **Tempo** controls movement and rhythm order and phase independently. Mirror pairs the inner and outer heads. Reverse changes travel direction. Freeze brakes to a hold. Release rejoins the running path. Use **Move dark** before changing aim to hide the reposition. The heads dim, move, settle and fade back in. Switch it off again before continuously dragging.

**Shape the handoff.** Start with Flow and 420 ms. Use Soft for longer reveals or Snap for a fast entrance with a braking tail. The 100–1800 ms setting is a minimum for automated transitions. Long throws can take longer. Large moves at high rates shrink to stay within the programmed travel envelope.

**Mix.** Each fixture has a level and mute. **Solo** isolates the selection while held for up to eight seconds. **Unmute** clears all mutes. Fixtures provides two group masters, per-fixture hits and accent strength. Held hits expire after four seconds. Hit, Hold and Solo require live output with blackout released. Stop and blackout clear temporary accents. The X-Touch and console can hold the same fixture independently. Changing selection during an XY or intensity drag discards stale edits. Start a new drag to edit the new selection. The faders accept up and down arrow keys. Dials and horizontal sliders accept left and right arrows. Banks contains playback levels, color combinations and the six X-Touch bank choices. The twelve Looks apply to the selection. They replace multiple attributes at once. For a single adjustment, edit that layer directly.

## Clock and pulse

**Windows audio** starts with Live. It analyzes the Windows default playback output in memory using WASAPI loopback. No microphone or recording file is used. In Tempo, the device name and detector status appear next to Windows audio. Turn this off to use a fixed native QLC+ tempo. If you change playback devices, switch Windows audio off for two seconds and back on. Route Spotify or rekordbox to the monitored output. Exclusive ASIO output may bypass it.

The detector needs several seconds of rhythmic audio. The toolbar receives whole BPM. Listening or No audio holds the last value until a stable rhythm returns. Breakdowns and syncopation can cause half-time or double-time readings. Tap to override and hold a tempo key to follow again. This tracks tempo, not the song's bar position. Press Resync on a downbeat to line up the phrase. Timecoded shows retain their own timing.


**Tap BPM** estimates 50–220 BPM from up to seven taps. Intervals below 240 ms are ignored for tempo. A gap above 1.45 seconds starts a fresh series. The tempo keeps running. Use −/+ for one-BPM changes or **Resync** on a downbeat to realign phase. Hold a tempo key for 600 ms to follow the QLC+ toolbar again. Manual tempo retains tenths.

Global speed runs from ¼× through 8×. In **Tempo**, set Motion, Rhythm or Color to a fixed multiple to follow the base BPM independently. Select Global to link it again. For a steady fan over an accelerating chase, set spot movement to 1× and leave PAR rhythm on Global. FX BPM shows the requested speed. The engine halves overly dense rates in musical steps and limits travel.

**Tap pulse** also starts a roll on the selected fixtures. The opening begins on press from the current level. Set **Tempo → Pulse rise** to 0–200 ms. Fast rolls shorten the opening. At 100% depth each target goes fully dark between peaks. At 0% it holds its configured peak. Fixture levels, trims and master still apply.

- **Faster ×2** halves the interval. **Slower ½×** doubles it. Range is four beats to one eighth of a beat. Dense rolls pass between fixtures or reduce contrast on small selections.
- **End roll** reveals the underlying rhythm. **DROP** replaces the roll targets with an accented cyan opening, Bloom and alternating inner/outer PARs. Without a roll it uses the selection. The smaller **Drop** look recalls the palette and movement without the performance trigger.

## Memories and shows

**Positions → Store** saves all four base positions and optics in one of six slots. Recall applies to selected spots. **Shows → Store look** saves the whole rig, trims, playback levels, mutes and multiplier. Choose one of eight slots to overwrite it. Six come prefilled. **Swap back** exchanges the last recalled scene with the preceding state. Scene recall leaves BPM, blackout and grand master under operator control.

The engine saves edits to **last-mix.json** after a short idle period and on orderly exit. Recall last mix restores the previous session while stopped. Live output, momentary hits, freeze, blackout, strobe lock, roll and playback transport do not resume automatically.

**Shows → Faded** and **Save The World** use native QLC+ timecode and the original WAV. Check WAV indicates a missing or wrong-duration source. Restore the exact file and restart. During playback the sidebar shows QLC+ channel readback. The elapsed display estimates time since the start command. Take live returns to the manual mix. Stop show leaves output stopped.

## Manual strobe

Leave strobe off at the school dance. Even an on-screen preview can trigger photosensitive viewers. See the [Epilepsy Foundation guidance](https://www.epilepsy.com/what-is-epilepsy/seizure-triggers/photosensitivity).

X-Touch GROUP mirrors the strobe button. Hold SCRUB and turn the jog wheel to preset the rate, or turn the wheel during strobe. The footer dial requests 1–20 Hz in 0.1 Hz steps. Micro rounds to whole 40 Hz writer ticks. Tap to latch, press again to cancel or hold at least 350 ms and release. Depth scales the selected dimmers. The Superfly white LEDs are fixed intensity and independent of the colored derby. The wall link defaults off on new installs. Check existing settings under Visuals → Sync.

Use the locked key, XL Home → End strobe, X-Touch GROUP, SAVE or CANCEL, Blackout or Stop all to end it. The gate expires on loss of the console heartbeat.

## Controller references

- [X-Touch mapping tables](X-Touch.md). Use the full-size controller in USB MC mode. MAIN stays on grand master. Printed DROP resynchronizes the clock. TOUCH fires the lighting drop.
- [Stream Deck XL pages and installation](../Stream%20Deck%20XL/Guide.md). Top right always blacks out. Bottom left always stops. Tap BPM stays at bottom right. The neighboring key is Resync except on AutoLoops, where it selects Hold. The X-Touch handles continuous changes and the XL handles cues and selections.
- See the physical patch and commissioning checklist in the distribution Documentation folder.

## Superfly and position cues

**Rhythm → Superfly XS** starts with Slow selected. On Micro, Go Live enables the colored derby on strip 8. All 24 AutoLoops follow its programmed level and color throughout the phrase. FX OFF survives loop changes, Stop and blackout restore within the session. After USB loss, use FX ON to re-enable the derby. Static parks it. Slow and Fast use DMX 140 and 200 on channel 144. Use FX only before changing the color independently. The [Cameo five-channel table](https://portal.adamhall.com/api/v1/customer-dlc/article/download/d6775fba-a4c9-4534-8900-8a5f5602989d) distinguishes indexing from continuous rotation.

**Strobe · Sync FX** lets the white bank follow the shared strobe and gates the colored derby with it. Switch to **Strobe · FX dark** to blank both sources during a manual strobe without disturbing the motor or the saved look. Stopping strobe restores the underlying state. These choices apply to console and X-Touch gestures. The fast white lead offers 0, 25 or 50 ms for periods shorter than eight writer ticks. Start at 25 ms. The writer rounds to 25 ms ticks and a lead equal to a full period wraps to zero. At lower speeds the previously measured 25 ms lead remains fixed. Actual optics can lag.

**Positions → Wookie** opens the local operator panel on USB. A qualified operator can associate a verified cue with the selected heads and their base aim, XY and spread. Save for position stores the seven fields only for this session. Recall the same selection and position, open Wookie and use Load cue to review it. Changing that position clears the fields and disarms the previous cue. Recall never arms or emits. Rig geometry and containment must be checked independently. The head angles are not projector coordinates. The existing interlock, local verification and two-second hold requirement remain in force.

**Load default** recalls a reusable cue independently of the selected heads. On first use the built-in starter leaves X and Y blank so it cannot be armed. The starter is an editing template. A qualified operator must verify the physical 9-channel mode at d301, all seven fields and the beam containment for this setup. Use **Save default** to store the complete cue on this PC, or **Replace default** to update it. Recheck after any rig change. The file Live/wookie-default.json stays local and contains no arm or emission state.
