# Home Assistant Aqara Touchscreen Dial V1 EU

Research and development of a local Home Assistant integration for the wall-mounted Aqara Touchscreen Dial V1 EU (`DS-K01D`, SKU `AK140EUW01`, Aqara model `lumi.switch.acn053`).

**Rotary integration on hold.** Aqara Technical Support confirmed to the project owner that a third-party controller cannot receive a local clockwise/counterclockwise event from the EU panel on stock firmware without an additional Aqara hub or internet at runtime. We will revisit the decision if Aqara adds support or a reproducible report meets these conditions. [Support reply and feasibility decision](research/2026-12-14-local-rotary-decision.md)

## Goals
- Expose clockwise and counterclockwise rotary events and available button events in Home Assistant.
- Operate locally without an additional Aqara hub or cloud runtime dependency.
- Retain original device firmware.
- Publish reproducible findings, including negative results.

The owner's HomeKit Device page shows two switches, six button event entities, and temperature and humidity sensors. It shows no rotary entity. The firmware processes turns inside the panel. Its resource tracker can forward matching device states to configured recipients. A direct rotary event for Home Assistant remains unverified. [Resource and click traces](research/2026-12-14-resource-space.md)

Authorized local reconnaissance on 2026-12-12 found TCP `22350`, `22352`, and `46817` open. UDP `5353` was open in the tested subset. The standard LANLink port `59703` was closed, and the tested handshake got no response. The `46817` evidence is consistent with the existing HomeKit connection. Aqara's own model catalogue declares no rotation resource for `lumi.switch.acn053`, while the Smart Knob H1 declares nine, which rules out the cloud API route. Rotation literals found in the archived firmware also occur in a knob-less panel image, so they are not model evidence. [Reconnaissance](docs/research-handoff.md#local-service-reconnaissance-2026-12-12), [Official resource lists](research/2026-12-13-aqara-dial-resource-list.md)

## Start here
- [Research handoff](docs/research-handoff.md)
- [Roadmap](ROADMAP.md)
- [Agent/Codex instructions](AGENTS.md)
- [Research notes](research/README.md)
- [Issue tracker](https://github.com/ergo5/home-assistant-aqara-touchscreen-dial-v1-eu/issues)

## Contributing
Reports of exact model, firmware, pairing mode, documented endpoints and reproducible local event observations are welcome. Redact network details, identifiers and secrets. Do not upload proprietary firmware or raw network captures.

An integration and HACS release will be considered only after feasibility and hardware validation. This is an independent community project, not affiliated with Aqara or Home Assistant.
