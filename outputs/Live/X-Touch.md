# X-Touch · Live lighting map

[AutoLoops, BPM holds and live Strobe](AutoLoops.md)

**GROUP** holds strobe. **SAVE** toggles strobe lock. **CANCEL** ends either one. **CYCLE** blacks out the rig. The printed **DROP** button resets beat timing. Use **TOUCH** for the lighting drop.

[Launch the console](Start%20Live.cmd) · [Operator guide](Operator%20guide.md) · [Mapping source](surface.py)

Print the four-page photo manual · Original photo

Control surface with numbered callouts

The supplied photo shows the printed legends. Its LCD text, transport lights and fader positions are illustrative. This map is for the full-size nine-fader X-Touch in **MC mode over USB**. The lighting controller looks for X-TOUCH input and output ports. Leave the local engine running. Release the faders before switching banks.

## Quick start

1. Set MAIN low and press TRACK for Fixtures. Press encoder 2 to select the four spots.
2. Select F3 for blue with A active. Press strip 5 MUTE for Wave. Tap CLICK with the track. Press PLAY and raise MAIN.
3. Press PAN/SURROUND. Use faders 1–3 to tune size, speed and phase. Press MUTE 5 to mirror the wave.
4. Push encoder 3 for PARs. Press INST and then SOLO 3 for a chase. Raise Rhythm fader 1 for a deeper chase. The spots keep moving.

## Right panel

Annotated photograph of performance keys

![Right-side controls mapped to lighting actions. Amber highlights the strobe controls and teal marks the pulse roll controls.](Preview/X-Touch-keys.svg)

### Strobe · Capture preview only

On **Effects**, set the rate and depth first. With Live on, blackout off and lit fixtures selected, the next press takes effect directly. The selection is captured at the start of the effect.

| Printed key | MIDI note | Action |
|---|---:|---|
| GROUP | 79 | Hold for strobe. Release to stop. |
| SAVE | 80 | Lock or unlock. Press while holding GROUP to keep the effect running after release. |
| CANCEL | 82 | Stop strobe. Other layers keep running. |
| Jog wheel | CC 60 | While strobing, adjust by 0.1 Hz per step from 1 to 20 Hz. Otherwise adjust BPM by one per step. |

The GROUP and SAVE lamps indicate held and locked states. There is no timer or cooldown. **End strobe** on the console, blackout, Stop, changing looks, a lighting drop or a lost console link also end strobe. The controller disconnect handler stops it when it detects the missing port. Strobe stays off on startup. Flashing screens can trigger seizures. Keep the effect off for the school audience. See [Epilepsy Foundation guidance](https://www.epilepsy.com/what-is-epilepsy/seizure-triggers/photosensitivity).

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

Encoder and strip assignments on the hardware

Close-up of the bank selection, movement and jog controls

### Direct bank selection

Tap a key in **ENCODER ASSIGN** for direct access. Release every fader before changing banks. The active assign key lights and the first two display digits show its bank number. The same six banks are available in QLC+.

| Printed key | MC note | Bank | Primary controls |
|---|---:|---|---|
| TRACK | 40 | 01 Fixtures | Individual fixture levels |
| PAN/SURROUND | 42 | 05 Motion | Path, transition time, optics |
| EQ | 44 | 03 Color | RGB, group trims, layer rates |
| SEND | 41 | 02 Parameters | Selection level, group trims and effect masters |
| PLUG-IN | 43 | 04 Playback | Eight assigned playback levels |
| INST | 45 | 06 Rhythm | Chases, intensity envelopes and pulses |

![Six banks of eight motorized faders in physical strip order](Preview/X-Touch-banks.svg)

**FADER BANK ◀ / ▶** (46 / 47) steps through the six rows. **MAIN** is always the grand master. S01–S04 are the four spots and P01–P04 are the PARs, each ordered left to right. The three Color rates, Motion speed and Rhythm speed step from Link to ¼×, ½×, 1×, 2×, 4× and 8×. Link follows the global multiplier.

| Fader bank | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| Fixtures | S01 | S02 | S03 | S04 | P01 | P02 | P03 | P04 |
| Parameters | Selection level | Spot trim | PAR trim | Hit | Pulse depth | Strobe depth | Global rate | Color fade |
| Color | Red | Green | Blue | Spot trim | PAR trim | Motion rate | Rhythm rate | Color rate |
| Playback | Slot 1 | Slot 2 | Slot 3 | Slot 4 | Slot 5 | Slot 6 | Slot 7 | Slot 8 |
| Motion | Travel | Speed | Phase | Spread | Slew | Transition | Zoom | Edge |
| Rhythm | Depth | Speed | Phase | Attack | Release | Hit | Pulse depth | Pulse rise |

Spot and PAR trims scale their entire groups regardless of selection. The two trim pairs control the same values. Motion fader 4 spans −35° to +35°. Transition spans 100–1800 ms. Pulse rise spans 0–200 ms. Motion phase and rhythm phase are independent.

### Fixed strip controls

| Control | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| Encoder turn | Intensity | Travel | Rhythm depth | Motion phase | Attack | Release | Color fade | Hit strength |
| Encoder push | All | Spots | PARs | Inner | Outer | Left | Right | None |
| SELECT | S01 | S02 | S03 | S04 | P01 | P02 | P03 | P04 |
| REC | S01 hit | S02 hit | S03 hit | S04 hit | P01 hit | P02 hit | P03 hit | P04 hit |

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

Only touched faders can write values. Motor updates pause under your fingers. The console blocks bank changes during a touch. The eight encoder rings follow their fixed assignments on all banks. Disconnecting releases controller-held accents and ends strobe. The next connection refreshes the displays, lamps, rings and faders. Unlisted controls have no assignment.

For diagnostics, REC, SOLO, MUTE, SELECT and encoder pushes occupy notes 0–7, 8–15, 16–23, 24–31 and 32–39. Encoder turns use CC 16–23. The nine faders use pitch bend on channels 1–9 with touch notes 104–112. Note numbers are decimal. Button identities were checked against the [Mackie Control protocol table](https://github.com/NicoG60/TouchMCU/blob/main/doc/mackie_control_protocol.md) and the [X-Touch integration note assignments](https://github.com/Kik07L/Behringer-X-Touch-for-ableton/blob/main/XTouch/consts.py).

Software simulation covered all 48 bank faders and 96 SOLO/MUTE assignments, the eight encoders, display messages, pickup, strobe keys, lock transfer, blackout, transport and disconnect/reconnect. With hardware connected, check port selection, touch sensing, motor travel, LCD colors, ring direction and key legends with the grand master down before enabling output.
