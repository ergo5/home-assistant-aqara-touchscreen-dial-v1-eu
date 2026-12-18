# Aqara Touchscreen Dial V1 EU research handoff

The 2026-12-12 review for [issue #1](https://github.com/ergo5/home-assistant-aqara-touchscreen-dial-v1-eu/issues/1) used public documentation, source code and firmware archive metadata. Local rotary events remain unverified. The project aims to expose clockwise, counterclockwise and available button events in Home Assistant with stock firmware, local runtime and no additional Aqara hub.

In owner-supplied correspondence, Aqara Technical Support answered "No" to whether a third-party controller can receive a local CW/CCW event on the EU model under the requested stock, hub-free and offline conditions. The answer gave no firmware build and is not experimental proof that no transport can exist, but it justifies holding rotary integration development until the revisit criteria are met. [Owner-supplied reply and decision](../research/2026-12-14-local-rotary-decision.md)

## Device identity and current baseline

| Identifier | Finding | Source |
| --- | --- | --- |
| EU hardware model and SKU | Aqara identifies the wall-mounted Touchscreen Dial V1 as `DS-K01D`, SKU `AK140EUW01`. | [Aqara EU Declaration of Conformity](https://www.aqara.com/wp-content/uploads/2025/11/Touchscreen-Dial-V1-EU-Declaration-of-Conformity.pdf) |
| EAN | Distributor listing for `AK140EUW01` gives `6975833357482`. | [Aqara Benelux listing](https://aqarabenelux.com/Aqara-Touchscreen-Dial-V1/AK140EUW01) |
| Aqara model ID | The iOS Device Control SDK lists Touchscreen Dial V1 as `lumi.switch.acn053`. The Android list calls the same ID Starry Knob V1. | [iOS device list](https://opendoc.aqara.cn/en/docs/SDKDevelopment/IOSDevelopmentGuide/Equipmentcontrol/DeviceControlSDKSupportedDeviceList.html), [Android device list](https://opendoc.aqara.com/en/docs/SDKDevelopment/AndroidDevelopmentGuide/Equipmentcontrol/DeviceControlSDKSupportedDeviceList.html) |
| HomeKit-reported model | The owner's HA device page displays `XNMB11LM`. Aqara's mainland China manual uses that identifier for the Starry Knob V1. The physical label and SKU of the observed unit remain unconfirmed. | Owner's HA device page, [Aqara mainland China manual](https://static-resource.aqara.com/temp/%E7%B9%81%E6%98%9F%E5%A6%99%E6%8E%A7%E6%97%8B%E9%92%AEV1%E8%AF%B4%E6%98%8E%E4%B9%A6_1718594255132.pdf#page=7) |
| Firmware | HA displays software `1.2.4` and hardware `1.0`. The Aqara app and a direct live HomeKit read reported `1.2.4_0018` on 2026-12-14, matching the analysed archive's version string. Home Assistant's stored accessory record still held `1.2.0_0006.0021` on 2026-12-18; a new direct connection timed out before reading, so it did not refresh that evidence. | Owner's HA device page, [hidden-services record](../research/2026-12-14-homekit-hidden-services.md), [build-view recheck](../research/2026-12-18-serial-post-init-recheck.md#homekit-build-view-check), [archived release record](https://github.com/absent42/Aqara-Firmware-Archive/blob/5b20215448a7a27270c17bd9a70cf249ebc0f172/Touchscreen%20Dial%20V1/lumi.switch.acn053/1.2.4_0018/release.json) |

On 2026-12-12 the owner confirmed HomeKit Device as the dial's sole integration in Home Assistant. The device page showed two switches, six button event entities, temperature and humidity sensors, and the Identify diagnostic control. One button displayed a recorded single press. The page showed no rotary entity. This observation covers the visible entity inventory on the existing pairing.

The Zigbee2MQTT Display Switch V1 EU issue and its converters identify `lumi.switch.aeu001`. Use `DS-K01D` and `lumi.switch.acn053` when evaluating evidence for the wall-mounted Dial V1. [Display Switch V1 EU issue](https://github.com/Koenkk/zigbee2mqtt/issues/26407), [Aqara Android model list](https://opendoc.aqara.com/en/docs/SDKDevelopment/AndroidDevelopmentGuide/Equipmentcontrol/DeviceControlSDKSupportedDeviceList.html)

## Transport evidence

| Interface | What the sources establish | What remains open for the dial |
| --- | --- | --- |
| Wi-Fi and Bluetooth | The EU manual documents 2.4/5 GHz Wi-Fi and Aqara Home's Bluetooth-assisted MagicPair onboarding. Aqara advertises standalone Wi-Fi operation. [EU manual](https://cdn.shopify.com/s/files/1/0710/9220/7830/files/V1_EN.pdf?v=1737544531), [Aqara EU store](https://eu.aqara.com/products/aqara-touchscreen-dial-v1) | A documented Bluetooth runtime event service and a direct Aqara LAN event API for this model remain unverified. |
| HomeKit over IP | Aqara's FAQ specifies two wired switches and six wireless mini switches over HomeKit for the wall version. The owner's HA page shows those controls plus temperature and humidity. [Aqara EU store FAQ](https://eu.aqara.com/products/aqara-touchscreen-dial-v1), [HA HomeKit Device](https://www.home-assistant.io/integrations/homekit_controller/) | The product sheet excludes rotation from third-party systems, and the full published characteristic list — including Hidden services — now confirms it: **the accessory exposes no rotary characteristic at all**. The same list found an undocumented vendor firmware-update control point that any paired controller can reach and that is now published in full. [Hidden services](../research/2026-12-14-homekit-hidden-services.md) [EU product sheet, footnote 3](https://manuals.plus/m/02274cf6d3c72dfc68c2dbc2a0bf1bff655e6a8d27cdb2176d8dc79aa2a38c46.pdf#page=2) |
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
- **Aqara Home device groups.** An August community report describes direct dial control of a Govee lighting group and reports incomplete state feedback from grouped Matter targets. An October report says brightness and colour-temperature adjustment of grouped Matter lights had stopped working. These reports cover adjustment of a target from the dial's screen. A [later China-region test](#community-lanlink-rotation-test-2026-12-13) observed Matter group control with internet access on `1.2.4_0018`. [August group report](https://www.reddit.com/r/Aqara/comments/1v5nlsb/comment/p5ffjth/), [October regression report](https://community.ankasa.com.cn/t/topic/139629)

### Community LANLink rotation test (2026-12-13)

Big-IoT-Man tested the China-market `lumi.switch.acn053` on firmware `1.2.4_0018` over Wi-Fi in the China Mainland region. The dial appeared as its own device in LANLink, reached through a Hub M3 (`lumi.gateway.acn012`). The tester logged LANLink frames at debug level, recorded two hours of idle traffic, then turned the dial in both directions at varying speeds. No dial-originated rotation report or unmapped path appeared. Neither `0.24.85` nor `0.29.85` was observed as a rotary report. [Upstream test report](https://github.com/absent42/Aqara-LANLink/issues/3#issuecomment-7680952476)

| Target | Observed result |
| --- | --- |
| One Aqara Zigbee bulb assigned individually | The bulb reported an on state, absolute brightness (`2.133.32923`) and colour temperature (`2.134.32927`). Eighteen reports identified the dial as the source with source code `45` and trigger `3`. Those were the only source-code `45` frames in about 3.5 hours of observation. The bulb continued to identify the dial during three brief WAN outages with the M3 and LANLink session already running. |
| Group of five Aqara Zigbee lights | Brightness control continued during the WAN outages. Each light reported its own state with source code `10` and trigger `18`. The reports carried no dial identifier. |
| Group of four third-party Matter lights | The lights reported brightness changes while the internet was available. Their reports carried no dial identifier. The dial showed an operation failure on both attempts with the WAN disconnected. |
| Group of two software Matter lights | With the internet available, the lights received absolute brightness and colour-temperature commands and an off command. This shows that grouped Matter targets accepted these controls in this configuration on `1.2.4_0018`. The tester did not try this software group with the WAN disconnected. |

The single-bulb reports offer a hub-dependent workaround. A consumer could infer the direction of a brightness adjustment from changes between successive values, within the bulb's dimming range. The test did not establish a report per detent. Offline startup and reconnect were outside the test, and the published LANLink architecture uses cloud calls for both. Direct operation on the EU `DS-K01D` and operation without an Aqara hub remain unverified. The result leaves the project's feasibility criteria open. [Upstream test report](https://github.com/absent42/Aqara-LANLink/issues/3#issuecomment-7680952476), [LANLink architecture](https://github.com/absent42/Aqara-LANLink/blob/4f972bb1899e0bf0fd351e7ab3aceea7dc66b016/docs/architecture.md)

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

The two IDs describe generic accumulated-angle characteristics. The panel application passes a signed adjustment to screen handlers as `UI_DATA_KNOB_PER_EVENT` (253). The settings list and the traced brightness handler add the step. The tunable-white handler subtracts it from the stored temperature value. Both light paths skip the setter when the bounded value stays the same. A lamp state can therefore miss turns at a limit. An external interface carrying the signed step remains unverified. [Offline trace and checks](../research/2026-12-13-firmware-lan-trace.md#how-the-light-screen-uses-a-turn), [Official model definitions](#official-model-definitions-read-on-the-china-server-2026-12-13)

#### Non-dial firmware control comparison (2026-12-13)

To check whether the two resource IDs are specific to the Dial V1, the verified Dial V1 image was compared with the archived Panel Switch S100 image at the same archive revision (`5b20215448a7a27270c17bd9a70cf249ebc0f172`). Both LFS objects were downloaded and checked against their `release.json` size and MD5, and against the Git LFS SHA-256 pointer.

| Image | Version / region | Size | MD5 | SHA-256 |
| --- | --- | ---: | --- | --- |
| Touchscreen Dial V1 (`lumi.switch.acn053`) | `1.2.4_0018`, EU | `23070824` | `d4d99709d7cb2ef7fd8fad89c52beb30` | `9ae8a299a796651c95a77fffb9965f0f896cb9f8a46c0679bda8634d460d1c39` |
| Panel Switch S100 (`lumi.switch.acn066`) | `1.2.0_0005`, includes EU | `26695784` | `4ddf4b1b12324ae2f8a4ded04d497a80` | `99744038c09029ea28ac37cef9cd3308512517f8e206704b0d45c83b928df1e1` |

Both images contain a SquashFS filesystem and a `bin/ha_master` binary. In each daemon, `0.24.85` and `0.29.85` occur once in the same kind of null-terminated resource/character-name table; nearby names include `char_RemoteSwitchRotateCurAnglePercent`, `char_RemoteSwitchRotateSumAnglePercent` and corresponding pressed-rotation angle names. This is positive evidence that these strings are part of code or metadata shared across Aqara panel models, rather than a Dial V1-specific implementation. The decimal port strings `22350` and `22352`, and the strings `rotate_angle`, `RotationAngle`, `RotationDirection` and `RotationEvent`, were not found in either extracted `ha_master`.

The archive revision has Smart Knob H1 (`lumi.switch.rkna01`) model and release metadata, but no firmware binary for either listed release (`0.0.0_1420` or `0.0.0_1530`). Therefore this is not the planned known-rotary-device control, and it cannot establish whether the IDs are used by that product. The shared strings also do not prove that the Dial V1 reports them: no checked per-model configuration ties either ID to `acn053`. Dial rotation support and, at this 2026-12-13 stage, listener ownership remained unverified. The later [property-service record](../research/2026-12-14-property-service-protocol.md#attribution-of-tcp-22350-and-22352) supplies a working station-link attribution by elimination, still without a decoded handshake. Detailed commands and checksums are in the [control-comparison record](../research/2026-12-13-firmware-control-comparison.md).

### Internal panel commands (2026-12-13)

The light screen and its switch icon share a target setter. The archived programs route the command through ubus and a Unix-domain socket to `ha_master`. The source markers `45` and `trg=3` occur in the common action formatter. They cannot distinguish turns from taps. One branch wraps the target action in `20.5.85`. The trace establishes neither an external subscription to this resource nor a rotary event. [Command path and control case](../research/2026-12-13-panel-command-path.md), [Offline formatter check](../tools/README.md#check-how-the-panel-labels-a-control-action)

### Target routing in the panel (2026-12-14)

In the archived EU `1.2.4_0018` build, `ha_driven` unpacks `20.5.85` into a target ID, resource and value. The Dial V1 and the non-dial S100 both select device control for this ID. Eight dispatch cases and six routing cases passed on each build. On the Dial, a matching non-group `subscribe` record with a nonempty `pid` can lead to a CoAP over UDP write to a peer. Other paths lead to agent or cloud handling. Runtime delivery and a hub-free event source for Home Assistant remain unverified. [Routing evidence and offline check](../research/2026-12-14-panel-target-routing.md)

The Dial can save and load panel configuration records in `device_control.conf`. Neither archived SquashFS image includes this file. The archives cannot establish the installed panel's current routes. [Configuration trace](../research/2026-12-14-panel-target-routing.md#where-the-records-come-from)

For a light already assigned to a panel, compare the target reports from turns and an icon tap. The outer ID may disappear during local processing. The unassigned panel can still support the settings-list comparison, which tests a separate question about navigation. [Observation plan](../research/2026-12-14-panel-target-routing.md#what-to-measure-next)

### Panel configuration and LAN subscriptions (2026-12-14)

In the Dial V1 EU archive, `cloud_aiot` can forward a panel configuration change to both the screen and the automation process. The `add_subscribe` action associates a target and resource with the panel. Its record can influence later controls. The LAN subscription handler uses separate storage. On both the Dial and S100, the tested LAN dispatcher recognized its subscription operation and reached the unrecognized branch for the panel configuration name, `add_subscribe` and `20.5.85`. Nine additional synthetic cases passed per build. [Configuration trace and tests](../research/2026-12-14-panel-configuration.md)

This explains one way to provision a target. Whether the panel needs the cloud at runtime remains open. No supported way to register Home Assistant for physical turns emerged from these comparisons. The catalogue's `8.0.2339` device list has no verified link to either saved file.

### Resource updates and switch clicks (2026-12-14)

ResourceSpace checks a report against its device and resource index. DeviceControl then checks the subscriber record. Two angle candidates and an invented resource passed the same comparisons when supplied with matching synthetic records. Separately, nine switch selectors in the Dial's click handler produced internal reports, including two resource IDs used for angles on a different model. A producer for a LAN report carrying signed turns on the EU Dial remains unidentified. [Firmware trace and offline checks](../research/2026-12-14-resource-space.md)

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

#### Official model definitions read on the China server (2026-12-13)

The `query.resource.info` call with the project's China Mainland key was rejected with code 106, so the API could not reach that catalogue. The console's Device Resource page could, and it is server-scoped: both models are listed on the China Mainland server. This corrects the control used above — the Smart Knob H1 is not absent from the vendor's definitions, and its zero result on the Europe server was a scoping effect rather than evidence.

- `lumi.switch.acn053` (Touchscreen Dial V1) declares 19 resources: three channel switch states, temperature, humidity, base temperature, occupancy reporting, proximity-wake function and distance gear, motor vibration, screen cleaning, power-on state, device protection, position, subscribed-device list, channel display, base type, device list style, and `14.172.85 rotation_sensitivity`. **No rotation angle, direction or rotation event is declared.**
- `lumi.switch.rkna01` (Smart Knob H1), read on the same server, declares nine rotary resources: `13.2.85`, `13.3.85`, `13.5.85`, `13.6.85`, `13.9.85`, `13.10.85`, `13.11.85`, `13.12.85` and `13.13.85` — signed current and cumulative angles and percentages, including pressed-rotation variants. The catalogue does express rotary input where a product supports it.

Two consequences follow. First, the vendor's own model definition for the dial has no rotary resource, so neither cloud polling nor message push can deliver turns on any server. Second, the resource-literal lead is now actively contradicted: knob rotation lives under a `13.x.85` family rather than `0.24.85`/`0.29.85`, and the dial's definition omits both, which matches the control-comparison finding that those literals are shared AIOT dictionary content. `14.172.85` agrees with LANLink's shipped Dial V1 mapping. Remaining work is to confirm the later station-link attribution with runtime evidence and to test whether a physical turn produces a direction-bearing local message; internal signed-input and command paths are documented separately above. Tables with types and access modes are in the [resource-list record](../research/2026-12-13-aqara-dial-resource-list.md).

Knowing the identifier family Aqara actually uses for rotary input allowed the archived images to be re-tested against the right literals. Every one of them — `13.2.85`, `13.3.85`, `13.5.85`, `13.6.85`, `13.9.85`, `13.10.85`, `13.11.85`, `13.12.85` and `13.13.85` — occurs with the same count in the Dial V1 image and in the knob-less Panel Switch S100 image, in both `bin/ha_master` and `bin/aqgui`, and inside generic resource-name runs next to identifiers such as `sensorId` and `modelSupport`. `rotation_sensitivity` and `14.172.85` do not appear in either binary. These resource literals therefore cannot support the rotation hypothesis: they are shared dictionary content, and that particular line of evidence is exhausted. It does not negate the separate signed-input and internal-command traces, whose external delivery remains unverified. Details in the [resource-list record](../research/2026-12-13-aqara-dial-resource-list.md#firmware-cross-check-against-the-identifier-family-2026-12-13).


## Read-only diagnostic plan

The following procedure can test firmware findings and community observations. A reproducible local event carrying direction would reopen the integration decision. [Revisit criteria](../research/2026-12-14-local-rotary-decision.md#when-to-revisit)

[Issue #2](https://github.com/ergo5/home-assistant-aqara-touchscreen-dial-v1-eu/issues/2) has a HomeKit entity baseline. The owner confirmed that the dial has no control target assigned in Aqara Home. An assigned-target trial would require a compatible target and an authorized observation point. With the current configuration, a turn only tests behaviour in the absence of an assigned target. Device tests, configuration changes and capture on the owner's LAN require authorization.

**Control trial without an assigned target.** With owner authorization, start in the middle of the panel's settings list. Record 30 seconds idle, then make three pairs of single steps in opposite directions, spacing turns by at least three seconds. Record the row change after each step. If the screen permits it, repeat the same navigation by touch. Keep the menu open without selecting or changing a setting. Compare any available local reports with the action times. This checks whether the panel exposes the input independently of a controlled device. A silent menu trial leaves target-specific commands open. [Internal event trace](../research/2026-12-13-firmware-lan-trace.md#signed-input-in-the-panel-interface)

1. **Observe a configured control safely.** Use a compatible target assigned for the trial and an authorized observation point that can see the dial's traffic, such as the AP or bridge. Start away from either limit. Observe at least 30 seconds idle, then three isolated single-detent turns in each direction and three safe button presses, spacing actions by at least three seconds. Record the target role, selected control, starting value, limits, reported source, firmware, interface and relative timing. Keep brightness and colour temperature results separate. Same-segment traffic can bypass the router. Timing correlations from encrypted traffic remain hypotheses.
2. **Verify direction using observable messages.** Use a documented interface or an authorized controller report if one becomes available. Record the event or command type, source and fields that distinguish direction across repeated trials. If the result is negative, record the interface, observation window and coverage limits. A target's state change by itself leaves the dial's event semantics unresolved.

Record sanitized results under [research/](../research/README.md). Omit IP and MAC addresses, serial numbers, unique IDs, names of rooms or entities, account identifiers, tokens, pairing codes and raw logs or captures.

## Local service reconnaissance (2026-12-12)

The owner authorized direct network tests. Scans ran from the operator's Proxmox host on the dial's own subnet, so no address translation or Tailscale path was involved. Results:

| Item | Observation | Interpretation |
| --- | --- | --- |
| ICMP | Host answers echo requests on the LAN. | Network stack is up. |
| Full TCP scan (65,535 ports, SYN) | Exactly three open ports: `22350`, `22352`, `46817`. All other ports actively reset (`closed`, not filtered). | A minimal service set. No SSH, Telnet, HTTP on 80/443, RTSP, MQTT, or the LANLink hub port `59703`. |
| UDP scan (top 300) | Only `5353` open. `59703` and `5683` (CoAP) closed. | No listener observed on those two ports. This leaves [outbound CoAP and conditional LAN handling](../research/2026-12-14-panel-configuration.md#separate-lan-handling) open. |
| `46817/tcp` | Plain TCP; a raw line request returns `HTTP/1.1 470 Connection Authorization Required` with no body. | A small HTTP-like service that expects an authorized session and then dumps the connection. TLS on the same port fails. |
| `22350/tcp`, `22352/tcp` | Accept, stay silent, never close on their own. TLS ClientHello on top gets no ServerHello and the socket is dropped. A bare MQTT `CONNECT` is accepted and acknowledged at TCP level but unanswered. | Binary, request-driven services. Not MQTT, not TLS. |
| `46817` fingerprint | `nmap -sV` guesses "http"; one scanner fingerprints it as an IKEA Tradfri controller `httpd`. | Consistent with a small embedded HTTP server, but not proof. |
| mDNS (`5353/udp`) | Socket is open but neither answers multicast queries on the segment nor to a unicast query. No `_services._dns-sd._udp`, `_aqara-setup._tcp` or similar advertisement was captured. | The panel's local name resolved through the local resolver, not through the device's own mDNS advertiser. Its identifying suffix is redacted. |
| Port mix | Three open TCP ports above `1024`. | The port numbers leave the service protocols and installed firmware build unresolved. |

Conclusions:

- **No shell is reachable directly.** AqaraGateway's Telnet login would need port 22 and the `lumi` root shell; both are absent. A Telnet or SSH attempt on this firmware is therefore not a viable path.
- **LANLink is not a candidate on this unit as shipped.** The integration and its probe handshake (ECDH on the hub port) need port `59703`; the device does not listen on it, so the existing model mapping cannot be exercised.
- The observed behaviour on `46817` is consistent with the existing HomeKit IP connection. The protocol roles of the two silent TCP services remained open at this stage; the later [working attribution](../research/2026-12-14-property-service-protocol.md#attribution-of-tcp-22350-and-22352) identifies them as `ha_master` station links by elimination, not by decoded traffic.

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

### Offline listener attribution and router-side capture (2026-12-13)

A full extraction of the checksum-verified Dial V1 image found no decimal strings `22350` or `22352`. Raw binary matches were common false positives: for example, `22352` appears as the low half of ARM address-building instructions in `ha_master`, paired with `movt` to point into `.rodata`, not as a standalone port. `ha_lanbox` contains `_aqara-setup._tcp.` and generic TCP listener code using runtime `ha_port`/`ev_port` properties; `fw_manager.sh` starts both `ha_lanbox` and `ha_master`. This makes `ha_lanbox` a candidate for a dynamic listener, but no value in the image maps it to either observed port. `ha_master` contains HomeKit server state and socket calls, but no exact port-to-process mapping was recovered. `ha_driven` documents UDP multicast port `10008`, consistent with the periodic multicast seen in capture. [Detailed offline scan and limits](../research/2026-12-13-live-capture-port-analysis.md)

The owner authorized one bounded passive capture on the router-side client bridge while operating the unconfigured dial. It used `tcpdump -p` with a 64-byte snapshot and wrote only to `/dev/null`; no payload or capture file was retained, and no configuration changed. The capture showed periodic DNS and multicast background traffic and an external TCP flow on port `11121` with recurring 220-/302-byte payloads. In the capture where the owner placed counterclockwise turns at approximately 19:38, a single 341-byte payload appeared at 19:38:02 and received a 55-byte response. This is a timing correlation only: the flow is encrypted/undecoded, the service is unidentified, and a later capture did not reproduce the packet; action timing in that repeat was not confirmed. No local rotation event has been demonstrated. See the [field record](../research/2026-12-13-live-capture-port-analysis.md).

A separate [background control](../research/2026-12-13-live-capture-port-analysis.md#background-control) was inconclusive. The first interval lost its totals to a counter error. The short retry did not confirm traffic visibility. Check for the periodic UDP traffic before the next authorized trial.

## Property service protocol and port attribution (2026-12-14)

The remaining network route to a shell was tested offline: the image was used as
an ARM sysroot and `bin/agetprop`, `bin/asetprop` and `bin/property_service` were
run under `qemu-arm-static` in a private mount namespace. No device or LAN traffic
was involved.

The property protocol is plain text over an **abstract** Unix socket named
`property_service`: `GET <name>`, `SET <name> <type> <value>`, `DUMP`, answered
with `ACK`/`NAK` and pushing `CHG` events. The server binds no routable socket:
under emulation it creates only `AF_UNIX` for the service interface and one
`AF_INET` datagram socket bound to `127.0.0.1:0` used to broadcast to
`127.255.255.255`, and the port it names in `ro.sys.prop_port` is randomized at
start (observed `55389`). The property service is therefore not reachable from
the LAN and is not one of the two silent listeners.

A scan of every Thumb immediate in every executable in the image found neither
`22350`/`22352` nor their `htons` forms, so the ports are not compiled in. The
listener code that matches the observed accept-then-silent behaviour belongs to
`bin/ha_master`, which contains the LAN stub sources (`lanstub/lan_agent.cpp`,
`lanstub/lan_central.cpp`, `lanstub/lan_task.cpp`) and takes its ports from
`persist.app.station_port` and `persist.app.station_alive_port`, with the
handshake done by an ECDH actor also present in `bin/ha_lanbox`. Attribution is
by elimination and by code presence, not by a decoded frame: the two listeners are
the panel's Aqara Home station links, ECDH-guarded. **A shell over the LAN is
still not reachable on the shipped unit.** Details and reproduction commands are
in the [protocol record](../research/2026-12-14-property-service-protocol.md).

## Hidden HomeKit services and the installed build (2026-12-14)

The accessory database Home Assistant already stores was read with `jq` through
the hypervisor guest agent. The device was not contacted for that step and pairing
material is not reproduced.

The published database contains 17 services. Home Assistant maps 15 of them and
the two remaining Aqara services carry the Hidden flag on every characteristic,
so they were previously unknown. They are vendor maintenance and account-binding
interfaces: software version and platform selection, scene execution, and account
binding fields. One of them exposes a writable firmware-update control point.

Two conclusions follow. First, **the HomeKit transport publishes no rotary
characteristic of any kind**, which closes the "Home Assistant hides a rotary
service" hypothesis against the complete list rather than the mapped subset.
Second, the accessory's own firmware-update entry point is reachable from any
paired HomeKit controller, and the device-side path behind it does not perform the
integrity check its naming suggests. The payload, checksum gate, transport
details, status machine and the `fw_manager.sh -n` burn call are published in full
in the [record](../research/2026-12-14-homekit-hidden-services.md); the owner
released the material for open publication, so the earlier embargo note is
redundant.

That control point was then exercised, four writes, over a separate HAP connection
opened with the pairing Home Assistant already holds. The flat JSON document is
accepted and starts a transfer from a plain HTTP server; the app's `sDev` envelope
is rejected. A 1 KB random file reached the device, nothing was flashed, and the
unit then stopped accepting further attempts — the guards in the start routine, an
inference from the code, not an observed error. The owner later reported on
2026-12-18 that the panel had already been rebooted. Whether that cleared the
busy state remains unverified until an authorized instrumented dry run.

Two live reads also settled open points: `Software Number` is **`1.2.4_0018`**, so
the stored `1.2.0_0006.0021` was only a stale cache. The live `Lumi Did` was also
read for the payload but is redacted here. The serial-console and
`post_init.sh` path was subsequently re-checked offline on 2026-12-18; see the
[boot-flow recheck](#serial-console-and-post_initsh-recheck-2026-12-18).
## Serial console and `post_init.sh` recheck (2026-12-18)

The checksum-verified `1.2.4_0018` rootfs retains `/usr/sbin/telnetd`, the
`post_init.sh` hook and explicit UART controls in `fw_manager.sh`. These are
shell-dependent debug paths, not a network route to a shell. The stock scan
found no running Telnet service. [Boot-flow recheck](../research/2026-12-18-serial-post-init-recheck.md)

If the hook is executable, `rcS` runs it in the background and exits before
`fw_manager.sh -r`, `app_start.sh -y` and `app_start.sh -m`. The vendor's
`fw_manager.sh -t -f` generator creates a generic AIOT hook whose daemon set and
arguments differ materially from the Dial V1's normal startup, including
`ha_lanbox`, dynamic HAP parameters, `sysservice` and `gui_monitor.sh`. Do not
use that generated hook unmodified. Physical UART pinout, electrical levels,
U-Boot behaviour and recovery remain unverified for `DS-K01D`; any hardware or
persistent startup change needs separate owner authorization.

## Feasibility gate

The current decision is to hold development. A future documented interface or reproducible direction-bearing event under the original conditions could reopen this gate. [Support confirmation and decision](../research/2026-12-14-local-rotary-decision.md)

Select a transport only after observing repeatable local messages that distinguish clockwise and counterclockwise turns. Record available button events. If a candidate produces those events, verify startup and reconnect in an owner-authorized isolated setup without internet or an additional Aqara hub. Record setup prerequisites and which actions work offline. [Issue #3](https://github.com/ergo5/home-assistant-aqara-touchscreen-dial-v1-eu/issues/3)

A successful feasibility test can lead to an async Home Assistant integration under `aqara_touchscreen_dial` with config flow, event entities and reconnect handling. Hardware validation should cover direction, latency, duplicate suppression and recovery on specified HA and firmware versions. Installation, removal and troubleshooting documentation belong with any eventual release.
