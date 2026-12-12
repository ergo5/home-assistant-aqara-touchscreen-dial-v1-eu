# Agent instructions

Read README.md, docs/research-handoff.md and ROADMAP.md before working. This is a research-stage Home Assistant integration; do not imply rotary support is implemented.

- Use English for project documentation, code and issues.
- Verify exact device model and firmware; distinguish Display Switch V1 from Touchscreen Dial V1.
- Prefer existing documented interfaces and local-only operation. No firmware modifications, hub requirement or cloud runtime dependency.
- Record evidence, source links, versions and reproducible observations. Clearly mark hypotheses.
- Do not commit private deployment details, secrets, pairing codes, raw captures or proprietary firmware. Use sanitized fixtures.
- Do not change production hardware/network settings or perform device tests without owner authorization. Use read-only diagnostics first.
- Do not implement speculative transports. Demonstrate local rotary events before selecting an architecture.
- Once feasible, use HA conventions, async I/O, config flow, event entities and focused tests. Proposed integration domain: aqara_touchscreen_dial.
- Update ROADMAP.md and relevant issues with findings and tests. Do not claim hardware validation without evidence.
