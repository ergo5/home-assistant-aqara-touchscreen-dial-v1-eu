# Roadmap

## Phase 0 — Research findings

- [x] Record Aqara Technical Support's answer about local clockwise/counterclockwise events for third-party controllers on stock firmware without a hub or internet at runtime. This owner-supplied answer justifies the current hold; it is not experimental proof that no transport can exist. [Decision and scope](research/2026-12-14-local-rotary-decision.md)
- [x] Trace ResourceSpace and DeviceControl matching. Run 22 synthetic cases per panel and 28 click-report cases on the Dial, stopping before recipient delivery. [Results](research/2026-12-14-resource-space.md)
- [x] Verify the public EU hardware identifiers and cross-check the Aqara model and EU firmware archive. [Issue #1](https://github.com/ergo5/home-assistant-aqara-touchscreen-dial-v1-eu/issues/1)
- [x] Audit the available Wi-Fi, Bluetooth, HomeKit, Matter, Zigbee, LANLink, SDK and firmware sources. [Transport evidence](docs/research-handoff.md#transport-evidence)
- [x] Draft a read-only procedure for comparing idle, clockwise, counterclockwise and button inputs. [Diagnostic plan](docs/research-handoff.md#read-only-diagnostic-plan)
- [x] Record the owner's HomeKit Device baseline and HA entity inventory. [Issue #2](https://github.com/ergo5/home-assistant-aqara-touchscreen-dial-v1-eu/issues/2)
- [x] Compare shipped LANLink rotation mappings for the Dial V1 and an Aqara knob with explicit rotation traits. [Transport evidence](docs/research-handoff.md#transport-evidence)
- [x] Check published integrations and workarounds for the wall-mounted Dial V1. [Ready-made solutions review](docs/research-handoff.md#ready-made-solutions-review-2026-12-13)
- [x] Record a China-region LANLink rotation test through an M3. One Aqara Zigbee bulb attributed its level changes to the dial during brief WAN outages. LANLink observed no dial-originated rotary report in that setup. [Community test](docs/research-handoff.md#community-lanlink-rotation-test-2026-12-13)
- [x] Confirm the installed unit's full firmware build. The Aqara app and a direct live HomeKit read reported `1.2.4_0018` on 2026-12-14, matching the analysed image's version string. HA's stored accessory record still held `1.2.0_0006.0021` when re-read on 2026-12-18; a fresh direct connection timed out. The physical label and SKU remain unconfirmed. [Issue #1](https://github.com/ergo5/home-assistant-aqara-touchscreen-dial-v1-eu/issues/1), [Build-view recheck](research/2026-12-18-serial-post-init-recheck.md#homekit-build-view-check)
- [x] Record authorized full TCP and sampled UDP scans and service probes. [Reconnaissance](docs/research-handoff.md#local-service-reconnaissance-2026-12-12)
- [x] Record unreachable standard shell and LANLink ports from the tested network path. [Conclusions](docs/research-handoff.md#local-service-reconnaissance-2026-12-12)
- [x] Probe the documented LANLink handshake against the dial's open ports; rule out the stock-integration shortcut. [LANLink probe](docs/research-handoff.md#lanlink-handshake-probe-2026-12-12-continuation)
- [x] Compare the existing HA session on `46817` with the HomeKit IP response and polling behaviour. [HA session](docs/research-handoff.md#home-assistant-session-status)
- [x] Inspect the verified OTA archive and locate the two rotation-related resource IDs in `ha_master`. [Offline firmware inspection](docs/research-handoff.md#offline-firmware-inspection-2026-12-13)
- [x] Trace the generic angle descriptors and the separate signed knob input inside the Dial V1 interface. [Offline trace](research/2026-12-13-firmware-lan-trace.md)
- [x] Trace the brightness and colour temperature handlers and check their arithmetic and the settings index in 2,177 synthetic cases. Physical direction and LAN delivery remain unverified. [Results](research/2026-12-13-firmware-lan-trace.md#how-the-light-screen-uses-a-turn), [Offline check](tools/README.md)
- [x] Follow target writes through `aqgui`, `sysservice` and `ha_master`. Verify the common source fields in four synthetic cases and document why a switch-icon tap matters as a control. [Command trace](research/2026-12-13-panel-command-path.md)
- [x] Trace the consumer of `20.5.85` and the conditional CoAP over UDP write. Check eight dispatch cases and six routing cases on each of the Dial V1 and S100 builds, stopping before delivery. [Target routing](research/2026-12-14-panel-target-routing.md)
- [x] Trace how the Dial reads and saves routing records. Check both archived filesystems for a default `device_control.conf`. [Panel configuration](research/2026-12-14-panel-target-routing.md#where-the-records-come-from)
- [x] Trace `add_subscribe` from the cloud configuration handler to the screen and target record. Compare configuration updates and LAN name handling in nine additional cases per build. [Configuration and LAN subscriptions](research/2026-12-14-panel-configuration.md)
- [x] Compare those IDs against an archived non-dial panel firmware; confirm they also occur in its `ha_master` and record that the known-rotary Smart Knob image is unavailable in this archive revision. [Control comparison](research/2026-12-13-firmware-control-comparison.md)
- [x] Query the Aqara Open Platform resource catalogue on the Europe server; `acn053` is not defined there. [Resource catalogue lookup](docs/research-handoff.md#aqara-open-api-resource-catalogue-2026-12-13)
- [x] Read both model definitions on the China Mainland server through the console; the dial declares no rotary resource while the Smart Knob H1 declares nine, closing the cloud route and contradicting the `0.24.85`/`0.29.85` firmware lead. [Official resource lists](research/2026-12-13-aqara-dial-resource-list.md)
- [x] Re-test the archived images against the identifier family Aqara actually uses for rotation; every literal occurs identically in a knob-less panel image, so those literals alone cannot establish rotary support. Internal signed-input and command paths remain separate evidence. [Firmware cross-check](research/2026-12-13-aqara-dial-resource-list.md#firmware-cross-check-against-the-identifier-family-2026-12-13)
- [x] Scan the full firmware image for listener ownership and run a bounded passive capture at the router; the 2026-12-13 work established neither listener ownership nor a decoded local rotary event. [Port analysis and capture](research/2026-12-13-live-capture-port-analysis.md)
- [x] Capture the property service wire format and settle its reachability. `GET`/`SET`/`DUMP` frames were taken from the real client under emulation; the service binds an abstract Unix socket plus a loopback-only announcement and randomizes `ro.sys.prop_port`, so no LAN `SET` path exists. [Protocol record](research/2026-12-14-property-service-protocol.md)
- [x] Attribute TCP `22350`/`22352` by elimination as a working conclusion, not decoded proof. Neither value nor its `htons` form occurs in any executable; the listener code with runtime ports belongs to `ha_master` (`lanstub`, `persist.app.station_port`, `persist.app.station_alive_port`) behind an ECDH handshake. [Protocol record](research/2026-12-14-property-service-protocol.md)
- [x] Enumerate the complete published HomeKit characteristic list from the pairing Home Assistant already holds. Two Aqara services are Hidden, and **no rotary characteristic exists**; the same read produced the installed build string. [Hidden services](research/2026-12-14-homekit-hidden-services.md)
- [x] Re-check the serial-console and `post_init.sh` path against `1.2.4_0018` offline. The hook exits the remaining stock startup sequence, and the vendor-generated AIOT hook is not accepted as a proven-safe Dial V1 procedure. Physical UART access and recovery remain unverified. [Boot-flow recheck](research/2026-12-18-serial-post-init-recheck.md)
- [x] Map the firmware-update control point in the hidden HomeKit services end to end on the offline image and publish it. The checksum field is the only gate: a 64-character value selects SHA-256 and 32 characters MD5, a mismatch reports vendor error `3016` and returns without touching flash, and only a match reaches `fw_manager.sh -n`, which skips the RSA signature entirely. Transport accepts plain HTTP and validates no certificate; the setter refuses a declared version that is lower, so the payload must carry `1.2.4_0018`. [Hidden services](research/2026-12-14-homekit-hidden-services.md)
- [x] Write to the control point from the existing HomeKit pairing for the first time, with a plain HTTP server in the LAN and a 1 KB random file. The flat JSON document is accepted and the transfer starts, the app's `sDev` envelope is rejected with `-70410`/`3007`, and nothing was flashed. [Hidden services](research/2026-12-14-homekit-hidden-services.md)

## Remaining research

Offline tracing can continue independently of the integration decision. A reproducible local event under the original conditions would reopen implementation. [Revisit criteria](research/2026-12-14-local-rotary-decision.md#when-to-revisit)

- [x] Repeat the live HomeKit build read when the panel is reachable through the existing pairing. Confirmed on 2026-12-25: live read returned `1.2.4_0018`, valid `lumi1.*` DID, and `status={'value': -1}`. [Dry-run execution](research/2026-12-25-dfu-dryrun-execution.md)
- [ ] With owner authorization and a compatible Aqara Home target available for testing, compare idle and rotary actions for a local message that carries direction. The owner confirmed that the dial currently has no assigned target. [Diagnostic plan](docs/research-handoff.md#read-only-diagnostic-plan), [Issue #2](https://github.com/ergo5/home-assistant-aqara-touchscreen-dial-v1-eu/issues/2)
- [ ] With an assigned lamp and authorized controller reports, compare idle, a switch-icon tap and alternating turns at mid-range brightness. Record the target resource, old and new values, source and any signed step. The [outer ID can be consumed internally](research/2026-12-14-panel-target-routing.md#what-to-measure-next).
- [x] With owner authorization, compare settings-list navigation by dial and touch on the unassigned unit. Executed on 2026-12-25: CW/CCW turns scrolled the settings list on screen, with `0` local LAN packets emitted (`22350`, `22352`, `40833` events, `5683`); only the `11121` cloud flow appeared around wake/firmware-check. [Settings-list trial](research/2026-12-25-settings-list-rotary-trial.md)
- [x] Establish a verified idle baseline alongside the next authorized turn trial. Verified on 2026-12-25 (35 s on `br-lan.99`): observed periodic `230.0.0.1:10008/udp` multicast, `40833` HomeKit polling, `11121` keepalive, DNS, mDNS, and ARP. [Idle baseline](research/2026-12-25-settings-list-rotary-trial.md)
- [ ] Observe the running dial during clockwise and counterclockwise turns from an authorized same-segment point. Confirm the station-link attribution of TCP `22350`/`22352` through runtime properties or a decoded handshake rather than repeating the settled port scan. [Diagnostic plan](docs/research-handoff.md#read-only-diagnostic-plan), [Working attribution](research/2026-12-14-property-service-protocol.md#attribution-of-tcp-22350-and-22352)
- [ ] With separate owner authorization for physical access, identify the Dial V1 UART pinout, electrical levels and recovery path using model-specific evidence. Start passively; do not use the generic generated hook or copy the S1E procedure. [Hardware gates](research/2026-12-18-serial-post-init-recheck.md#decision-and-hardware-gates)
- [x] The owner reported on 2026-12-18 that the panel had already been rebooted after the aborted DFU attempt. This records the owner-supplied event, not proof that the busy state cleared. [Hidden services](research/2026-12-14-homekit-hidden-services.md)
- [x] With the already granted one-time authorization, repeat the wrong-checksum dry run once with notifications subscribed and a timestamped server log. Executed on 2026-12-25: `ev=1` confirmed and URL write returned `{}`, followed by a ~44 s HAP disconnect/recovery gap, `0` HTTP GETs, `0` status events, and `status={'value': -1}` on subsequent polls. Cause of the missing HTTP fetch remains unverified. [Dry-run execution](research/2026-12-25-dfu-dryrun-execution.md)
- [ ] Only after an explicit acceptance of the erase/write risk, reflash the identical `1.2.4_0018` image through the control point to prove the path, including the A/B writes, MG24 reflash over `ttyS1` and reboot. Recovery stays the second slot, the old `bootcmd` fallback and the Aqara app. [Hidden services](research/2026-12-14-homekit-hidden-services.md)

## Phase 1 — Feasibility

- [ ] Demonstrate local rotary events in both directions and button events.
- [ ] Identify supported transport and document setup requirements.
- [ ] Verify operation without internet and without an additional Aqara hub.
- [ ] Publish a feasibility decision based on reproducible observations, distinct from the current support-answer hold. Record the observed limits if no transport qualifies. [Issue #3](https://github.com/ergo5/home-assistant-aqara-touchscreen-dial-v1-eu/issues/3)

## Phase 2 — Integration

- [ ] Implement async transport, config flow, event entities and reconnect handling.
- [ ] Test event accuracy, latency, duplicate suppression and failures.
- [ ] Validate with real hardware and supported HA versions.

## Phase 3 — Distribution

- [ ] Installation and troubleshooting documentation.
- [ ] CI, tests and release workflow.
- [ ] HACS metadata and compatibility checks; release only after validation.
