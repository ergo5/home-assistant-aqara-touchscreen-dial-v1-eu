# Aqara Touchscreen Dial V1 EU research handoff

The 2026-12-12 review for [issue #1](https://github.com/ergo5/home-assistant-aqara-touchscreen-dial-v1-eu/issues/1) used public documentation, source code and firmware archive metadata. Local rotary events remain unverified. The project aims to expose clockwise, counterclockwise and available button events in Home Assistant with stock firmware, local runtime and no additional Aqara hub.

## Device identity and current baseline

| Identifier | Finding | Source |
| --- | --- | --- |
| EU hardware model and SKU | Aqara identifies the wall-mounted Touchscreen Dial V1 as `DS-K01D`, SKU `AK140EUW01`. | [Aqara EU Declaration of Conformity](https://www.aqara.com/wp-content/uploads/2025/11/Touchscreen-Dial-V1-EU-Declaration-of-Conformity.pdf) |
| EAN | Distributor listing for `AK140EUW01` gives `6975833357482`. | [Aqara Benelux listing](https://aqarabenelux.com/Aqara-Touchscreen-Dial-V1/AK140EUW01) |
| Aqara model ID | The iOS Device Control SDK lists Touchscreen Dial V1 as `lumi.switch.acn053`. The Android list calls the same ID Starry Knob V1. | [iOS device list](https://opendoc.aqara.cn/en/docs/SDKDevelopment/IOSDevelopmentGuide/Equipmentcontrol/DeviceControlSDKSupportedDeviceList.html), [Android device list](https://opendoc.aqara.com/en/docs/SDKDevelopment/AndroidDevelopmentGuide/Equipmentcontrol/DeviceControlSDKSupportedDeviceList.html) |
| HomeKit-reported model | The owner's HA device page displays `XNMB11LM`. Aqara's mainland China manual uses that identifier for the Starry Knob V1. The physical label and SKU of the observed unit remain unconfirmed. | Owner's HA device page, [Aqara mainland China manual](https://static-resource.aqara.com/temp/%E7%B9%81%E6%98%9F%E5%A6%99%E6%8E%A7%E6%97%8B%E9%92%AEV1%E8%AF%B4%E6%98%8E%E4%B9%A6_1718594255132.pdf#page=7) |
| Firmware | HA displays software `1.2.4` and hardware `1.0`. The earlier reported build `1.2.4_0018` is listed for the EU in the community archive, dated 2026-09-21. The full build on the observed unit remains unconfirmed. | Owner's HA device page, [Archived release record](https://github.com/absent42/Aqara-Firmware-Archive/blob/5b20215448a7a27270c17bd9a70cf249ebc0f172/Touchscreen%20Dial%20V1/lumi.switch.acn053/1.2.4_0018/release.json) |

On 2026-12-12 the owner confirmed HomeKit Device as the dial's sole integration in Home Assistant. The device page showed two switches, six button event entities, temperature and humidity sensors, and the Identify diagnostic control. One button displayed a recorded single press. The page showed no rotary entity. This observation covers the visible entity inventory on the existing pairing.

The Zigbee2MQTT Display Switch V1 EU issue and its converters identify `lumi.switch.aeu001`. Use `DS-K01D` and `lumi.switch.acn053` when evaluating evidence for the wall-mounted Dial V1. [Display Switch V1 EU issue](https://github.com/Koenkk/zigbee2mqtt/issues/26407), [Aqara Android model list](https://opendoc.aqara.com/en/docs/SDKDevelopment/AndroidDevelopmentGuide/Equipmentcontrol/DeviceControlSDKSupportedDeviceList.html)

## Transport evidence

| Interface | What the sources establish | What remains open for the dial |
| --- | --- | --- |
| Wi-Fi and Bluetooth | The EU manual documents 2.4/5 GHz Wi-Fi and Aqara Home's Bluetooth-assisted MagicPair onboarding. Aqara advertises standalone Wi-Fi operation. [EU manual](https://cdn.shopify.com/s/files/1/0710/9220/7830/files/V1_EN.pdf?v=1737544531), [Aqara EU store](https://eu.aqara.com/products/aqara-touchscreen-dial-v1) | A documented Bluetooth runtime event service and a direct Aqara LAN event API for this model remain unverified. |
| HomeKit over IP | Aqara's FAQ specifies two wired switches and six wireless mini switches over HomeKit for the wall version. The owner's HA page shows those controls plus temperature and humidity. [Aqara EU store FAQ](https://eu.aqara.com/products/aqara-touchscreen-dial-v1), [HA HomeKit Device](https://www.home-assistant.io/integrations/homekit_controller/) | The product sheet excludes rotation from third-party systems. The observed HA inventory agrees with that limit. [EU product sheet, footnote 3](https://manuals.plus/m/02274cf6d3c72dfc68c2dbc2a0bf1bff655e6a8d27cdb2176d8dc79aa2a38c46.pdf#page=2) |
| Matter | Aqara's EU manual mentions Matter. The CSA ledger has a same-name record for part `SK015`, VID/PID `4447/4256` (`0x115F/0x10A0`). Its version index returned HTTP 404. The `acn053` archive model record has an empty Matter PID field. [EU manual](https://cdn.shopify.com/s/files/1/0710/9220/7830/files/V1_EN.pdf?v=1737544531), [CSA model record](https://on.dcl.csa-iot.org/dcl/model/models/4447/4256), [CSA version index](https://on.dcl.csa-iot.org/dcl/model/versions/4447/4256), [Archive model record](https://github.com/absent42/Aqara-Firmware-Archive/blob/5b20215448a7a27270c17bd9a70cf249ebc0f172/Touchscreen%20Dial%20V1/lumi.switch.acn053/model.json) | A link from `SK015` to `DS-K01D` on firmware `1.2.4_0018` remains unverified. Native commissioning, bridge exposure and rotary events remain unverified for this model. |
| Zigbee | The EU manual and the store's summary specs list Zigbee/IEEE 802.15.4. The store's detailed specs list Wi-Fi and Bluetooth, and its FAQ describes a hub for configuring other Aqara Zigbee devices. The EU manual's onboarding steps cover Aqara Home over Wi-Fi. [EU manual](https://cdn.shopify.com/s/files/1/0710/9220/7830/files/V1_EN.pdf?v=1737544531), [Aqara EU store](https://eu.aqara.com/products/aqara-touchscreen-dial-v1) | A supported coordinator-joining mode and exact-model Zigbee2MQTT definition or ZHA quirk remain unverified. The Zigbee listing alone leaves the pairing mode unresolved. |
| Aqara LANLink | The community integration has an exact-model catalogue entry. Version `0.5.4` maps two on/off traits, three electrical measurements and six button-event traits. Its architecture documents cloud calls at setup, startup and tunnel reconnect. It supports hub relay for some Wi-Fi devices, and its config flow also recognizes standalone tunnel hosts. [Manifest](https://github.com/absent42/Aqara-LANLink/blob/4f972bb1899e0bf0fd351e7ab3aceea7dc66b016/custom_components/aqara_lanlink/manifest.json), [Model data](https://github.com/absent42/Aqara-LANLink/blob/4f972bb1899e0bf0fd351e7ab3aceea7dc66b016/custom_components/aqara_lanlink/device/models/switch_acn053/data.json), [Architecture](https://github.com/absent42/Aqara-LANLink/blob/4f972bb1899e0bf0fd351e7ab3aceea7dc66b016/docs/architecture.md), [Config flow](https://github.com/absent42/Aqara-LANLink/blob/4f972bb1899e0bf0fd351e7ab3aceea7dc66b016/custom_components/aqara_lanlink/config_flow.py) | Direct tunnel hosting by the Dial V1 EU is unverified. The cloud calls leave the project's offline startup and recovery criteria unmet for the documented integration. |
| Official Aqara SDK and data model | The mobile SDKs list `acn053`. Android control usage documents device pages with cloud-provided identifiers and UI callbacks. iOS initialization uses Aqara developer credentials, regional servers and a user access token. The generic Aqara Spec defines `RotationAngle`, `RotationDirection` and `RotationEvent` traits. [Android SDK usage](https://opendoc.aqara.com/en/docs/SDKDevelopment/AndroidDevelopmentGuide/Equipmentcontrol/DeviceControlSDKUsage.html), [iOS SDK initialization](https://opendoc.aqara.com/en/docs/SDKDevelopment/IOSDevelopmentGuide/Equipmentcontrol/DeviceControlSDKIntegration.html), [Aqara Spec trait definitions](https://docs.aqara.com/docs/aqara-developer/aqara-data-model-specification/aqara-data-model-tags/) | A device-specific mapping to those rotation traits and a supported, hub-free local event subscription remain unverified. |

### Source checks

- **Home Assistant and Matter.** HA Core's Generic Switch mapping handles latch and press/release events, including long and multiple presses. Directional input would need observable device reports or commands with direction semantics. Aqara's FAQ question about linking to Matter accessories concerns what the dial can control. A future Matter test would need HA node diagnostics with root product and software identifiers, the Descriptor endpoint list, server and client clusters, and any Bridged Device Basic Information. The ledger lookup used the documented model and version endpoints. The same version lookup for Aqara VID/PID `4447/4105` returned versions, providing a control for the `4447/4256` result. [HA Matter event mapping](https://github.com/home-assistant/core/blob/d7ecc115ddf9a28e506710cf74d5a49b00eb12ef/homeassistant/components/matter/event.py), [HA Matter docs](https://www.home-assistant.io/integrations/matter/), [Aqara FAQ](https://eu.aqara.com/products/aqara-touchscreen-dial-v1), [CSA ledger API](https://github.com/zigbee-alliance/distributed-compliance-ledger/blob/master/docs/transactions.md)
- **Upstream model coverage.** GitHub default-branch code searches for `lumi.switch.acn053`, `DS-K01D`, `AK140EUW01`, `aqara.matter.4447_4256` and `XNMB11LM` returned no matches in the checked Zigbee2MQTT converter, ZHA quirk, HA Core and Matter Server repositories on 2026-12-12. The `XNMB11LM` search also returned no match in Aqara LANLink. The pinned Z2M Aqara converter registry was read directly. [Aqara converter registry](https://github.com/Koenkk/zigbee-herdsman-converters/blob/6d56fd6f951f678ea0f38616722094fa8dd9ed0b/src/devices/lumi.ts), [ZHA quirks snapshot](https://github.com/zigpy/zha-device-handlers/tree/0365b800f36201230e610abf53bb5c6340f48d26), [HA Core snapshot](https://github.com/home-assistant/core/tree/d7ecc115ddf9a28e506710cf74d5a49b00eb12ef), [Matter Server snapshot](https://github.com/matter-js/python-matter-server/tree/4c820ed12bac349dda372031e9757c67b9fd9048)
- **Display Switch converter.** Static review of the January 20 attachment found a `lumi.switch.aeu001` model match, Aqara-specific Zigbee attributes and four single-press actions. The November 14 revision 25 still targets `lumi.switch.aeu001` and adds occupancy handling, superseding the earlier proximity limitation for that converter. [January converter and notes](https://github.com/Koenkk/zigbee2mqtt/issues/26407#issuecomment-3770608200), [Revision 25 attachment and notes](https://github.com/Koenkk/zigbee2mqtt/issues/26407#issuecomment-6869567779)
- **LANLink rotation mapping.** The Dial V1 catalogue entry (`acn053`) contains the numeric `rotation_sensitivity` setting (`14.172.85`). Its shipped traits and empty override supply no direction, angle or rotation event mapping. At the same revision the Smart Knob H1 with neutral (`lumi.switch.rkna01`) declares subscribable `RotationAngle`, `RotationDirection` and `RotationEvent` traits. LANLink has a handler for those rotation events. This comparison checks the published model mappings. Direct event delivery by the Dial V1 remains unverified. [Dial V1 model data](https://github.com/absent42/Aqara-LANLink/blob/4f972bb1899e0bf0fd351e7ab3aceea7dc66b016/custom_components/aqara_lanlink/device/models/switch_acn053/data.json), [Dial V1 override](https://github.com/absent42/Aqara-LANLink/blob/4f972bb1899e0bf0fd351e7ab3aceea7dc66b016/custom_components/aqara_lanlink/device/models/switch_acn053/overrides.py), [Smart Knob H1 model data](https://github.com/absent42/Aqara-LANLink/blob/4f972bb1899e0bf0fd351e7ab3aceea7dc66b016/custom_components/aqara_lanlink/device/models/switch_rkna01/data.json), [LANLink knob handler](https://github.com/absent42/Aqara-LANLink/blob/4f972bb1899e0bf0fd351e7ab3aceea7dc66b016/custom_components/aqara_lanlink/device/device_types/knob.py)
- **LANLink button mapping.** The Dial V1 maps single, double and long presses on endpoints 4–9. An upstream tester reported those endpoints stayed silent during deliberate presses in a China-region setup. LANLink button delivery on the EU model remains unverified. [Dial V1 model data](https://github.com/absent42/Aqara-LANLink/blob/4f972bb1899e0bf0fd351e7ab3aceea7dc66b016/custom_components/aqara_lanlink/device/models/switch_acn053/data.json), [Upstream button test](https://github.com/absent42/Aqara-LANLink/issues/3#issuecomment-5371588779)
- **Aqara Home automation.** The EU product sheet limits rotation to controlling a compatible Aqara device from the dial's screen and excludes rotation as an Aqara Home automation trigger. A native control action for an already configured target is a possible source of observable traffic. Its transport and direction semantics are unverified. [EU product sheet, footnote 3](https://manuals.plus/m/02274cf6d3c72dfc68c2dbc2a0bf1bff655e6a8d27cdb2176d8dc79aa2a38c46.pdf#page=2)
- **Community reports.** The HA forum thread records unsuccessful attempts to find full dial support and relays a reply from Aqara support. It provides context for prioritizing documented interfaces. Firmware and endpoint details needed to reproduce the reports are missing. [HA community discussion](https://community.home-assistant.io/t/aqara-touchscreen-dial-v1/1002904/14)

### Ready-made solutions review (2026-12-13)

Searches for `DS-K01D`, `XNMB11LM` and `lumi.switch.acn053` covered GitHub, the default HACS catalogue, upstream Zigbee2MQTT and ZHA, and user reports. No reviewed integration demonstrated clockwise and counterclockwise events from the wall-mounted EU dial in Home Assistant under the project's local, hub-free, stock-firmware constraints. [HACS integration index](https://github.com/hacs/default/blob/master/integration), [Zigbee2MQTT device index](https://www.zigbee2mqtt.io/supported-devices/), [ZHA quirk repository](https://github.com/zigpy/zha-device-handlers)

- **AqaraGateway** groups `lumi.switch.acn053` with the wired Smart Knob H1 and maps `rotate_angle`. Its model entry uses the label `ZNXNKG35LM`. The project connects via an Aqara gateway with Telnet enabled or modified hub firmware. The shared code mapping supplies a lead. A demonstrated rotation report from `DS-K01D` was not found. [Model mapping](https://github.com/niceboygithub/AqaraGateway/blob/2b69a6239e11cfb9c085b0252e05d56f718d1b25/custom_components/aqara_gateway/core/utils.py#L995-L1015), [Rotation handler](https://github.com/niceboygithub/AqaraGateway/blob/2b69a6239e11cfb9c085b0252e05d56f718d1b25/custom_components/aqara_gateway/binary_sensor.py#L695-L702), [Gateway requirements](https://github.com/niceboygithub/AqaraGateway/blob/2b69a6239e11cfb9c085b0252e05d56f718d1b25/README.md)
- **Aqara LANLink and cloud integrations.** LANLink's latest release was `0.5.4` and its Dial V1 entry still had only a rotation sensitivity setting for the dial itself. The AqaraBridge upstream support request remains open. A fork maps `acn053` to on/off resources in a generic switch group. AqaraBridge uses Aqara's cloud API. The HACS Aqara Devices integration also uses the cloud and its supported-device list omits the dial. [LANLink release](https://github.com/absent42/Aqara-LANLink/releases/tag/v0.5.4), [LANLink model data](https://github.com/absent42/Aqara-LANLink/blob/4f972bb1899e0bf0fd351e7ab3aceea7dc66b016/custom_components/aqara_lanlink/device/models/switch_acn053/data.json), [AqaraBridge support request](https://github.com/bernard2go/AqaraBridge/issues/23), [Fork mapping](https://github.com/bezuglyy/AqaraBridge-ru/blob/ae520681d2e9921edf8eedd996611d9a54575315/custom_components/aqara_bridge/core/aiot_mapping.py), [AqaraBridge README](https://github.com/bernard2go/AqaraBridge), [Aqara Devices supported models](https://github.com/Darkdragon14/ha-aqara-devices)
- **Matter catalogues.** The DCL model record for VID/PID `4447/4256` still displayed part `SK015` under the dial's marketing name. The corresponding certification cited by Matter Catalog, `CSA25C3BMAT48013-24`, is published by the CSA for Aqara Smart Switch variant `WS-K36E`, family SKU `AK181EUW02`, with PID `0x10A0`. This mismatch leaves Thread commissioning and rotary support unverified for `DS-K01D`. [DCL model](https://on.dcl.csa-iot.org/dcl/model/models/4447/4256), [Matter Catalog listing](https://mattercatalog.com/new/2025-10), [CSA certificate](https://csa-iot.org/csa_product/aqara-smart-switch-12/)
- **Aqara Home device groups.** An August community report describes direct dial control of a Govee lighting group and reports incomplete state feedback from grouped Matter targets. An October report says brightness and colour-temperature adjustment of grouped Matter lights had stopped working. These reports cover adjustment of a target from the dial's screen. They provide no HA rotation events or reproducible firmware-specific setup. [August group report](https://www.reddit.com/r/Aqara/comments/1v5nlsb/comment/p5ffjth/), [October regression report](https://community.ankasa.com.cn/t/topic/139629)

### Firmware reference

The community archive's `acn053` release record reports EU firmware `1.2.4_0018`, dated 2026-09-21, with release notes about switch and socket device support. At archive revision `5b20215448a7a27270c17bd9a70cf249ebc0f172`, the file is stored in Git LFS. The published LFS object was streamed to a checksum calculation. Its size, MD5 and SHA-256 matched the release metadata and pointer. The archive describes its files as Aqara OTA images. Vendor authenticity remains unverified. [Archive provenance](https://github.com/absent42/Aqara-Firmware-Archive/blob/5b20215448a7a27270c17bd9a70cf249ebc0f172/README.md), [Release record](https://github.com/absent42/Aqara-Firmware-Archive/blob/5b20215448a7a27270c17bd9a70cf249ebc0f172/Touchscreen%20Dial%20V1/lumi.switch.acn053/1.2.4_0018/release.json), [LFS artifact](https://github.com/absent42/Aqara-Firmware-Archive/blob/5b20215448a7a27270c17bd9a70cf249ebc0f172/Touchscreen%20Dial%20V1/lumi.switch.acn053/1.2.4_0018/20260916102843_lumi.switch.acn053_AIOT_V1.2.4_0018_20260909_2beb30.bin)

| Field | Verified against the archived object |
| --- | --- |
| File | `20260916102843_lumi.switch.acn053_AIOT_V1.2.4_0018_20260909_2beb30.bin` |
| Size | `23070824` bytes |
| MD5 | `d4d99709d7cb2ef7fd8fad89c52beb30` |
| SHA-256 | `9ae8a299a796651c95a77fffb9965f0f896cb9f8a46c0679bda8634d460d1c39` |

### Offline firmware inspection (2026-12-13)

1. Rechecked the size and SHA-256 above. The archive starts with `LMFW`. A standard XZ stream at byte offset `680` expanded to `5304320` bytes. The rotation and model literals checked were absent from that stream.
2. Found a valid SquashFS 4.0 superblock at byte offset `2489448` with `20046442` bytes used. Read selected files with `unsquashfs -cat` from a memory-backed file and checked their strings. In `bin/ha_master`, the null-terminated literals `0.24.85` and `0.29.85` each occurred once. These IDs match AqaraGateway's rotation angle mapping. In `bin/aqgui`, the model literal `lumi.switch.acn053` appeared alongside GUI symbols for knob input, including `__knobEventCb` and `UI_DATA_KNOB_PER_EVENT`. [AqaraGateway rotation mapping](https://github.com/niceboygithub/AqaraGateway/blob/2b69a6239e11cfb9c085b0252e05d56f718d1b25/custom_components/aqara_gateway/core/utils.py#L995-L1015)
3. Checked 110 JSON files in `etc/prop-model`, `etc/mha_master_conf` and `usr/share/aqgui/device_json`. `12_switch_2c.json` contained the model literal. `69_vrf_point_t1.json` contained a rotation-related resource literal from the search. No checked catalogue file contained both the exact model and either resource ID.

The inspection locates rotation-related resource strings and internal UI symbols in the archived build. Their use in a network report from this model, and the full build installed on the owner's unit, remain unverified.

#### Non-dial firmware control comparison (2026-12-13)

To check whether the two resource IDs are specific to the Dial V1, the verified Dial V1 image was compared with the archived Panel Switch S100 image at the same archive revision (`5b20215448a7a27270c17bd9a70cf249ebc0f172`). Both LFS objects were downloaded and checked against their `release.json` size and MD5, and against the Git LFS SHA-256 pointer.

| Image | Version / region | Size | MD5 | SHA-256 |
| --- | --- | ---: | --- | --- |
| Touchscreen Dial V1 (`lumi.switch.acn053`) | `1.2.4_0018`, EU | `23070824` | `d4d99709d7cb2ef7fd8fad89c52beb30` | `9ae8a299a796651c95a77fffb9965f0f896cb9f8a46c0679bda8634d460d1c39` |
| Panel Switch S100 (`lumi.switch.acn066`) | `1.2.0_0005`, includes EU | `26695784` | `4ddf4b1b12324ae2f8a4ded04d497a80` | `99744038c09029ea28ac37cef9cd3308512517f8e206704b0d45c83b928df1e1` |

Both images contain a SquashFS filesystem and a `bin/ha_master` binary. In each daemon, `0.24.85` and `0.29.85` occur once in the same kind of null-terminated resource/character-name table; nearby names include `char_RemoteSwitchRotateCurAnglePercent`, `char_RemoteSwitchRotateSumAnglePercent` and corresponding pressed-rotation angle names. This is positive evidence that these strings are part of code or metadata shared across Aqara panel models, rather than a Dial V1-specific implementation. The decimal port strings `22350` and `22352`, and the strings `rotate_angle`, `RotationAngle`, `RotationDirection` and `RotationEvent`, were not found in either extracted `ha_master`.

The archive revision has Smart Knob H1 (`lumi.switch.rkna01`) model and release metadata, but no firmware binary for either listed release (`0.0.0_1420` or `0.0.0_1530`). Therefore this is not the planned known-rotary-device control, and it cannot establish whether the IDs are used by that product. The shared strings also do not prove that the Dial V1 reports them: no checked per-model configuration ties either ID to `acn053`. Continue to treat dial rotation support and the unexplained listeners as unverified. Detailed commands and checksums are in the [control-comparison record](../research/2026-12-13-firmware-control-comparison.md).

### Aqara Open Platform resource catalogue (2026-12-13)

The owner registered a developer account and authorized the project against their own Aqara account for a read-only catalogue lookup on the Europe server. Requests used `query.resource.info`, signed with the documented rule; the `Keyid` must keep its console `K.` prefix, otherwise the platform returns code 106.

| Model | Europe resources |
| --- | ---: |
| `lumi.switch.n1aeu1` (Smart Wall Switch H1 EU) | 6 |
| `lumi.plug.maeu01` (Smart Plug T1 EU) | 11 |
| `lumi.switch.acn053` (Touchscreen Dial V1) | 0 |
| `lumi.switch.rkna01` (Smart Knob H1, documented rotation) | 0 |
| `lumi.gateway.acn012` (Hub M3) | 0 |

Two EU products returned resources, so the call, signature and authorization worked. The empty result for the dial therefore establishes that **the European Open Platform publishes no resource definition for `lumi.switch.acn053`**, not that the device cannot rotate: the Smart Knob H1, whose rotation is documented elsewhere, is missing from the same catalogue, as is the Hub M3. No rotation resource exists to poll or to deliver through message push, so the Aqara cloud API is not a viable route for this integration on an EU account. The China-region catalogue was not queried because project keys are region-scoped. Credentials, tokens and verification codes are excluded by design; the [full record](../research/2026-12-13-aqara-open-api-resource-catalogue.md) lists the method and limits.

## Read-only diagnostic plan

[Issue #2](https://github.com/ergo5/home-assistant-aqara-touchscreen-dial-v1-eu/issues/2) has a HomeKit entity baseline. The owner confirmed that the dial has no control target assigned in Aqara Home. The native-control trial is pending a compatible target and an authorized observation point. With the current configuration, a turn only tests behaviour in the absence of an assigned target. Device tests, configuration changes and capture on the owner's LAN require authorization.

1. **Observe a configured control safely.** Use a compatible target assigned for the trial and an authorized observation point that can see the dial's traffic, such as the AP or bridge. Observe at least 30 seconds idle, then three isolated single-detent turns in each direction and three safe button presses, spacing actions by at least three seconds. Record the target role, screen page, firmware, interface and relative timing. Same-segment traffic can bypass the router. Timing correlations from encrypted traffic remain hypotheses.
2. **Verify direction using observable messages.** Use a documented interface or an authorized controller report if one becomes available. Record the event or command type, source and fields that distinguish direction across repeated trials. If the result is negative, record the interface, observation window and coverage limits. A target's state change by itself leaves the dial's event semantics unresolved.

Record sanitized results under [research/](../research/README.md). Omit IP and MAC addresses, serial numbers, unique IDs, names of rooms or entities, account identifiers, tokens, pairing codes and raw logs or captures.

## Local service reconnaissance (2026-12-12)

The owner authorized direct network tests. Scans ran from the operator's Proxmox host on the dial's own subnet, so no address translation or Tailscale path was involved. Results:

| Item | Observation | Interpretation |
| --- | --- | --- |
| ICMP | Host answers echo requests on the LAN. | Network stack is up. |
| Full TCP scan (65,535 ports, SYN) | Exactly three open ports: `22350`, `22352`, `46817`. All other ports actively reset (`closed`, not filtered). | A minimal service set. No SSH, Telnet, HTTP on 80/443, RTSP, MQTT, or the LANLink hub port `59703`. |
| UDP scan (top 300) | Only `5353` open. `59703` and `5683` (CoAP) closed. | No CoAP and no LANLink listening socket. |
| `46817/tcp` | Plain TCP; a raw line request returns `HTTP/1.1 470 Connection Authorization Required` with no body. | A small HTTP-like service that expects an authorized session and then dumps the connection. TLS on the same port fails. |
| `22350/tcp`, `22352/tcp` | Accept, stay silent, never close on their own. TLS ClientHello on top gets no ServerHello and the socket is dropped. A bare MQTT `CONNECT` is accepted and acknowledged at TCP level but unanswered. | Binary, request-driven services. Not MQTT, not TLS. |
| `46817` fingerprint | `nmap -sV` guesses "http"; one scanner fingerprints it as an IKEA Tradfri controller `httpd`. | Consistent with a small embedded HTTP server, but not proof. |
| mDNS (`5353/udp`) | Socket is open but neither answers multicast queries on the segment nor to a unicast query. No `_services._dns-sd._udp`, `_aqara-setup._tcp` or similar advertisement was captured. | The `Aqara-Panel-AA79.local` name resolves through the local resolver, not through the device's own mDNS advertiser. |
| Port mix | Three open TCP ports above `1024`. | The port numbers leave the service protocols and installed firmware build unresolved. |

Conclusions:

- **No shell is reachable directly.** AqaraGateway's Telnet login would need port 22 and the `lumi` root shell; both are absent. A Telnet or SSH attempt on this firmware is therefore not a viable path.
- **LANLink is not a candidate on this unit as shipped.** The integration and its probe handshake (ECDH on the hub port) need port `59703`; the device does not listen on it, so the existing model mapping cannot be exercised.
- The observed behaviour on `46817` is consistent with the existing HomeKit IP connection. The protocol roles of the two silent TCP services remain open.

### LANLink handshake probe (2026-12-12, continuation)

The LANLink wire format (frame `FF FE`, type/length header, AES-128-CBC with IV = key, CRC-16 trailer) and its credential-free device-key derivation are documented in the integration source. A probe reusing those primitives sent one ECDH frame (`0x2020`) to each open port with two device-id candidates (`lumi.switch.acn053`, MAC-as-id):

| Target | Result |
| --- | --- |
| `22350`, `22352`, `46817` (TCP) | Connection accepted, payload accepted, **no reply** on any candidate. |
| `59703` (LANLink hub port, control) | Connection refused — confirms the earlier scan. |

Silence is not disproof (the real device id or key derivation may differ), but the "stock LANLink integration may just work" shortcut is gone: the port it needs does not exist on this unit, and the ports that do exist did not answer the documented handshake.

### Home Assistant session status

The HA host's socket table confirmed the long-lived session to the dial's `46817`. Apple's HomeKit IP server defines the observed `470 Connection Authorization Required` response, and `aiohomekit` polls IP accessories every minute. The response and periodicity support identifying this as the existing HomeKit session. [Apple HomeKit reference server](https://github.com/apple/HomeKitADK/blob/master/HAP/HAPIPAccessoryServer.c#L2301-L2310), [aiohomekit IP polling](https://github.com/Jc2k/aiohomekit/blob/4.0.1/aiohomekit/controller/ip/pairing.py#L139-L142)

### Passive capture of the existing sessions (2026-12-12)

A short capture on the operator's bridge recorded the sessions the host Home Assistant already holds and confirmed traffic the path routing hides from a raw scan:

| Flow | Observation | Interpretation |
| --- | --- | --- |
| Dial → Home Assistant over `46817` | Only after the session is up, every 60 s: a 116-byte client request with trailing zero bytes, and an exactly 255-byte response. No cleartext, no recognizable structure. | Long-lived polled session, consistent with the HomeKit evidence above. |
| Dial → `230.0.0.1:10008/udp` | Sent roughly every 30 s; fixed 192-byte body, only the last 16 bytes change. Large runs of identical bytes. | Periodic multicast with a small varying field. Its purpose remains unverified. |
| Local MQTT `1883` | Neither TCP nor UDP `1883` answers. | `AqaraGateway`'s bridge (it starts `mosquitto`) does not appear to be running on this firmware. |
| mDNS re-check | Non-original query variant also got no answer. | Confirms conclusion above. |

The capture established periodic traffic. Association between a native rotary action and a local message remains unverified.

## Feasibility gate

Select a transport only after observing repeatable local messages that distinguish clockwise and counterclockwise turns. Record available button events. If a candidate produces those events, verify startup and reconnect in an owner-authorized isolated setup without internet or an additional Aqara hub. Record setup prerequisites and which actions work offline. [Issue #3](https://github.com/ergo5/home-assistant-aqara-touchscreen-dial-v1-eu/issues/3)

A successful feasibility test can lead to an async Home Assistant integration under `aqara_touchscreen_dial` with config flow, event entities and reconnect handling. Hardware validation should cover direction, latency, duplicate suppression and recovery on specified HA and firmware versions. Installation, removal and troubleshooting documentation belong with any eventual release.
