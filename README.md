# Home Assistant Aqara Touchscreen Dial V1 EU

Research and development of a local Home Assistant integration for the wall-mounted Aqara Touchscreen Dial V1 EU (`DS-K01D`, SKU `AK140EUW01`, Aqara model `lumi.switch.acn053`).

**Status: research only. No installable integration or verified local rotary event support yet.**

## Goals
- Expose clockwise and counterclockwise rotary events and available button events in Home Assistant.
- Operate locally without an additional Aqara hub or cloud runtime dependency.
- Retain original device firmware.
- Publish reproducible findings, including negative results.

The owner's HomeKit Device page shows two switches, six button event entities, and temperature and humidity sensors. It shows no rotary entity. The open research question is whether the dial can expose rotation through another local interface. See the [transport evidence and diagnostic plan](docs/research-handoff.md).

Authorized local reconnaissance on 2026-12-12 found TCP `22350`, `22352`, and `46817` open. UDP `5353` was open in the tested subset. The standard LANLink port `59703` was closed, and the tested handshake got no response. The `46817` evidence is consistent with the existing HomeKit connection. Aqara's own model catalogue declares no rotation resource for `lumi.switch.acn053`, while the Smart Knob H1 declares nine, which rules out the cloud API route. Rotation literals found in the archived firmware also occur in a knob-less panel image, so they are not model evidence. The planned native-control trial is pending because the dial currently has no assigned Aqara Home target. [Reconnaissance](docs/research-handoff.md#local-service-reconnaissance-2026-12-12), [Official resource lists](research/2026-12-13-aqara-dial-resource-list.md)

A community LANLink test on the China-market dial with firmware `1.2.4_0018` saw no rotary report from the dial itself. One Aqara Zigbee bulb reported level changes attributed to the dial through an M3, including during brief internet outages. This observation covers an already-running hub session. [Community test](docs/research-handoff.md#community-lanlink-rotation-test-2026-12-13)

## Start here
- [Research handoff](docs/research-handoff.md)
- [Roadmap](ROADMAP.md)
- [Agent/Codex instructions](AGENTS.md)
- [Research notes](research/README.md)
- [Issue tracker](https://github.com/ergo5/home-assistant-aqara-touchscreen-dial-v1-eu/issues)

## Contributing
Reports of exact model, firmware, pairing mode, documented endpoints and reproducible local event observations are welcome. Redact network details, identifiers and secrets. Do not upload proprietary firmware or raw network captures.

An integration and HACS release will be considered only after feasibility and hardware validation. This is an independent community project, not affiliated with Aqara or Home Assistant.
