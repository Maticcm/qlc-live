# X-Touch · Live lighting map

[AutoLoops, BPM holds and live Strobe](AutoLoops.md)

**GROUP** taps or holds strobe. **SAVE** and **CANCEL** always stop it. The printed **DROP** button resets beat timing. **TOUCH** triggers the lighting drop. **CYCLE** toggles Blackout.

[Launch the console](Start%20Live.cmd) · [Operator guide](Operator%20guide.md) · [Mapping source](surface.py)





Use the full-size nine-fader X-Touch in MC mode over USB. Use the XL for creative choices and the X-Touch for continuous changes. The desk owns all values. A bank change only changes what the strips address. Release all faders before switching banks.

## Quick start

1. Set MAIN low and press TRACK for Fixtures. Press encoder 2 to select the four spots.
2. Select F3 for blue with A active. Press strip 5 MUTE for Wave. Tap CLICK with the track. Press PLAY and raise MAIN.
3. Press PAN/SURROUND. Use faders 1–3 to tune size, speed and phase. Press MUTE 5 to mirror the wave.
4. Push encoder 3 for PARs. Press INST and then SOLO 3 for a chase. Raise Rhythm fader 1 for a deeper chase. The spots keep moving.

## Right panel





### Strobe and jog wheel

Select the fixtures first. Hold **SCRUB** and turn the wheel to preset Hz without starting strobe or changing BPM. Release SCRUB to return to the tempo display. A SCRUB tap still toggles fine adjustment. On **SEND**, fader 6 controls strobe depth and fader 5 controls pulse depth.

| Printed key | MIDI note | Action |
|---|---:|---|
| GROUP | 79 | Tap to latch, tap again to stop. Hold at least 350 ms for momentary strobe and release to end. |
| SAVE | 80 | End strobe |
| CANCEL | 82 | Stop strobe. Other layers keep running. |
| Jog wheel | CC 60 | During strobe or while SCRUB is held, adjust by 0.1 Hz per step from 1 to 20 Hz. Otherwise adjust BPM by one per step or 0.1 in fine mode. |

GROUP lights during strobe. SAVE lights when latched. The clock digits show requested Hz while adjusting or strobing. Disconnect clears the gate and releases held accents.

### Build and drop

Tap **READ/OFF** four times with the song. Press **WRITE** to halve the gap between pulses. Press it again for a faster roll. Use **TOUCH** on the downbeat to land the drop, or **LATCH** to end the roll and return to the underlying rhythm.

| Printed key | Note | Action |
|---|---:|---|
| READ/OFF | 74 | Tap Pulse on selected fixtures. Further taps set the tempo. Hold 600 ms to follow QLC+. |
| WRITE | 75 | Halve pulse interval, up to ⅛ beat. |
| TRIM | 76 | Double pulse interval, up to four beats. |
| TOUCH | 77 | Trigger the lighting drop on the roll targets, or the current selection when idle. |
| LATCH | 78 | End Pulse Roll. |
| CLICK | 89 | Tap tempo and realign an existing roll. Hold 600 ms to follow QLC+. |
| DROP | 87 | Resync the clock. |
| CHANNEL ◀ / ▶ | 48 / 49 | Halve or double the global FX multiplier from ¼× through 8×. Pulse Roll has its own interval. |

### Performance shortcuts

| Control | Note | Action |
|---|---|---|
| NAME/VALUE | 52 | Jump to AutoLoops |
| SMPTE/BEATS | 53 | Jump to Wall in pure MC mode |
| ENTER | 83 | Stop all AutoLoops, including queued launches |
| SCRUB | 101 | Toggle fine adjustment. Jog by 0.1 BPM and turn encoders in single native units. |
| Optional user switch 1 | 102 | Toggle the classic fixed encoder row for every bank |
| Optional user switch 2 | 103 | Mute or unmute the selected fixtures |

The two optional switches require the corresponding MCU notes. Bank arrows and the on-screen bank selector also reach banks 07 and 08. During a show, STOP remains available on every bank. Wall black only affects video. CYCLE affects the rig.

### Transport

| Printed key | Note | Action |
|---|---:|---|
| UNDO | 81 | Swap the last recalled scene with the preceding mix. |
| MARKER | 84 | Start Faded with its audio. The key lights during playback. |
| NUDGE | 85 | Start WINSON – Save The World with its audio. The key lights during playback. |
| PLAY | 94 | Toggle live output. |
| STOP | 93 | Stop all and turn live output off. |
| CYCLE | 86 | Toggle blackout. Stop first if you are unsure what will come back. |
| REWIND | 91 | Reset the rig and turn output off. |
| FORWARD / REPLACE | 92 / 88 | Clear movement, rhythm and color pattern on selected fixtures. |
| RECORD | 95 | Hold an accent on the selection. |
| Transport SOLO | 90 | Single accent on the selection. |

## Channel strips and banks





### Direct bank selection

Tap a key in **ENCODER ASSIGN** for direct access. Release every fader before changing banks. The active assign key lights and the first two display digits show its bank number. The same eight banks are available in QLC+.

| Printed key | MC note | Bank | Primary controls |
|---|---:|---|---|
| TRACK | 40 | 01 Fixtures | Individual fixture levels |
| PAN/SURROUND | 42 | 05 Motion | Path, transition time, optics |
| EQ | 44 | 03 Color | RGB, group trims, layer rates |
| SEND | 41 | 02 Parameters | Selection level, group trims and effect masters |
| PLUG-IN | 43 | 04 Playback | Eight assigned playback levels |
| INST | 45 | 06 Rhythm | Chases, intensity envelopes and pulses |
| NAME/VALUE | 52 | 07 AutoLoops | Loop mix and launch timing |
| SMPTE/BEATS | 53 | 08 Wall | Visual intensity, motion and detail |



**FADER BANK ◀ / ▶** (46 / 47) steps through the eight rows. **MAIN** is always the grand master. Strips 1–4 are the heads. Strips 5–7 are PARs. Strip 8 is Superfly. PAR trim includes strip 8, while PAR selection excludes it. The three Color rates, Motion speed and Rhythm speed step from Link to ¼×, ½×, 1×, 2×, 4× and 8×. Link follows the global multiplier.

| Fader bank | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| Fixtures | F1 | P4 | P7 | F9 | 12x3 | 18x1 | PAR8 | FX5 |
| Parameters | Selection level | Spot trim | PAR trim | Hit | Pulse depth | Strobe depth | Global rate | Color fade |
| Color | Red | Green | Blue | Spot trim | PAR trim | Motion rate | Rhythm rate | Color rate |
| Playback | Slot 1 | Slot 2 | Slot 3 | Slot 4 | Slot 5 | Slot 6 | Slot 7 | Slot 8 |
| Motion | Travel | Speed | Phase | Spread | Slew | Transition | Zoom | Edge |
| Rhythm | Depth | Speed | Phase | Attack | Release | Hit | Pulse depth | Pulse rise |
| AutoLoops | Energy | Size | Phase | Rate | Quantize | Fade in | Release | Pulse depth |
| Wall | Intensity | Speed | Complexity | Scale | Rotation | Camera | Contrast | Beat sync |

Spot and PAR trims scale their entire groups regardless of selection. The two trim pairs control the same values. Motion fader 4 spans −35° to +35°. Transition spans 100–1800 ms. Pulse rise spans 0–200 ms. Motion phase and rhythm phase are independent.

### Encoder diagram

The top line temporarily names the encoder you turn. The lower line shows the current value. The ring always follows the encoder, even while the strip shows its fader. Standard turns scale with range. SCRUB gives fine control.

| Bank | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| 01 Fixtures | Level | Travel | Depth | Phase | Attack | Release | Fade | Hit |
| 02 Parameters | Level | Travel | Depth | Phase | Attack | Release | Fade | Hit |
| 03 Color | Red | Green | Blue | Spots | PARs | Motion | Rhythm | Color |
| 04 Playback | Level | Travel | Depth | Phase | Attack | Release | Fade | Hit |
| 05 Motion | Travel | Speed | Phase | Spread | Slew | Transition | Zoom | Edge |
| 06 Rhythm | Depth | Speed | Offset | Attack | Release | Hit | Pulse | Rise |
| 07 AutoLoops | Energy | Size | Phase | Rate | Quantize | Fade in | Release | Pulse |
| 08 Wall | Fade time | Transition | Tint | Direction | Beat | Bass | High | Sensitivity |

### Common strip controls

| Control | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| Classic turn | Intensity | Travel | Rhythm depth | Motion phase | Attack | Release | Color fade | Hit strength |
| Encoder push | All | Spots | PARs | Inner | Outer | Left | Right | None |
| SELECT | F1 | P4 | P7 | F9 | 12x3 | 18x1 | PAR8 | FX5 |
| REC | F1 hit | P4 hit | P7 hit | F9 hit | 12x3 hit | 18x1 hit | PAR8 hit | FX5 hit |

SELECT toggles individual fixtures. Encoder pushes replace the selection. Strip REC holds an individual accent. Accents have a four-second release safeguard independent of strobe.

### SOLO and MUTE rows by bank

Read each row left to right. The strip MUTE keys trigger these assignments. Use the **Mute** button in the Virtual Console for fixture muting.

| Bank and key | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| Fixtures SOLO | L/R | In/out | Chase | Back | Skip | Pulse | Bounce | Pairs |
| Fixtures MUTE | Sweep | Split | Orbit | Eight | Wave | Ripple | Bloom | Scissor |
| Parameters SOLO | Sweep | Split | Orbit | Eight | Wave | Ripple | Bloom | Scissor |
| Parameters MUTE | Straight | Fan | Tight | Cross | Focus | High | Left | Right |
| Color SOLO | White | Red | Blue | Cyan | Amber | Violet | Magenta | Green |
| Color MUTE | Ice | Sunset | Lagoon | Neon | Flame | Halo | UV | Jade |
| Playback SOLO | Atmosphere | Vocal | Breakdown | Build | Drop | Peak | Cinema | Techno |
| Playback MUTE | Slot 1 | Slot 2 | Slot 3 | Slot 4 | Slot 5 | Slot 6 | Slot 7 | Slot 8 |
| Motion SOLO | Sweep | Split | Orbit | Eight | Wave | Ripple | Bloom | Scissor |
| Motion MUTE | Lift | Parallel | Cascade | Ellipse | Mirror | Reverse | Freeze | Still |
| Rhythm SOLO | L/R | In/out | Chase | Back | Skip | Pulse | Bounce | Pairs |
| Rhythm MUTE | Roll | Beat off | Left first | Right first | Center out | Edges in | Link speed | End pulse |
| AutoLoops SOLO | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| AutoLoops MUTE | 9 | 10 | 11 | 12 | Bank B | Hold mode | Reverse | Release selection |
| Wall SOLO | Transit | Meridian | Echo | Prism | Portico | Facet | Tide | Silk |
| Wall MUTE | Auto | Hold | Freeze | Link loops | Follow colors | Previous | Next | Wall black |

**AutoLoops** · The second pad bank adds 12 to each pad number and follows XL bank changes. A queued pad blinks. A running pad stays lit. Tap to latch, hold for 600 ms to restore the previous layer on release, or enable Hold for momentary use. Release works across bank changes. Rate runs from ¼× to 4×. Quantization selects now, beat or bar. Fade runs from 100 to 1600 ms and release from 0 to 1600 ms. ENTER releases all groups.

**Wall** · SOLO takes a manual cue and leaves Auto. Hold or Freeze blocks takes. Restore Auto to rejoin the score and enable Link loops to rejoin loop visuals. Pending takes blink. Speed covers 0–250%, scale 25–240%, rotation ±180°, contrast 50–180% and fade time 100–8000 ms. The intensity fader respects the existing wall ceiling. MAIN remains the rig master.

Playback SOLO loads a look directly. Playback MUTE recalls the assigned slot with its playback fader. The diagram shows the current [slot assignments](playbacks.json). The **Scenes** memories on screen are separate. Color MUTE sets both A and B. Use AUX to animate them.

### Movement shortcuts

**FLIP** (50) freezes or releases motion. **GLOBAL VIEW** (51) toggles Move in Black. The arrow keys (96–99) nudge the selected spots up, down, left and right by one degree. The center key (100) zeroes spread, pan and tilt offsets.

### Function and view keys

| Palette | F1 | F2 | F3 | F4 | F5 | F6 | F7 | F8 |
|---|---|---|---|---|---|---|---|---|
| All except Color | White | Red | Blue | Cyan | Amber | Violet | Magenta | Green |
| Color bank | Coral | Apricot | Teal | Periwinkle | Indigo | Orchid | Rose | Gold |

F1–F8 send notes 54–61 and edit the active A or B color.

| Printed keys | Notes | Actions in the same order |
|---|---|---|
| MIDI TRACKS / INPUTS / AUDIO TRACKS | 62–64 | Odd / Even / Invert selection |
| AUDIO INST | 65 | Switch between editing A and B |
| AUX | 66 | Cycle A → B → Pairs → Wave → Drift |
| BUSES / OUTPUTS / USER | 67–69 | Lift movement / Roll rhythm / Offset position |
| SHIFT / OPTION / CONTROL / ALT | 70–73 | House / Festival / Minimal / Outro |

## Feedback and verification

The red display reports the bank, BPM and global multiplier. During strobe, Hz replaces BPM. Each LCD strip shows its assignment and the bank number with the current value. The suffix **m** means milliseconds and **d** means degrees. RGB values run from 0 to 255. SELECT lamps follow the selection. F1–F8 follow the active color side. Color MUTE lights when both stored colors match the pair.

| LCD | Meaning |
|---|---|
| Mix | The selection contains multiple values. The motor follows the first applicable fixture. |
| --- | No applicable fixture is selected. |
| Catch | The fader was touched while the motor was repositioning. Match the displayed console value or release the fader and let it settle. |
| Lift | The selection or color side changed while you were touching the fader. Release and touch again. |

Only touched faders can write values. Motor updates pause under your fingers. The console blocks bank changes during a touch. Encoder push lamps indicate exact groups. A blinking REC lamp indicates a muted strip. A held accent lights it steadily. A remote edit during a touch requires fresh pickup. Step controls use a small dead band to reduce chatter. Disconnecting releases controller-held accents and ends strobe. The next connection refreshes the displays, lamps, rings and faders. Unlisted controls have no assignment.

For diagnostics, REC, SOLO, MUTE, SELECT and encoder pushes occupy notes 0–7, 8–15, 16–23, 24–31 and 32–39. Encoder turns use CC 16–23. The nine faders use pitch bend on channels 1–9 with touch notes 104–112. Note numbers are decimal. Button identities were checked against the [Mackie Control protocol table](https://github.com/NicoG60/TouchMCU/blob/main/doc/mackie_control_protocol.md) and the [X-Touch integration note assignments](https://github.com/Kik07L/Behringer-X-Touch-for-ableton/blob/main/XTouch/consts.py).

### Verification

Run the Live runtime against `Live/check_live.py` for offline regression. The suite exercises eight banks, 64 strip faders, MAIN, 64 encoder assignments, both 12-pad pages, row actions, transport, optional switches, simulated disconnect and the initial feedback refresh. It also checks motor echo rejection, external takeovers, the two LCD rows, colors, rings, time display and button messages.

Physical acceptance remains open. With DMX disabled, confirm motor travel and touch release on all nine faders. Switch banks during a loop, check the eight strip colors and both LCD rows, and compare the rings and tempo digits with the desk after an XL edit. Unplug during a momentary pad and reconnect. Verify that only the momentary layer releases and the entire surface refreshes.
