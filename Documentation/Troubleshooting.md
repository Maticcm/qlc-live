# Troubleshooting

- Micro missing. Check a single USB 15E4:005A and WinUSB code 0. Close competing senders. Use installer/MicroV2 only for the documented Code 28 condition with matching helpers. The pinned DLL predates this patch.
- Fault or unplug. Isolate the rig, stop and black out. Return to local Art-Net, reconnect and explicitly select Micro. A failed Micro writer stops instead of replaying the previous frame. Do not use the Streaming label as proof of light.
- No light. Check physical DMX mode and cabling, logical master, fixture trim and the 20/255 cap. Missing or invalid profile data can suppress output. Restart after editing physical.json.
- Strobe. The footer has rate, depth and the manual button. A short tap latches, holding then releasing ends the effect. Tap again or use blackout to stop. Keep it off during setup and school use.
- Audio idle. Check the Windows playback endpoint and Follow QLC+. Exclusive ASIO may bypass loopback. Use a monitoring feed without altering the master path.
- Screen or USB issues. Keep the physical interlock accessible. Stop output before restarting. Inspect local QLC DJ live.log and Live/wall-render.log. The show PC logged Qt TLS warnings, so avoid relying on external content.
