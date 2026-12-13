# Roadmap

## Phase 0 — Research (current)

- [x] Verify the public EU hardware identifiers and cross-check the Aqara model and EU firmware archive. [Issue #1](https://github.com/ergo5/home-assistant-aqara-touchscreen-dial-v1-eu/issues/1)
- [x] Audit the available Wi-Fi, Bluetooth, HomeKit, Matter, Zigbee, LANLink, SDK and firmware sources. [Transport evidence](docs/research-handoff.md#transport-evidence)
- [x] Draft a read-only procedure for comparing idle, clockwise, counterclockwise and button inputs. [Diagnostic plan](docs/research-handoff.md#read-only-diagnostic-plan)
- [x] Record the owner's HomeKit Device baseline and HA entity inventory. [Issue #2](https://github.com/ergo5/home-assistant-aqara-touchscreen-dial-v1-eu/issues/2)
- [x] Compare shipped LANLink rotation mappings for the Dial V1 and an Aqara knob with explicit rotation traits. [Transport evidence](docs/research-handoff.md#transport-evidence)
- [ ] Confirm the installed unit's physical SKU and full firmware build. HA shows model `XNMB11LM` and software `1.2.4`. [Issue #1](https://github.com/ergo5/home-assistant-aqara-touchscreen-dial-v1-eu/issues/1)
- [ ] Verify a direction-bearing local message from the dial outside HomeKit. The native-control trial is pending a compatible Aqara Home target. [Issue #2](https://github.com/ergo5/home-assistant-aqara-touchscreen-dial-v1-eu/issues/2)
- [x] Authorized local service reconnaissance: full TCP/UDP scan, service and protocol probes. [Reconnaissance](docs/research-handoff.md#local-service-reconnaissance-2026-12-12)
- [x] Rule out a reachable shell and the LANLink socket on the installed build. [Conclusions](docs/research-handoff.md#local-service-reconnaissance-2026-12-12)
- [ ] Identify the protocol and authorization gate of the local services, anchored in the firmware image or a decoded capture. [Sessions capture](docs/research-handoff.md#passive-capture-of-the-existing-sessions-2026-12-12)
- [x] Probe the documented LANLink handshake against the dial's open ports; rule out the stock-integration shortcut. [LANLink probe](docs/research-handoff.md#lanlink-handshake-probe-2026-12-12-continuation)
- [x] Compare the existing session on `46817` with the HomeKit IP response and polling behaviour. [HA session](docs/research-handoff.md#home-assistant-session-status)
- [x] Trace `0.24.85` and `0.29.85` in the archived `1.2.4_0018` image. The trace establishes generic accumulated-angle characteristics. Dial-specific LAN output remains unverified. [Offline trace](research/2026-12-13-firmware-lan-trace.md)

## Phase 1 — Feasibility

- [ ] Demonstrate local rotary events in both directions and button events.
- [ ] Identify supported transport and document setup requirements.
- [ ] Verify operation without internet and without an additional Aqara hub.
- [ ] Publish a decision record based on reproducible observations. Record the observed limits if no transport qualifies. [Issue #3](https://github.com/ergo5/home-assistant-aqara-touchscreen-dial-v1-eu/issues/3)

## Phase 2 — Integration

- [ ] Implement async transport, config flow, event entities and reconnect handling.
- [ ] Test event accuracy, latency, duplicate suppression and failures.
- [ ] Validate with real hardware and supported HA versions.

## Phase 3 — Distribution

- [ ] Installation and troubleshooting documentation.
- [ ] CI, tests and release workflow.
- [ ] HACS metadata and compatibility checks; release only after validation.
