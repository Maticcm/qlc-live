# Physical commissioning · QLC Live 1.5.2

**Pending on this release.** Record operator, date, build, results and exceptions. The [earlier show-PC record](Hardware%20Verification.md) applies to a previous binary. A USB status label and virtual output are insufficient for sign-off.

- [ ] Verify the actual address, mode, axis polarity, stops and output limit of every unit against [the school patch](Physical%20DMX%20Patch.md) and local calibration. Confirm fixture identities and controller channels. Keep the laser isolated. Preview graphics do not commission a laser.
- [ ] With output isolated, start stopped under blackout. Confirm local Art-Net port-address 0 and exclusive route selection. Confirm the intended single Micro device and Windows driver status on the show PC. No driver change is included.
- [ ] Under controlled conditions check steady low-level colors and intensity on individual non-laser fixtures, left/right, inners/outers and PAR masks, blackout, releasing blackout, Stop all and orderly shutdown. Check power-up and hold-last-frame behavior separately.
- [ ] Check actual motion limits, head clearance, gobo focus, wheel settling and landing points. Confirm that Superfly follows strip 8 on Go Live, respects FX OFF and goes dark on blackout or Stop. Measure optical timing with suitable instruments in controlled conditions. No audience-facing flash or laser test is part of this software handoff.
- [ ] Verify USB loss, reconnect, Retry USB, duplicate senders, Windows power management and recovery under blackout. Verify loss of control cannot leave the rig emitting unexpectedly. Keep an independent means of cutting output available.
- [ ] Check all six MCU banks with motor touch and release, labels, colors, feedback and reconnect. Verify real XL plugin version 1.5.2, page changes in both directions, long presses, cancellation, tempo, replug and session restart.
- [ ] Verify actual audio endpoint, BPM on representative music, silence and fallback. Listen through both shows, measure A/V offset at the output, check the last cues and return to Live.
- [ ] Verify wall display, refresh, geometry, brightness cap, independent blackout, preview, fullscreen, Spout receiver and reopen on the production GPU. Confirm the intended wall strobe link setting. Rehearse a full event-length run and keep a rollback kit.
- [ ] Log physical results and unresolved exceptions before authorizing event use.
