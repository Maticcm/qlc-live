# MCP show programming

Use Start MCP.cmd for stdio after installation. Offline tools work on workspace files. The legacy live tools target the demo server on port 18486.

| Tool | Purpose |
| --- | --- |
| `fixture_catalog` | Search installed fixture definitions and channel names |
| `workspace_inspect` | Read patch, function, widget, and MIDI IDs from a show |
| `workspace_apply` | Apply an ordered programming batch and save a new workspace |
| `live_status` | Inspect live function and widget IDs or a widget value |
| `live_control` | Operate a live button or slider and read back QLC+ state |

Set `source` to an existing QLC+ 5 workspace such as `DJ Lighting.qxw`, and `output` to a new absolute `.qxw` path. Pass an `operations` array with the actions below. Fixture addresses, universes and per-fixture channels are one-based. Function, fixture and widget IDs are the exact IDs returned by `workspace_inspect`. Authoring works while QLC+ is closed. Open the resulting workspace to play it.

| Operation | Fields and examples |
| --- | --- |
| `fixture` | `id, name, manufacturer, model, mode, universe, address`. Use the catalog for exact names. Reusing an ID repatches the same fixture mode. |
| `scene` | `id, name, values, fade_ms`. Example values `{"0":{"1":170,"2":255,"3":48,"4":6}}`. |
| `chase` | `id, name, steps`, optionally `order, direction`. Example step `{"function":400,"fade_ms":120,"hold_ms":380}`. |
| `effect` | `id, name, frames`. Each keyframe has scene-style `values` and optional millisecond fade and hold. Produces a native chaser and step scenes. |
| `motion` | `id, name, fixtures`, optionally `algorithm, width, height, pan_center, tilt_center, period_ms`. Produces a native EFX for fixtures with pan and tilt. |
| `collection` | `id, name, functions` with an array of existing function IDs. |
| `timeline` | `id, name, tracks`, optionally `bpm`. Each track has `name` and a `cues` array. Example cue `{"function":400,"start_ms":0,"duration_ms":8000}`. |
| `widget` | `id, name, kind, bounds`, optionally `parent` frame ID. A button can take `function, action`. A slider uses `channels` such as `[[0,1],[1,1]]`. |
| `midi_port` | `universe, name, line`, optionally `uid, direction, profile`. Use `Input` or `Feedback` for the direction and the actual line from QLC+. |
| `midi_mapping` | `widget, universe, qlc_channel`. Uses the QLC+ MIDI encoding. CC 12 is 12, note 60 is 188, and pitch wheel is 513. In OMNI mode add `4096 × (MIDI channel − 1)`. The dedicated MCU surface uses `controls.json`. |
| `micro_output` | `universe`, optionally `name, uid, line` from your QLC+ SoundSwitch output. Default is Micro line 0 and a 512-slot universe. Open and confirm the route in Inputs/Outputs. |

Functions can be edited with `"replace":true` when their type and ID match. Use batches to create referenced functions before their chasers or timeline cues. `live_control` uses 0–255. Send one press of 255 for toggles, use both press and release for flash, and pass the desired value for a slider.

