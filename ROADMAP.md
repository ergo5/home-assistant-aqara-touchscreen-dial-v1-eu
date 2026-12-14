# Roadmap

## Phase 0 — Research findings

- [x] Record Aqara Technical Support's answer about local clockwise/counterclockwise events for third-party controllers on stock firmware without a hub or internet at runtime. [Decision and scope](research/2026-12-14-local-rotary-decision.md)
- [x] Trace ResourceSpace and DeviceControl matching. Run 22 synthetic cases per panel and 28 click-report cases on the Dial. [Results](research/2026-12-14-resource-space.md)

- [x] Verify the public EU hardware identifiers and cross-check the Aqara model and EU firmware archive. [Issue #1](https://github.com/ergo5/home-assistant-aqara-touchscreen-dial-v1-eu/issues/1)
- [x] Audit the available Wi-Fi, Bluetooth, HomeKit, Matter, Zigbee, LANLink, SDK and firmware sources. [Transport evidence](docs/research-handoff.md#transport-evidence)
- [x] Draft a read-only procedure for comparing idle, clockwise, counterclockwise and button inputs. [Diagnostic plan](docs/research-handoff.md#read-only-diagnostic-plan)
- [x] Record the owner's HomeKit Device baseline and HA entity inventory. [Issue #2](https://github.com/ergo5/home-assistant-aqara-touchscreen-dial-v1-eu/issues/2)
- [x] Compare shipped LANLink rotation mappings for the Dial V1 and an Aqara knob with explicit rotation traits. [Transport evidence](docs/research-handoff.md#transport-evidence)
- [x] Check published integrations and workarounds for the wall-mounted Dial V1. [Ready-made solutions review](docs/research-handoff.md#ready-made-solutions-review-2026-12-13)
- [ ] Confirm the installed unit's physical SKU and full firmware build. HA shows model `XNMB11LM` and software `1.2.4`. [Issue #1](https://github.com/ergo5/home-assistant-aqara-touchscreen-dial-v1-eu/issues/1)
- [x] Record authorized full TCP and sampled UDP scans and service probes. [Reconnaissance](docs/research-handoff.md#local-service-reconnaissance-2026-12-12)
- [x] Record unreachable standard shell and LANLink ports from the tested network path. [Conclusions](docs/research-handoff.md#local-service-reconnaissance-2026-12-12)
- [x] Probe the documented LANLink handshake against the dial's open ports; rule out the stock-integration shortcut. [LANLink probe](docs/research-handoff.md#lanlink-handshake-probe-2026-12-12-continuation)
- [x] Compare the existing HA session on `46817` with the HomeKit IP response and polling behaviour. [HA session](docs/research-handoff.md#home-assistant-session-status)
- [x] Inspect the verified OTA archive and locate the two rotation-related resource IDs in `ha_master`. [Offline firmware inspection](docs/research-handoff.md#offline-firmware-inspection-2026-12-13)
- [x] Trace the generic angle descriptors and the separate signed knob input inside the Dial V1 interface. [Offline trace](research/2026-12-13-firmware-lan-trace.md)
- [x] Trace the brightness and colour temperature handlers and check their arithmetic and the settings index in 2,177 synthetic cases. Physical direction and LAN delivery remain unverified. [Results](research/2026-12-13-firmware-lan-trace.md#how-the-light-screen-uses-a-turn), [Offline check](tools/README.md)
- [x] Follow target writes through `aqgui`, `sysservice` and `ha_master`. Verify the common source fields in four synthetic cases and document why a switch-icon tap matters as a control. [Command trace](research/2026-12-13-panel-command-path.md)
- [x] Trace the consumer of `20.5.85` and the conditional CoAP over UDP write. Check eight dispatch cases and six routing cases on each of the Dial V1 and S100 builds. [Target routing](research/2026-12-14-panel-target-routing.md)
- [x] Trace how the Dial reads and saves routing records. Check both archived filesystems for a default `device_control.conf`. [Panel configuration](research/2026-12-14-panel-target-routing.md#where-the-records-come-from)
- [x] Trace `add_subscribe` from the cloud configuration handler to the screen and target record. Compare configuration updates and LAN name handling in nine additional cases per build. [Configuration and LAN subscriptions](research/2026-12-14-panel-configuration.md)
- [x] Compare those IDs against an archived non-dial panel firmware; confirm they also occur in its `ha_master` and record that the known-rotary Smart Knob image is unavailable in this archive revision. [Control comparison](research/2026-12-13-firmware-control-comparison.md)
- [x] Query the Aqara Open Platform resource catalogue on the Europe server; `acn053` is not defined there. [Resource catalogue lookup](docs/research-handoff.md#aqara-open-platform-resource-catalogue-2026-12-13)
- [x] Read both model definitions on the China Mainland server through the console; the dial declares no rotary resource while the Smart Knob H1 declares nine, closing the cloud route and contradicting the `0.24.85`/`0.29.85` firmware lead. [Official resource lists](research/2026-12-13-aqara-dial-resource-list.md)
- [x] Re-test the archived images against the identifier family Aqara actually uses for rotation; every literal occurs identically in a knob-less panel image, showing that these literals alone cannot establish rotary support. [Firmware cross-check](research/2026-12-13-aqara-dial-resource-list.md#firmware-cross-check-against-the-identifier-family-2026-12-13)
- [x] Scan the full firmware image for listener ownership and run a bounded passive capture at the router; no owner for `22350`/`22352` or decoded local rotary event was established. [Port analysis and capture](research/2026-12-13-live-capture-port-analysis.md)

## Remaining research

Offline tracing can continue independently of the integration decision. The owner-assisted trials below address open questions about input and target feedback. A reproducible local event under the original conditions would reopen implementation. [Revisit criteria](research/2026-12-14-local-rotary-decision.md#when-to-revisit)

- [ ] With owner authorization and a compatible Aqara Home target available for testing, compare idle and rotary actions for a local message that carries direction. The owner confirmed that the dial currently has no assigned target. [Diagnostic plan](docs/research-handoff.md#read-only-diagnostic-plan), [Issue #2](https://github.com/ergo5/home-assistant-aqara-touchscreen-dial-v1-eu/issues/2)
- [ ] With an assigned lamp and authorized controller reports, compare idle, a switch-icon tap and alternating turns at mid-range brightness. Record the target resource, old and new values, source and any signed step. The [outer ID can be consumed internally](research/2026-12-14-panel-target-routing.md#what-to-measure-next).
- [ ] With owner authorization, compare settings-list navigation by dial and touch on the unassigned unit. Look for an external report that distinguishes the input and direction. [Control trial](docs/research-handoff.md#read-only-diagnostic-plan)
- [ ] Establish a verified idle baseline alongside the next authorized turn trial. The [first background control](research/2026-12-13-live-capture-port-analysis.md#background-control) was inconclusive.
- [ ] Observe the running dial during clockwise and counterclockwise turns from an authorized same-segment point, and attribute the two unexplained TCP listeners. [Diagnostic plan](docs/research-handoff.md#read-only-diagnostic-plan)

## Phase 1 — Feasibility

- [ ] Demonstrate local rotary events in both directions and button events.
- [ ] Identify supported transport and document setup requirements.
- [ ] Verify operation without internet and without an additional Aqara hub.
- [x] Record the decision to hold rotary integration development under the current requirements. [Decision and evidence](research/2026-12-14-local-rotary-decision.md). [Issue #3](https://github.com/ergo5/home-assistant-aqara-touchscreen-dial-v1-eu/issues/3)

## Phase 2 — Integration

- [ ] Implement async transport, config flow, event entities and reconnect handling.
- [ ] Test event accuracy, latency, duplicate suppression and failures.
- [ ] Validate with real hardware and supported HA versions.

## Phase 3 — Distribution

- [ ] Installation and troubleshooting documentation.
- [ ] CI, tests and release workflow.
- [ ] HACS metadata and compatibility checks; release only after validation.
