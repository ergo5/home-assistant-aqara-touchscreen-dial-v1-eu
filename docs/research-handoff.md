# Aqara Touchscreen Dial V1 EU — local integration / Codex handoff

Status: research, 2026-12-12. No working custom integration or packet capture has yet been confirmed.

## Objective
Expose rotary input and buttons in Home Assistant through a fully local integration, without an additional Aqara hub, cloud dependency or firmware modifications. Reuse existing implementations wherever possible. This repository is the standalone research and development project.

## Device and environment
Previously recorded identifiers (reconfirm against device label and Aqara Home): SKU AK140EUW01, EAN 6975833357482, model lumi.switch.acn053, firmware 1.2.4_0018. Device was added to Aqara Home. Matter exposes limited functionality; rotary input was not available in HA during the user's test.
Test environment: Home Assistant OS, a Linux/OpenWrt network observation point and an optional Zigbee coordinator. Keep deployment-specific details in private notes. Do not commit credentials, tokens, pairing codes or unredacted packet captures.

## Evidence and distinctions
- [HA community thread, exact model](https://community.home-assistant.io/t/aqara-touchscreen-dial-v1/1002904/14): prior discussion reported lack of external rotary events and manufacturer reluctance to add support. Community reports are not proof that no local protocol exists. Recheck full thread and current firmware capabilities.
- [Zigbee2MQTT issue #26407](https://github.com/Koenkk/zigbee2mqtt/issues/26407): different product, Display Switch V1 EU, Zigbee model lumi.switch.aeu001. GitHub issue fetched 2026-12-12, open, 84 comments.
- [mojiro's converter comment, 2026-01-20](https://github.com/Koenkk/zigbee2mqtt/issues/26407#issuecomment-3770608200): author reports button assignment, names/icons/color, single-click, settings, weather display, attribute reporting and energy monitoring. Sensor display support missing; double-click/hold and proximity data not exposed according to author. [Converter attachment](https://github.com/user-attachments/files/24751550/aqara_display_switch_v1_eu.js). Useful reference for proprietary Aqara attributes, NOT evidence of support for acn053 or rotary input. Source code not yet reviewed.
- [Firmware archive](https://github.com/absent42/Aqara-Firmware-Archive/tree/main/Touchscreen%20Dial%20V1): previously identified as containing the target firmware; verify file, version, provenance and hash before read-only analysis. Binary contents not yet examined.
- [Aqara Device Control SDK supported devices](https://opendoc.aqara.com/en/docs/SDKDevelopment/AndroidDevelopmentGuide/Equipmentcontrol/DeviceControlSDKSupportedDeviceList.html): previous research identified target model/Starry Knob V1; verify actual supported operations, transports and authentication.
- Aqara LANLink: previously reported model entry, but rotary support and hub/cloud initialization requirements need verification against actual implementation. Do not assume direct device LAN access.
- Zigbee support on Dial V1 remains unconfirmed; do not install the aeu001 converter on the assumption of compatibility. HomeKit support also unverified.

## Work plan
1. Inspect current repository instructions and relevant existing projects; search upstream HA, Matter, zigbee-herdsman-converters and LANLink for exact model and SKU. Record revisions and primary-source links. Check current device firmware and supported modes without resetting it.
2. Establish baseline: document HA Matter endpoints/clusters, entities and diagnostics; compare rotary actions and button actions using reproducible observations. Determine whether local bindings or documented SDK interfaces expose events.
3. On the owner's authorized LAN, inspect advertised services and observe traffic during idle, clockwise/counterclockwise rotation and button presses. Prefer read-only, scoped diagnostics and capture at the appropriate AP/bridge/interface (same-LAN traffic may not cross the router). Keep captures private, redact identifiers and secrets; no credential interception or bypass. Do not alter production firewall or network settings without approval.
4. Review the external converter and firmware offline as references, respecting licenses; verify model match and investigate supported event interfaces. No flashing or device modification.
5. Decision gate: only design a transport after demonstrating reproducible local rotary events. If none are available, document limitations and alternatives (e.g. supported Matter functions or a separate rotary controller).
6. If feasible, implement a minimal HA custom integration with config flow, local transport, reconnect handling, event entities and tests. Validate clockwise/counterclockwise input, buttons, latency, duplicate suppression, reconnection and operation without internet. Avoid claiming support before hardware validation.

## Acceptance criteria
- Reproducible rotary events in HA, in both directions, plus available button events.
- Runtime works on local network without Aqara hub or internet; distinguish any initial setup requirements explicitly.
- No firmware changes, secrets in git, or disruption to existing production services.
- Document install/uninstall, troubleshooting, supported firmware and known limitations.

## Codex entry point
Start from this document and inspect repo instructions. First produce an evidence table and a read-only diagnostic plan; update this document with findings and test results. Do not treat hypotheses as verified facts. No hardware/network tests have been executed in this handoff. Keep research here and defer implementation until feasibility is established.
