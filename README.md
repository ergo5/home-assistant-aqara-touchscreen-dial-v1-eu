# Home Assistant Aqara Touchscreen Dial V1 EU

Research and development of a local Home Assistant integration for the wall-mounted Aqara Touchscreen Dial V1 EU (`DS-K01D`, SKU `AK140EUW01`, Aqara model `lumi.switch.acn053`).

**Status: research only. No installable integration or verified local rotary event support yet.**

## Goals
- Expose clockwise and counterclockwise rotary events and available button events in Home Assistant.
- Operate locally without an additional Aqara hub or cloud runtime dependency.
- Retain original device firmware.
- Publish reproducible findings, including negative results.

The owner's HomeKit Device page shows two switches, six button event entities, and temperature and humidity sensors. It shows no rotary entity. The open research question is whether the dial can expose rotation through another local interface. See the [transport evidence and diagnostic plan](docs/research-handoff.md).

Authorized local reconnaissance (2026-12-12) established the device's exact service surface: only TCP `22350`, `22352`, `46817` and UDP `5353` are open; there is no shell, no LANLink port (`59703` closed) and no local MQTT. The documented LANLink handshake sent to the open ports produced no answer. The existing Home Assistant session on `46817` (encrypted, 60 s poll) is the only authenticated observer; decoding it is the current blocker. Details in the [reconnaissance section](docs/research-handoff.md#local-service-reconnaissance-2026-12-12) and the [field record](research/2026-12-12-service-reconnaissance.md).

## Start here
- [Research handoff](docs/research-handoff.md)
- [Roadmap](ROADMAP.md)
- [Agent/Codex instructions](AGENTS.md)
- [Research notes](research/README.md)
- [Issue tracker](https://github.com/ergo5/home-assistant-aqara-touchscreen-dial-v1-eu/issues)

## Contributing
Reports of exact model, firmware, pairing mode, documented endpoints and reproducible local event observations are welcome. Redact network details, identifiers and secrets. Do not upload proprietary firmware or raw network captures.

An integration and HACS release will be considered only after feasibility and hardware validation. This is an independent community project, not affiliated with Aqara or Home Assistant.
