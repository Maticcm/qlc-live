# QLC Live 1.5.2 control inventory

The desk state lives in Mixer. QLC+ owns the native show transport and patched universe. The wall mirrors resolved frames. The XL and MCU surfaces submit changes and consume snapshots. The inventory describes implemented controls. For verification scope see [Regression](Regression.md).

With Autopilot active, Faded and WINSON use 10 and 16 programmed wall cues respectively. Hold pauses cue changes, GO takes manual control and Autopilot rejoins the current phrase. See [Visuals](../outputs/Live/Visuals.md).

| Area | Controls and readback |
|---|---|
| Common | Output / Take live, BPM, tap, resync, follow, six rates, effective tempo, clear FX, stop, blackout, route, X-Touch bank, master, selection, fixture RGB and levels, mute, solo, active layers and queue |
| Performance strip | Accent level, hold, hit, manual gate, Hz and depth, pulse depth, tap pulse, slower, faster, end roll, drop |
| Live | Quick palettes, pairs, looks and loops, layer editor, bank access |
| Fixtures | Rig layout, strip select, masks, invert, clear, trim, levels, Superfly and separate laser preview |
| Colors | Side A/B, palette, user swatches, RGB, pairs, blend, rate, fade, loop color ownership |
| Positions | Formations, six vertical zones, XY, spread, center, dark move, six position memories |
| Movement | Path, travel, speed, phase, order, mirror, reverse, easing, transition, freeze, slew, gobo, edge and zoom |
| Rhythm | Pattern, phase, depth, order, speed, pulse rise, Superfly |
| Shows | Faded 61, Save The World 161, stop, return live, progress, eight scene slots, store, undo, previous mix |
| Tempo | Manual and detected BPM, tap, link, phase, global and layer rates, pulse subdivisions |
| Presets | Twelve looks, eight playback slots, recall and blend |
| AutoLoops | Two banks, Now/Beat/Bar, hold, direction, energy, size, speed, local paint, per-group release and stop |
| Visuals | Mix, Sync, Audio, Auto and Output. See settings below and [wall guide](../outputs/Live/Visuals.md). |
| Output | Local Art-Net 0, school Micro, device status, retry and route guards |
| Laser | Preview graphics only. Physical channel block excluded from preview translation. |

## Fixed choices

- **forms** · Straight, Fan, Tight, Cross, Focus, High, Left, Right, Offset, Double X, Parallel
- **moves** · Still, Sweep, Split, Orbit, Eight, Wave, Ripple, Bloom, Scissor, Lift, Parallel, Cascade, Ellipse
- **beats** · Off, L / R, In / out, Chase, Back, Skip, Pulse, Bounce, Pairs, Roll
- **rates** · ¼×, ½×, 1×, 2×, 4×, 8×
- **lookNames** · Atmosphere, Vocal, Breakdown, Build, Drop, Peak, Cinema, Techno, House, Festival, Minimal, Outro
- **rigNames** · F1, PAR2, PAR3, P4, FX5, LAS6, P7, PAR8, F9
- **banks** · Fixtures, Parameters, Color, Playback, Motion, Rhythm
- **Palette** · #ffffff, #ff1733, #1556ff, #00eaff, #ff961c, #8d37ff, #ff18a9, #10ef75
- **Pairs by zero-based palette index** · [3, 2], [4, 1], [7, 3], [6, 2], [1, 4], [0, 4], [5, 6], [3, 7]

## Mixer limits

level 0–100, travel 0–100, depth 0–100, phase 0–100, attack 0–100, release 0–100, fade 0–100, slew 0–100, zoom 0–100, edge 0–100, beatPhase 0–100, hit 0–100, pulseDepth 0–100, strobeDepth 0–100, spread -35–35, transition 100–1800, riseMs 0–200, mirror 0–1, reverse 0–1. Other zero-based choice maxima follow.

bank 5, beatOrder 3, order 3, motion 12, aim 10, beat 9, blend 4, mrate 6, brate 6, crate 6, gobo 5, easing 2, look 11, slot 7, pair 7, select 7, group 10, zone 5, recallScene 7, recallPos 5, storeScene 7, storePos 5, save 5

## Loop and wall cues

| Pad | Loop | Bars | Default wall scene |
|---|---|---|---|
| 1 | Crossfire | 2 | Fold |
| 2 | Ricochet | 1 | Fracture |
| 3 | Domino | 2 | Monolith |
| 4 | Tornado | 4 | Andromeda |
| 5 | Overdrive | 8 | Monolith, Monolith, Fold, Fold |
| 6 | Collision | 2 | Fracture |
| 7 | Ping Pong | 2 | Nave |
| 8 | Polyrhythm | 4 | Fold |
| 9 | Reactor | 8 | Gravity |
| 10 | Drop Attack | 4 | Gravity |
| 11 | Duality | 4 | Quicksilver |
| 12 | Final Boss | 16 | Monolith, Monolith, Fold, Fold, Gravity, Gravity, Gravity, Gravity |
| 13 | Sidechain | 1 | Horizon |
| 14 | Gallows | 2 | Monolith |
| 15 | Velvet Rope | 4 | Solstice |
| 16 | Stairwell | 2 | Nave |
| 17 | Backspin | 4 | Quicksilver |
| 18 | Heatwave | 4 | Solstice |
| 19 | Cut Glass | 1 | Fracture |
| 20 | Aftershock | 2 | Horizon |
| 21 | Slipstream | 4 | Andromeda |
| 22 | Switchback | 4 | Fold |
| 23 | Cathedral | 8 | Nave |
| 24 | Last Train | 16 | Solstice, Solstice, Andromeda, Andromeda, Horizon, Horizon, Monolith, Monolith |

**Wall library** · 0 Transit, 1 Meridian, 2 Echo, 3 Prism, 4 Portico, 5 Facet, 6 Tide, 7 Silk, 8 Kepler, 9 Warp, 10 Ignition, 11 Dunes, 12 Mercury, 13 Skein, 14 Phase, 15 Gyroid, 16 Halo, 17 Contour, 18 Trace, 19 Corona, 20 Vectors, 21 Fault, 22 Ion, 23 Monolith, 24 Gravity, 25 Quicksilver, 26 Andromeda, 27 Fracture, 28 Nave, 29 Fold, 30 Horizon, 31 Marquee, 32 Solstice

### Wall parameters

Internal settings include saved options and renderer state. Numeric ranges apply to the engine. The UI can offer a subset.

| Key | Factory value | Range or type |
|---|---|---|
| enabled | 1 | 0–1 |
| black | 0 | 0–1 |
| auto | 1 | 0–1 |
| hold | 0 | 0–1 |
| freeze | 0 | 0–1 |
| live | 25 | 0–32 |
| cue | 23 | 0–32 |
| transition | 0 | 0–9 |
| duration | 1600 | 100–8000 |
| master | 71 | 0–100 |
| ceiling | 82 | 0–87 |
| overall | 100 | 0–100 |
| speed | 100 | 0–250 |
| contrast | 100 | 50–180 |
| complexity | 63 | 0–100 |
| scale | 100 | 25–240 |
| rotation | 0 | -180–180 |
| camera | 46 | 0–100 |
| sync | 80 | 0–100 |
| follow | 1 | 0–1 |
| tint | 85 | 0–100 |
| direction | 75 | 0–100 |
| regionL | 15 | 1–255 |
| regionR | 112 | 1–255 |
| primary | 57ddff | str |
| secondary | 7961ff | str |
| sensitivity | 78 | 0–100 |
| bass | 75 | 0–100 |
| high | 52 | 0–100 |
| beat | 38 | 0–100 |
| residence | 32 | 12–240 |
| bias | 0 | -2–2 |
| style | 0 | 0–4 |
| echo | 0 | 0–1 |
| headline | DANCE | str |
| edition | 1 | 0–100 |
| delay | 0 | -120–500 |
| device | -1 | -1–65535 |
| endpoint |  | str |
| pair | 0 | 0–127 |
| gain | 0 | -30–24 |
| buffer | 2048 | 1024–8192 |
| norm | 1 | 0–1 |
| quality | 100 | 35–100 |
| display | 0 | 0–32 |
| mode | 0 | 0–2 |
| width | 1920 | 128–7680 |
| height | 1080 | 64–4320 |
| left | 0 | -20000–20000 |
| top | 0 | -15000–15000 |
| fit | 100 | 25–300 |
| cropX | 0 | 0–45 |
| cropY | 0 | 0–45 |
| flipX | 0 | 0–1 |
| flipY | 0 | 0–1 |
| turn | 0 | 0–3 |
| safe | 0 | 0–40 |
| pattern | 0 | 0–3 |
| spout | 0 | 0–1 |
| linkLoops | 1 | 0–1 |
| bindings | [-1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1, -1] | list |
| fav | [] | list |
| mapping | pulse, chase, sweep, build, drop, accent, strobe, bass, treble, colour, dimmer, laser, scatter | dict |

## X-Touch

[Button rows, transport, MCU feedback and bank behavior](../outputs/Live/X-Touch.md)

| Bank | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| Fixtures | strip | strip | strip | strip | strip | strip | strip | strip |
| Parameters | level | spots | pars | hit | pulseDepth | strobeDepth | rate | fade |
| Color | red | green | blue | spots | pars | mrate | brate | crate |
| Playback | play | play | play | play | play | play | play | play |
| Motion | travel | mrate | phase | spread | slew | transition | zoom | edge |
| Rhythm | depth | brate | beatPhase | attack | release | hit | pulseDepth | riseMs |

Encoders in order · level, travel, depth, phase, attack, release, fade, hit.

## XL physical key order

Ten pages plus bank B. The plugin overlays tempo and selection. [Guide with key images](../outputs/Stream%20Deck%20XL/Guide.md)

### Live

| 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|
| Home · nav | Fixtures · nav | Colors · nav | Positions · nav | Movement · nav | Rhythm · nav | Shows · nav | Blackout · black |
| AutoLoops · page | Crossfire · loop | Drop Attack · loop | Final Boss · loop | Hit · flash | End strobe · strobeOff | Clear FX · clear | End roll · endPulse |
| Presets · page | Vocal · look | Break · look | Build · look | Pulse · pulseTap | Slower · shorten | Faster · shorten | Drop · drop |
| Stop all · stop | Output · live | Half · step | Speed · speed | Double · step | Tempo · page | Resync · sync | Tap BPM · tap |

### Fixtures

| 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|
| Home · nav | Fixtures · nav | Colors · nav | Positions · nav | Movement · nav | Rhythm · nav | Shows · nav | Blackout · black |
| Gobo L · select | Pico L · select | Pico R · select | Gobo R · select | Spots · group | Left · group | Right · group | All · group |
| 12x3 · select | 18x1 · select | PARty · select | Superfly · select | PARs · group | Inner · group | Outer · group | None · group |
| Stop all · stop | Output · live | Odd · group | Even · group | Invert · group | Mute · mute | Resync · sync | Tap BPM · tap |

### Colors

| 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|
| Home · nav | Fixtures · nav | Colors · nav | Positions · nav | Movement · nav | Rhythm · nav | Shows · nav | Blackout · black |
| White · color | Red · color | Amber · color | Green · color | Cyan · color | Blue · color | Violet · color | Pink · color |
| Ice · pair | Sunset · pair | Lagoon · pair | Neon · pair | Flame · pair | Halo · pair | UV · pair | Jade · pair |
| Stop all · stop | Output · live | Spots · group | PARs · group | All · group | Blend · cycle | Resync · sync | Tap BPM · tap |

### Positions

| 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|
| Home · nav | Fixtures · nav | Colors · nav | Positions · nav | Movement · nav | Rhythm · nav | Shows · nav | Blackout · black |
| Left · aim | Straight · aim | Right · aim | Offset · aim | Tight · aim | Fan · aim | Cross · aim | Focus · aim |
| Near · zone | Mid · zone | Far · zone | Level · zone | Air · zone | High · zone | Ceiling · aim | Freeze · freeze |
| Stop all · stop | Output · live | Spots · group | All · group | Dark move · darkMove | Still · motion | Resync · sync | Tap BPM · tap |

### Movement

| 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|
| Home · nav | Fixtures · nav | Colors · nav | Positions · nav | Movement · nav | Rhythm · nav | Shows · nav | Blackout · black |
| Sweep · motion | Split · motion | Scissor · motion | Lift · motion | Orbit · motion | Eight · motion | Wave · motion | Ripple · motion |
| Bloom · motion | Parallel · motion | Cascade · motion | Ellipse · motion | Mirror · toggle | Reverse · toggle | Size − · size | Size + · size |
| Stop all · stop | Output · live | Half · step | Speed · speed | Double · step | Still · motion | Resync · sync | Tap BPM · tap |

### Rhythm

| 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|
| Home · nav | Fixtures · nav | Colors · nav | Positions · nav | Movement · nav | Rhythm · nav | Shows · nav | Blackout · black |
| L-R · beat | In-out · beat | Chase · beat | Back · beat | Skip · beat | Bounce · beat | Pairs · beat | Roll · beat |
| Pulse FX · beat | Beat off · beat | Hit · flash | End roll · endPulse | Pulse · pulseTap | Slower · shorten | Faster · shorten | Drop · drop |
| Stop all · stop | Output · live | Half · step | Speed · speed | Double · step | Clear FX · clear | Resync · sync | Tap BPM · tap |

### Shows

| 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|
| Home · nav | Fixtures · nav | Colors · nav | Positions · nav | Movement · nav | Rhythm · nav | Shows · nav | Blackout · black |
| Faded · show | WINSON · show | Stop show · stopShow | Undo · undo | Atmos · look | Break · look | Peak · look | Outro · look |
| Cue 01 · recallScene | Cue 02 · recallScene | Cue 03 · recallScene | Cue 04 · recallScene | Cue 05 · recallScene | Cue 06 · recallScene | Cue 07 · recallScene | Cue 08 · recallScene |
| Stop all · stop | Output · live | Spots · group | PARs · group | All · group | Clear FX · clear | Resync · sync | Tap BPM · tap |

### Tempo

| 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|
| Home · nav | Fixtures · nav | Colors · nav | Positions · nav | Movement · nav | Rhythm · nav | Shows · nav | Blackout · black |
| Back Live · page | ¼× · rate | ½× · rate | 1× · rate | 2× · rate | 4× · rate | 8× · rate | Follow QLC · follow |
| BPM − · nudgeBpm | BPM + · nudgeBpm | GM − · nudgeGM | GM + · nudgeGM | Pulse · pulseTap | Slower · shorten | Faster · shorten | Drop · drop |
| Stop all · stop | Output · live | Half · step | Speed · speed | Double · step | End roll · endPulse | Resync · sync | Tap BPM · tap |

### Presets

| 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|
| Home · nav | Fixtures · nav | Colors · nav | Positions · nav | Movement · nav | Rhythm · nav | Shows · nav | Blackout · black |
| Back Live · page | Atmos · look | Vocal · look | Break · look | Build · look | Impact · look | Peak · look | Undo · undo |
| AutoLoops · page | Cinema · look | Minimal · look | House · look | Techno · look | Festival · look | Outro · look | Drop · drop |
| Stop all · stop | Output · live | Spots · group | PARs · group | All · group | Clear FX · clear | Resync · sync | Tap BPM · tap |

### AutoLoops

| 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|
| Home · nav | Fixtures · nav | Colors · nav | Positions · nav | Movement · nav | Rhythm · nav | Shows · nav | Blackout · black |
| Back Live · page | Crossfire · loop | Ricochet · loop | Domino · loop | Tornado · loop | Overdrive · loop | Collision · loop | Release · loopOff |
| Go to B · loopBank | Ping Pong · loop | Polyrhythm · loop | Reactor · loop | Drop Attack · loop | Duality · loop | Final Boss · loop | Stop loops · loopStop |
| Stop all · stop | Output · live | Half · loopStep | Speed · loopRate | Double · loopStep | Energy · energy | Hold · loopMode | Tap BPM · tap |

### AutoLoops B

| 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|
| Home · nav | Fixtures · nav | Colors · nav | Positions · nav | Movement · nav | Rhythm · nav | Shows · nav | Blackout · black |
| Back Live · page | Sidechain · loop | Gallows · loop | Velvet Rope · loop | Stairwell · loop | Backspin · loop | Heatwave · loop | Release · loopOff |
| Go to A · loopBank | Cut Glass · loop | Aftershock · loop | Slipstream · loop | Switchback · loop | Cathedral · loop | Last Train · loop | Stop loops · loopStop |
| Stop all · stop | Output · live | Half · loopStep | Speed · loopRate | Double · loopStep | Energy · energy | Hold · loopMode | Tap BPM · tap |
