# Commissioning record

**Limited commissioning only.** The event is not signed off. A camera on the dance floor facing the bar confirmed light at the fixtures. It cannot certify beam landing points, illuminance, flicker or laser safety.

- The existing Micro V2 reported WinUSB, code 0. No driver change. Windows reported IsSigned false for the vendor device package. No signature policy changes. The pinned ZIP and pre-update DLL matched. A descriptor read found configuration 1, interface 0, bulk OUT 0x01 at 64 bytes.
- The V2 smoke check recorded 132 accepted writes in four seconds, including startup traffic, with zero failed writes. This is not a calibrated DMX refresh measurement. The writer targets 25 ms per frame. The rig stayed connected at the operator's direction. The Wookie was reported unplugged during initial checks.
- Camera checks confirmed individual PAR RGB, dedicated white on both RGBW units, Superfly red and blue, independent pan/tilt and light on both pairs, outer wheel positions and aggregate blackout. Group test showed red spots with blue PARs, an indexed red Superfly accent and then blue spots with red PARs.
- Live launched stopped under blackout and switched to Micro Streaming. The operator replugged USB with output stopped. Windows detected the interface and Live streamed again on restart. The camera showed darkness under blackout, darkness after Stop All, and the steady purple and cyan look after restarting live output. Hot recovery with Retry USB and loss during active playback remain unverified.
- At full master, the rig showed blue heads against warm PARs, red fan against blue, green cross and purple tight. PARs responded to mixed amber at 10%, 45% and 100%. Gobo commands went through the physical interface but projection detail was outside the view. Superfly showed red, green and blue at settings 64, 140 and 200. Rotation speed and direction are unmeasured.
- All 24 AutoLoops ran briefly in sequence on the physical Micro at half rate on a 100 BPM grid with one-beat quantization and a blue override. Camera frames showed changes in position and intensity. A second run showed the programmed red and blue Crossfire palette at 120 BPM. Local strobe activity interrupted further palette checks. A full pass through every phrase and beat alignment to DJ playback remain outstanding.
- The operator reported neither PicoSpot flashed during the original master-only test at 15 Hz. The camera showed the outer heads and PARs changing while the inner lenses stayed blue despite zero console meters. The updated writer uses channel 9 for the full-depth PicoSpot shutter and a common frame clock for other dimmers.
- The LED renderer launched on Intel UHD, preview 900×506 with 60 fps reported. No separate program display verified. MIDI was absent. Virtual checks are described in Controller Mappings.
- Realtek WASAPI loopback followed 120 and 140 BPM test audio, held tempo after silence and returned to 140 after a manual 127 override. DJ app tracking and ASIO remain unverified.
- Offline native translation covered 10,190 steps in both shows. All seven continuous fixture lanes participated and the two effects remained off. WAV durations were 212427 and 195140 ms. The 15 and 14 contiguous cues ended 13 and 20 ms after the respective audio, within one 40 ms sequence step. No full physical playback of both tracks.
- Software checks cover the USB protocol, manual cue expiry, gate depths and rates, all loops, stop and blackout. The operator reported emergency shutdown access. No verified physical Wookie emission, release or emergency stop. Keep it inhibited. Pending checks also include long-run stability, controller hardware, room geometry, fine motion, projection identification and final audience levels.

## Earlier strobe measurements before the white-bank timing fix

With the room reported clear, the Micro ran brief 1 Hz checks at 100% strobe depth and reduced conventional intensity. The camera faced the truss at about 30 frames/s. The first test showed the free-running PicoSpot shutters emitting brief pulses. Switching the dimmer and shutter together restored shared dark intervals. The Superfly colored beams responded on the same clock when enabled. The physical white rows lit on channel 145 and extinguished after release.

With Derby 5 off and FX5 deselected, 126 video frames showed both inner spots, both outer heads and all three PARs dropping to background three times. Their half-level transitions were within 34 ms of each other using a local blue-minus-red signal at each lens. This is a camera estimate. The white bank operated independently but one white interval lasted about 1.1 seconds despite alternating DMX values. Its timing remains unverified at higher rates. Do not rely on exact phase lock. The Wookie stayed outside all strobe commands.

The Live view was checked using an offscreen Qt render of console state. The live camera and test files stay private.

A further 137-frame check at the same requested rate with all eight lanes selected and the colored derby enabled showed two distinct white intervals and three dimmer dips on the inner heads. The white bank went dark after release. It did not consistently follow the edges of the colored lights even with timing compensation. These results led to the next timing test.

## Superfly white timing retest

The Micro drove the eight conventional fixtures at 100% strobe depth, with reduced colored levels and fixed-intensity white LEDs. The Wookie stayed inhibited. A camera sampled the lenses at approximately 30 fps. A trial switching channel 145 between 0 and 255 gave just two white pulses for four dimmer dips at a requested 1.5 Hz. Values 9 and 189 improved repeated pulses. Keeping 9 as the inactive value while the rig is lit addresses a missed first pulse. This is measured behavior on this unit, not a manufacturer timing guarantee.

| Requested Hz | Camera frames | White pulses | First white pulse | White after release |
|---|---|---|---|---|
| 1 | 139 | 3 | Seen | Off |
| 1.5 | 139 | 4 | Seen | Off |
| 2 | 141 | 6 | Seen | Off |

The 9/189 profile with one frame of lead passed these short runs. The white bank, PARs and both pairs of heads tracked repeated cycles. Lens transitions sometimes differed by one or two camera frames. The camera cannot measure photometric extinction or certify higher rates. Direct white glare obscures the colored derby while white is on. The white bank uses fixed intensity.
