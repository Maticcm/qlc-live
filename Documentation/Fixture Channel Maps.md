# Channel maps

Offsets start at 1. Unlisted channels stay zero. Static colors use nearest normalized RGB. Wheel positions on the outer pair were sampled on camera. Avoid copying values between the two layouts.

| Fixture | Active slots | Kept at zero |
|---|---|---|
| #1 | Pan 1, tilt 3, color 5, gobo 6, master 8 | 2, 4, 7, 9–12 |
| #9 | Pan 1, tilt 2, color 3, gobo 4, master 6 | 5, 7–12 |
| #2 | Master 1, RGBW 2–5 | 6–8 |
| #3 | Master 1, RGB 2–4 | 5–7 |
| #8 | RGBW 1–4, master 5 | 6 |
| #4 and #7 | Pan/tilt 1–2, fine 3–4, color 6, gobo 7, master 8, manual shutter 9 | 5, 10–11 |
| #5 | Master 1, color 2, indexing/rotation 4, white bank 5 | 3 |
| #6 | Separate supervised cue only | 301–309 in all ordinary frames |

For the outer wheels use white 0, red 16, blue 32, green 48, purple 64. PicoSpot white, red, orange, yellow, green, blue, cyan and purple use 5, 16, 27, 38, 49, 60, 71 and 82. PicoSpot shutter 0 is open. At full manual depth the native writer sets the master to zero and channel 9 to 10 during each dark interval. It reopens the shutter on each bright edge. The inner pair leads by one DMX frame for periods of eight frames or longer. Partial depths use the master and may be smoothed by the fixture. Gobo 1 sends 16 on both outer wheels. Other outer selections default to open. PicoSpot selections 1–5 send 16, 32, 48, 64 and 80. Pattern identification requires observation of the projection. RGBW splits the common RGB component into white. The Superfly uses static color centers 13, 28, 43, 58, 73, 88 and 118. Index 64 is stationary. The operator confirmed movement at 140, now the default. Rotation 200 remains unverified. No independent direction control is documented in the installed QXF.

## References

[Fractal 12×3](https://fractallights.com/en/par-led-12x3w/), [12×3 manual](https://www.mediaexpert.pl/lp%2Cinstrukcje-obslugi/fractal-lights/party-swiatlo/party-light-fractal-lights-par-led-12x3w), [Fractal 18×1](https://fractallights.com/en/par-led-18-x-1w-2/), [PicoSpot manual pp. 49–52](https://images.thomann.de/pics/atg/atgdata/document/manual/424284_c_424284_en_online.pdf), [Eurolite manual](https://www.steinigke.de/download/42110192-Anleitung-126227-2.000-eurolite-led-party-spot-de_en.pdf), [Wookie manual pp. 3 and 25](https://www.cameolight.com/en/downloads/file/id/2051002632). The [manufacturer DMX chart](https://portal.adamhall.com/api/v1/customer-dlc/article/download/d6775fba-a4c9-4534-8900-8a5f5602989d) identifies slot 145 as the white bank. The Micro writer uses 9 for off and 189 for on. Those values are inside the documented 0–9 and 180–255 bands. Camera tests on this fixture found that switching between 0 and 180 or 255 could miss pulses. The live base frame holds 9 when a conventional master is lit. All-dark frames return to zero. The active value is applied only to the outgoing frame and leads by one writer tick for cycles of eight or more frames. No internal program is started. The [60 W catalog page](https://fractallights.com/pl/l1910069-mini-led-gobo-spot-60w/) lists different modes. Its channel counts were not imposed on these heads.

## Wookie operator check

The Cameo manual on pages 19 and 25 identifies d301 as nine-channel mode. A301 would be three-channel. Only use the d301 setting. The isolated local panel is available through Laser FX with Micro streaming. It accepts a pattern number, size, X/Y/Z roll and X/Y position. The on-site qualified operator must supply values verified against the actual beam stop. There is no DMX brightness control on this model. The rig master limit does not attenuate laser power.

The operator must maintain physical emergency shutdown and keep people out of the scan zone. Verify the interlock, mounting, settings and beam termination before any cue. No audience scanning. Arm expires after ten seconds. Press and hold for a single supervised check, maximum two seconds. Release to disarm. The writer requires updates within 180 ms and never stores emission in the cached universe. A failed cable or frozen controller can leave a fixture holding its last frame. Use the independent hardware interlock immediately on any fault.

Channel 1 selects manual DMX, 2 unused, 3 pattern, 4 size, 5–7 rolls, 8–9 position. The test panel limits pattern numbers to 1–13 so the pattern byte stays within the 3-channel off range if the mode was inadvertently changed. Auto, sound, looped motion and direct Capture values are excluded. Physical laser operation remains unverified.
