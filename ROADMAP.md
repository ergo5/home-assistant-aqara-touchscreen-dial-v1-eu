# Roadmap

## Phase 0 — Research (current)

- [x] Verify the public EU hardware identifiers and cross-check the Aqara model and EU firmware archive. [Issue #1](https://github.com/ergo5/home-assistant-aqara-touchscreen-dial-v1-eu/issues/1)
- [x] Audit the available Wi-Fi, Bluetooth, HomeKit, Matter, Zigbee, LANLink, SDK and firmware sources. [Transport evidence](docs/research-handoff.md#transport-evidence)
- [x] Draft a read-only procedure for comparing idle, clockwise, counterclockwise and button inputs. [Diagnostic plan](docs/research-handoff.md#read-only-diagnostic-plan)
- [x] Record the owner's HomeKit Device baseline and HA entity inventory. [Issue #2](https://github.com/ergo5/home-assistant-aqara-touchscreen-dial-v1-eu/issues/2)
- [x] Compare shipped LANLink rotation mappings for the Dial V1 and an Aqara knob with explicit rotation traits. [Transport evidence](docs/research-handoff.md#transport-evidence)
- [x] Check published integrations and workarounds for the wall-mounted Dial V1. [Ready-made solutions review](docs/research-handoff.md#ready-made-solutions-review-2026-12-13)
- [x] Record a China-region LANLink rotation test through an M3. One Aqara Zigbee bulb attributed its level changes to the dial during brief WAN outages. LANLink observed no dial-originated rotary report in that setup. [Community test](docs/research-handoff.md#community-lanlink-rotation-test-2026-12-13)
- [x] Confirm the installed unit's full firmware build. The Aqara app reports `1.2.4_0018` (up to date, 2026-12-14), matching the analysed image. HA's cached `Software Number` still shows `1.2.0_0006.0021` and needs a HomeKit re-read to refresh. The physical label and SKU remain unconfirmed. [Issue #1](https://github.com/ergo5/home-assistant-aqara-touchscreen-dial-v1-eu/issues/1), [Hidden services](research/2026-12-14-homekit-hidden-services.md)
- [ ] With owner authorization and a compatible Aqara Home target available for testing, compare idle and rotary actions for a local message that carries direction. The owner confirmed that the dial currently has no assigned target. [Diagnostic plan](docs/research-handoff.md#read-only-diagnostic-plan), [Issue #2](https://github.com/ergo5/home-assistant-aqara-touchscreen-dial-v1-eu/issues/2)
- [x] Record authorized full TCP and sampled UDP scans and service probes. [Reconnaissance](docs/research-handoff.md#local-service-reconnaissance-2026-12-12)
- [x] Record unreachable standard shell and LANLink ports from the tested network path. [Conclusions](docs/research-handoff.md#local-service-reconnaissance-2026-12-12)
- [x] Probe the documented LANLink handshake against the dial's open ports; rule out the stock-integration shortcut. [LANLink probe](docs/research-handoff.md#lanlink-handshake-probe-2026-12-12-continuation)
- [x] Compare the existing HA session on `46817` with the HomeKit IP response and polling behaviour. [HA session](docs/research-handoff.md#home-assistant-session-status)
- [x] Inspect the verified OTA archive and locate the two rotation-related resource IDs in `ha_master`. [Offline firmware inspection](docs/research-handoff.md#offline-firmware-inspection-2026-12-13)
- [x] Compare those IDs against an archived non-dial panel firmware; confirm they also occur in its `ha_master` and record that the known-rotary Smart Knob image is unavailable in this archive revision. [Control comparison](research/2026-12-13-firmware-control-comparison.md)
- [x] Query the Aqara Open Platform resource catalogue on the Europe server; `acn053` is not defined there. [Resource catalogue lookup](docs/research-handoff.md#aqara-open-platform-resource-catalogue-2026-12-13)
- [x] Read both model definitions on the China Mainland server through the console; the dial declares no rotary resource while the Smart Knob H1 declares nine, closing the cloud route and contradicting the `0.24.85`/`0.29.85` firmware lead. [Official resource lists](research/2026-12-13-aqara-dial-resource-list.md)
- [x] Re-test the archived images against the identifier family Aqara actually uses for rotation; every literal occurs identically in a knob-less panel image, exhausting the firmware line of evidence. [Firmware cross-check](research/2026-12-13-aqara-dial-resource-list.md#firmware-cross-check-against-the-identifier-family-2026-12-13)
- [x] Scan the full firmware image for listener ownership and run a bounded passive capture at the router; no owner for `22350`/`22352` or decoded local rotary event was established. [Port analysis and capture](research/2026-12-13-live-capture-port-analysis.md)
- [x] Capture the property service wire format and settle its reachability. `GET`/`SET`/`DUMP` frames were taken from the real client under emulation; the service binds an abstract Unix socket plus a loopback-only announcement and randomizes `ro.sys.prop_port`, so no LAN `SET` path exists. [Protocol record](research/2026-12-14-property-service-protocol.md)
- [x] Attribute TCP `22350`/`22352` by elimination. Neither value nor its `htons` form occurs in any executable; the listener code with runtime ports belongs to `ha_master` (`lanstub`, `persist.app.station_port`, `persist.app.station_alive_port`) behind an ECDH handshake. [Protocol record](research/2026-12-14-property-service-protocol.md)
- [x] Enumerate the complete published HomeKit characteristic list from the pairing Home Assistant already holds. Two Aqara services are Hidden, and **no rotary characteristic exists**; the same read produced the installed build string. [Hidden services](research/2026-12-14-homekit-hidden-services.md)
- [ ] Confirm HA's HomeKit view reports `1.2.4_0018` after a re-read, then re-check the serial-console and `post_init.sh` procedure against that build before any hardware step.
- [x] Map the firmware-update control point in the hidden HomeKit services end to end on the offline image and publish it. The checksum field is the only gate: a 64-character value selects SHA-256 and 32 characters MD5, a mismatch reports vendor error `3016` and returns without touching flash, and only a match reaches `fw_manager.sh -n`, which skips the RSA signature entirely. Transport accepts plain HTTP and validates no certificate; the setter additionally refuses a declared version that is not higher, so the payload must carry `1.2.4_0018`. [Hidden services](research/2026-12-14-homekit-hidden-services.md)
- [x] Write to the control point from the existing HomeKit pairing for the first time, with a plain HTTP server in the LAN and a 1 KB random file. The flat JSON document is accepted and the transfer starts, the app's `sDev` envelope is rejected with `-70410`/`3007`, and nothing was flashed. [Hidden services](research/2026-12-14-homekit-hidden-services.md)
- [ ] Reboot the panel to clear the DFU busy state left by an aborted attempt, then repeat the wrong-checksum dry run once with notifications subscribed and a timestamped server log, and confirm the `3016` path and the `-70410` mapping. [Hidden services](research/2026-12-14-homekit-hidden-services.md)
- [ ] Reflash the identical `1.2.4_0018` image through the control point to prove the path, accepting the A/B erase-and-write, the MG24 reflash over `ttyS1` and the reboot. Recovery stays the second slot, the old `bootcmd` fallback and the Aqara app. [Hidden services](research/2026-12-14-homekit-hidden-services.md)
- [ ] Observe the running dial during clockwise and counterclockwise turns from an authorized same-segment point, and attribute the two unexplained TCP listeners. [Diagnostic plan](docs/research-handoff.md#read-only-diagnostic-plan)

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
