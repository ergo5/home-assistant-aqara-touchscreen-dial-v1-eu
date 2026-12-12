# Home Assistant Aqara Touchscreen Dial V1 EU

Research and development of a local Home Assistant integration for Aqara Touchscreen Dial V1 EU (reported model `lumi.switch.acn053`).

**Status: research only. No installable integration or verified local rotary event support yet.**

## Goals
- Expose clockwise and counterclockwise rotary events and available button events in Home Assistant.
- Operate locally without an additional Aqara hub or cloud runtime dependency.
- Retain original device firmware.
- Publish reproducible findings, including negative results.

Matter currently provides limited functionality in the owner's test. The external Zigbee2MQTT converter for Display Switch V1 EU targets a different model and does not establish support for this device.

## Start here
- [Research handoff and source references](docs/research-handoff.md)
- [Roadmap](ROADMAP.md)
- [Agent/Codex instructions](AGENTS.md)
- [Research notes](research/README.md)
- [Issue tracker](https://github.com/ergo5/home-assistant-aqara-touchscreen-dial-v1-eu/issues)

## Contributing
Reports of exact model, firmware, pairing mode, documented endpoints and reproducible local event observations are welcome. Redact network details, identifiers and secrets. Do not upload proprietary firmware or raw network captures.

An integration and HACS release will be considered only after feasibility and hardware validation. This is an independent community project, not affiliated with Aqara or Home Assistant.
