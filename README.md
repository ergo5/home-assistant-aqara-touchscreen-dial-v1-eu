# Home Assistant Aqara Touchscreen Dial V1 EU

Research and development of a local Home Assistant integration for the wall-mounted Aqara Touchscreen Dial V1 EU (`DS-K01D`, SKU `AK140EUW01`, Aqara model `lumi.switch.acn053`).

**Status: research only; rotary integration on hold. No installable integration or verified local rotary event support exists.** Aqara Technical Support told the project owner that a third-party controller cannot receive a local clockwise/counterclockwise event from the EU panel on stock firmware without an additional Aqara hub or internet at runtime. This owner-supplied answer guides the hold; implementation can reopen if Aqara documents support or a reproducible report meets these conditions. [Support reply and feasibility decision](research/2026-12-14-local-rotary-decision.md)

## Goals
- Expose clockwise and counterclockwise rotary events and available button events in Home Assistant.
- Operate locally without an additional Aqara hub or cloud runtime dependency.
- Retain original device firmware.
- Publish reproducible findings, including negative results.

The owner's HomeKit Device page shows two switches, six button event entities, and temperature and humidity sensors. It shows no rotary entity. The firmware processes turns inside the panel. Synthetic checks reach recipient-selection and send-preparation branches for matching resource updates; they do not demonstrate subscriber delivery or a direct rotary event for Home Assistant. [Resource and click traces](research/2026-12-14-resource-space.md)

Authorized local reconnaissance on 2026-12-12 found TCP `22350`, `22352`, and `46817` open. UDP `5353` was open in the tested subset. The standard LANLink port `59703` was closed, and the tested handshake got no response. The `46817` evidence is consistent with the existing HomeKit connection. Aqara's own model catalogue declares no rotation resource for `lumi.switch.acn053`, while the Smart Knob H1 declares nine, which rules out the cloud API route. Rotation literals found in the archived firmware also occur in a knob-less panel image, so they are not model evidence. [Reconnaissance](docs/research-handoff.md#local-service-reconnaissance-2026-12-12), [Official resource lists](research/2026-12-13-aqara-dial-resource-list.md)

A community LANLink test on the China-market dial with firmware `1.2.4_0018` observed no dial-originated rotary report in that setup. One Aqara Zigbee bulb reported level changes attributed to the dial through an M3, including during brief internet outages. This observation covers an already-running hub session and absolute target state, not per-detent events. [Community test](docs/research-handoff.md#community-lanlink-rotation-test-2026-12-13)

On 2026-12-14 the complete published HomeKit characteristic list was read from the pairing Home Assistant already holds. It contains two hidden Aqara services and **no rotary characteristic of any kind**, which closes HomeKit as a source of dial rotation. The Aqara app and a direct live read reported installed build `1.2.4_0018`, matching the analysed image's version string; Home Assistant's stored accessory cache still held the older value on 2026-12-18. Emulating the extracted daemons showed the property service is a local abstract-socket interface and attributed `22350`/`22352` to the `ha_master` station links behind an ECDH handshake, so no shell is reachable over the LAN on the shipped unit. A vendor firmware-update control point is reachable from the existing HomeKit pairing: URL and checksum are attacker-supplied, plain HTTP is accepted, no certificate is validated, and the burn path skips the image signature (`fw_manager.sh -n`). A JSON write started a real transfer from a LAN server, and a 1 KB file with a wrong checksum produced no flash. The unit then held a busy state. The owner later reported a reboot, but whether that cleared the busy state remains unverified until an authorized instrumented dry run. [Hidden services](research/2026-12-14-homekit-hidden-services.md), [Protocol and port verdict](research/2026-12-14-property-service-protocol.md)

A 2026-12-18 offline recheck confirmed the serial-login and `post_init.sh` mechanisms in the analysed build. It also found that the hook skips the remaining stock startup sequence and that the vendor-generated AIOT hook differs materially from the Dial V1's normal startup. Physical UART access, model-specific recovery and any safe persistent modification remain unverified and require separate owner authorization. [Boot-flow recheck](research/2026-12-18-serial-post-init-recheck.md)

## Start here
- [Research handoff](docs/research-handoff.md)
- [Roadmap](ROADMAP.md)
- [Agent/Codex instructions](AGENTS.md)
- [Research notes](research/README.md)
- [Issue tracker](https://github.com/ergo5/home-assistant-aqara-touchscreen-dial-v1-eu/issues)

## Contributing
Reports of exact model, firmware, pairing mode, documented endpoints and reproducible local event observations are welcome. Redact network details, identifiers and secrets. Do not upload proprietary firmware or raw network captures.

An integration and HACS release will be considered only after feasibility and hardware validation. This is an independent community project, not affiliated with Aqara or Home Assistant.
