# QLC Live XL · Operator guide

[AutoLoops, BPM holds and live Strobe](../Live/AutoLoops.md)

[Start Live](../Live/Start%20Live.cmd) · [QLC+ console guide](../Live/Operator%20guide.md) · [X-Touch](../Live/X-Touch.md)

Choose **QLC Live XL** on the XL. Start Live opens QLC+ and the GPU wall. Keep the console engine running. **Open Live** on the keys means the console is offline. Wait for the BPM number before playing. Offline presses are discarded. A reconnect releases temporary XL loops and leaves latched assignments intact.

**First look** — Press Fixtures → All, then Home → Vocal. If output is stopped, press Output once. Set the grand master on the X-Touch or in QLC+. Tap BPM four times. Press Pulse on the first beat of the build, Faster at each lift and Drop on the downbeat. End Roll cancels the build.

## Linked navigation · version 1.5.2

**One press back to Live.** On Home press row 2, key 1 to open AutoLoops. On either bank the same key reads **Back Live**. This returns to the performance controls while your effects continue. The bottom **Output** key controls the lights and does not navigate.

On Home the second row starts with AutoLoops and three favorite loops. The third starts with Presets and three looks. The right half groups accents above Pulse, Slower, Faster and Drop. Tempo is on the bottom row beside Resync and Tap BPM. Presets and Tempo also have **Back Live** in row 2, key 1.

On AutoLoops the middle six columns are loop pads. The left column returns to Live or changes bank. The right column releases selected loops or stops all loops. The footer has Half, Speed, Double, Energy, Hold and Tap BPM after Stop All and Output. Use Colors on the top row.

| XL page | Older tab label | QLC+ focus |
|---|---|---|
| Home | Live | Main performance dashboard |
| Fixtures | Select | Selection, individual strips and group masters |
| Colors | Colors | Color mixer, swatches and paired colors |
| Positions | Aim | Formations, XY and optics |
| Movement | Move | Paths, travel and phase |
| Rhythm | Rhythm | Chase and pulse controls |
| Shows | Shows | Audio shows and saved scenes |
| Tempo | Live → Tempo | Timing and linked or independent subdivisions |
| Presets | Live → Presets | Twelve performance looks and scene memories |
| AutoLoops | Home → AutoLoops | A and B banks |

Master, blackout, tempo and the performance row persist. Visuals is console-only. The first XL page appearing takes priority. Page changes preserve the mixer.

## Fixed controls

The first seven keys navigate directly to pages. Older profiles share the Live tab for AutoLoops, Presets and Tempo. Check marks show shared settings. A mixed selection may have no checked preset. Dimmed controls need a selection, an active effect or a saved memory. The pictures below illustrate sample states.

| Location | Function |
|---|---|
| Top right | **Blackout** toggles darkness. Timing and show audio continue. |
| Bottom left | **Stop All** ends the show or live output. The key reads **Stopped** when idle. |
| Next to Stop All | **Output** toggles the live mix. The ten segments show the grand master in 10% bands. During playback this key shows the track name. Press **Go Live** to exit the show and return to the manual mix. |
| Bottom right pair except AutoLoops | **Resync** resets phase. **Tap BPM** measures tempo and aligns the beat. |
| Bottom center | **Half** and **Double** change speed on Home, Movement and Rhythm. The middle key resets global speed on Home and restores the global link on Movement or Rhythm. |

## 1 · Home

![Home keys](Home.png)

Live performance controls

Home row 2 key 6 is **End strobe**. It is dim while inactive. Only the console starts strobe. Drop ends a roll and recalls the accented look. Clear FX removes selected effects.

## 2 · Fixtures

![Fixtures keys](Fixtures.png)

Fixture layout

The fixture rows match X-Touch strip order. PARs excludes FX5. Mute applies to selected lanes. Use the left Unmute button in the lighting dashboard to clear all mutes.

## 3 · Colors

![Colors keys](Colors.png)

Color swatches

Press Spots → Cyan, then PARs → Amber for a two-layer look. Restore All when finished. Solid colors edit whichever side is selected in QLC+ and display that color immediately. Pairs load both colors and start the alternating blend. Blend cycles through A, B, Pairs, Wave and Drift. MIX indicates different blends.

## 4 · Positions

![Positions keys](Positions.png)

Formations and audience zones

Choose Spots first. Still removes movement for an exact position. The top diagrams show the four beams viewed from above. The next row shows the elevation viewed from the side. Formations and audience zones replace one another. Near, Mid and Far land on the virtual floor. Level, Air and High raise the aim. Dark Move hides repositioning. Freeze holds movement.

## 5 · Movement

![Movement keys](Movement.png)

Movement and size

The first twelve pads are paths. **Sweep** opens and closes symmetrically. **Parallel** sweeps the heads in the same direction. **Wave** moves vertically in sequence. **Cascade** sends a shorter crest across the row. **Ellipse** traces a broad, shallow orbit. Mirror and Reverse apply only to movement.

The **Size −** and **Size +** keys display the next available travel settings in 10% steps. For example, 50% and 70% bracket a current travel of 60%. With mixed settings the first selected spot is the reference. Press **Still** to return to the formation. Use Freeze on Positions to hold instead.

The footer adjusts movement speed. **Linked** shows the global multiplier. **Speed** shows the independent multiplier. **Mix** means different rates. Press the multiplier to relink. The engine can shorten travel or fold excessive rates to stay within its movement limits.

## 6 · Rhythm

![Rhythm keys](Rhythm.png)

Chases and pulse control

Pulse FX is a repeating rhythm. Pulse starts a separate tapped roll. Faster halves its interval up to 8× and Slower doubles it down to ¼×. End Roll leaves the underlying rhythm intact. Hit adds a brief accent. The footer sets rhythm speed independently of the roll. Press the multiplier to relink.

## 7 · Shows

![Shows keys](Shows.png)

Shows and cues

Faded and WINSON start native QLC+ shows with audio. Stop Show returns to idle. Stop then press the title again to restart. Live tempo controls do not retime the recording. Keep the Faded and Save The World folders beside Live.

Fresh installs have eight empty scene slots. Use Shows → Store look in the console before recalling a slot. Existing memories survive an update.

## 8 · Tempo

![Tempo keys](Tempo.png)

Tempo and master control

Use the six amber rates for global speed. BPM −/+ steps one beat per minute. GM −/+ moves the master in five percentage points. The pulse controls retain their independent interval.

## 9 · Presets

![Presets keys](Presets.png)

Performance looks

The complete set of twelve looks applies to the selected fixtures. The regular Drop look is separate from the footer trigger. The Drop trigger also resolves a roll. Undo swaps the preceding scene recall.

## 10 · AutoLoops

![Bank A](AutoLoops.png)

![Bank B](AutoLoops-B.png)

## Installation and verification

Version 1.5.2 packages ten pages with 70 native shortcuts and 250 dynamic keys. Use the plugin-installed **QLC Live XL** profile for two-way control. An existing seven-page installation uses three extra dynamic pages on Home, with the older top-row legends intact. Its former Atmosphere and Cinema shortcuts have moved to Presets. [Elgato restricts profile switching](https://docs.elgato.com/streamdeck/sdk/references/websocket/plugin/) to profiles distributed by the plugin. A manually imported copy may lack reverse navigation. The plugin installer includes the XL profile. The standalone profile is for recovery if the plugin is installed and the profile is missing. Importing it again may create a duplicate.

QLC+ owns audio and Art-Net output. The integrated Live engine supplies shared selection, effects and timing to QLC+, X-Touch and the deck over loopback. The plugin keeps no independent show file. Graphics use Lucide icons under the license included in the plugin.

The physical patch and the logical Art-Net patch differ. Read the commissioning checklist before using USB.
