# What the panel subscribes to

**2026-12-14 · Touchscreen Dial V1 EU · `lumi.switch.acn053` · archived `1.2.4_0018`**

The traced `add_subscribe` operation arrives through the panel configuration path in `cloud_aiot`. It associates a panel with a **target device and a resource on that target**. The resulting record can guide a later [target write](2026-12-14-panel-target-routing.md#which-route-can-carry-the-write). We found no way in this path to register Home Assistant as a listener for physical turns.

The LAN code also uses the word “subscribe”. Its dispatcher recognizes a separate operation and its records have their own storage. On both tested builds, the panel configuration name, `add_subscribe` and `20.5.85` all reached the unrecognized-name branch in that dispatcher.

## Where the configuration comes from

These are static observations from the Dial image. Addresses are ELF virtual addresses. The two programs on the receiving side have matching registrations and parsers. We did not observe a live message or establish which app action caused one.

| Stage | Evidence |
| --- | --- |
| Configuration arrives | In `bin/ha_master`, the `cloud_aiot` methods at `0x2b15e0` and `0x2b1b8c` call the `aiot_task` dispatcher at `0x2bc9cc`. It compares names in a table with 24-byte entries. The entry at `0x5285a8` pairs `/lumi/gw/panel/config/down` with the Thumb pointer `0x2bd241`. The handler checks for a device, operation type, data and configuration list. |
| Update the screen | The virtual call at `0x2bd2b6` passes the action `panel`. It resolves through `0x2b1890` and `0xa9764` to `0x2b00c0`. That function builds a cloud event and calls the `panel.action` formatter at `0x2b0184`. In `bin/sysservice`, `0x2c35e` selects `cloud_event_action_panel_Handle`. It distinguishes add and delete at `0x2b34e` and `0x2b36e`. The add handler at `0x1ab08` reads the view type, target, resource and configuration ID. |
| Forward to automation | The same `ha_master` handler can reach a second virtual call at `0x2bd38c`. With the `cloud_aiot` table it goes through `0x2b18c8` and `0xa96a4` to `0x82fec`. The zero flag selects `auto.ifttt` at `0x83054–0x83062`. The formatter carries the original name and value. |
| Parse the configuration | In `bin/ha_driven`, the registration at `0x9fe2c` includes `auto.ifttt`. The name loaded at `0x1712c` is paired with the parser pointer `0xb0035` at `0x1716c`. It loads the `OpPanelConfig` table at `0xb011a`. The execute entry at `0xf8eac` resolves to `0xa98d8`, which passes the panel ID, operation type and configuration map to `0xd406c`. |

**How to verify the two virtual calls.** The `cloud_aiot` constructor installs its interface tables at offsets `+8` and `+0x10` at `0x2b3e82` and `0x2b3e8e`. It passes itself to the task constructor at `0x2b3f32`, which stores the reference at `0x2c225c`. Resolve slot `+0x78` at table `0x47fce8` for the screen path and the first slot at `0x47fe18` for automation. Clear the Thumb bit on each function pointer.

The default operation table at `ha_master:0x4820f0` pairs `add_subscribe` and `del_subscribe` with `20.2.85` and `20.3.85`. The code loads this table at `0x2bd2f2`. A separate branch for `agreementType` equal to 2 uses different resources. The installed panel's branch is unknown. These mappings alone cannot identify a rotary report.

## What changes in the record

- **Target.** The parser indexes entries by `configId` and reads `subjectId`, `resourceId` and `pid` at `0xb032c`, `0xb0396` and `0xb047c`. The add branch at `0xd4502` copies the record and sets its type to `subscribe` at `0xd45ac–0xd45b2`. A conditional call at `0xd4620` passes the routing ID, subject and resource to `ResourceSpace` with `DeviceControl` as the callback object. This is evidence for tracking the target resource inside the panel.
- **Configuration time.** The incoming `time` at `0xb061e` is stored at record offset `+0xe8` at `0xb06f4`. For an existing matching entry, `0xd41f6–0xd420e` skips the current add when the saved and incoming values are equal. The writer uses the key `ctime` at `0xd1450` and reads the same offset at `0xd149a`. This comparison concerns configuration changes. It provides no information about the timing or number of turns.
- **Persistence.** The loop can call the [configuration writer](2026-12-14-panel-target-routing.md#where-the-records-come-from) at `0xd44e0` even after skipping an entry. The startup code loads `device_control.conf` at `0xd25c0` and then separately loads `lan_subscribe.conf` at `0xd25c6`. The second filename comes from `Config` slot `+0x3c` at `0x17e20`. Its loader reads subscriber and resource identifiers at `0xd216a` and `0xd21b0`.

## Separate LAN handling

The CoAP receive path in `ha_driven` can call the dispatcher at `0x92c78` from `0x92fdc`. The LAN subscription comparison at `0x92cf6` leads to `lanSubscribe` at `0xd25d0`. It can call the second writer at `0xd2968`. That writer uses the filename from slot `+0x3c` at `0xd056a` and invokes file output at `0xd0590`. The two record sets can use common internal resource tracking. Their separate loaders and writers do not establish third-party access.

## Offline controls

Run the [hash-checked comparison tool](../tools/README.md#compare-the-two-panels-resource-dispatchers) on the [verified Dial and S100 binaries](2026-12-14-panel-target-routing.md#offline-control). The S100 control is `lumi.switch.acn066` build `1.2.0_0005`. Each build passed the following nine new cases, in addition to the earlier eight resource and six routing checks.

| Isolated comparison | Synthetic input | Result on both builds |
| --- | --- | --- |
| Existing record | Add with equal time values | Skip this record |
| Existing record | Add with a greater or smaller incoming time, two cases | Continue past the equality check in both cases. Later acceptance is untested. |
| Existing record | Delete with equal time values | Continue past this check |
| LAN name | Heartbeat and LAN subscription, two controls | Each reached its own matching branch |
| LAN name | Panel configuration name, `add_subscribe`, `20.5.85`, three cases | Each passed all 13 distinct comparisons and reached the unrecognized branch |

The configuration check starts at `0xd41f6` on the Dial and `0xd3c1e` on the S100 after loading the original operation constants. The LAN name check starts at `0x92c80` and `0x92708` respectively. Unicorn 2.1.4 executes only isolated comparisons with substitute string equality. It stops before any file operation or message handler. A name mismatch says nothing about a differently wrapped message, another dispatcher or runtime availability.

For the static trace use the [archived images and SquashFS offsets](2026-12-14-panel-target-routing.md#offline-control) and the [executable hashes](2026-12-13-panel-command-path.md#reproduction-and-limits). We checked ELF segments, pointers and calls using pyelftools 0.32 and Capstone 5.0.6. Listing each image with `unsquashfs -ls` found neither saved filename. Both could exist on an installed unit.

## Implications for Home Assistant

The [Aqara Android SDK guide](https://opendoc.aqara.com/en/docs/SDKDevelopment/AndroidDevelopmentGuide/Equipmentcontrol/DeviceControlSDKUsage.html) describes opening a paired device page and receiving app callbacks. We found no documented registration for physical turns there. Aqara's [supported-device discussion](https://forum.aqara.com/t/touchscreen-dial-v1-supported-devices/173386) concerns which targets the panel can control.

The [China-region catalogue](2026-12-13-aqara-dial-resource-list.md#dial-v1-lumiswitchacn053-china-mainland-server--19-resources) names `8.0.2339` as `subscription_device_sequence1`. [LANLink's model file](https://github.com/absent42/Aqara-LANLink/blob/4f972bb1899e0bf0fd351e7ab3aceea7dc66b016/custom_components/aqara_lanlink/device/models/switch_acn053/data.json#L82) marks it for review. Neither ASCII string occurs in the extracted regular files checked on the Dial (3,350) or S100 (3,407), excluding symlinks. This search cannot rule out generated or encoded IDs. A connection to either saved file remains unverified.

**Decision.** Keep configuration evidence separate from runtime delivery. An existing cloud configuration path does not settle whether a saved target can work offline. For a panel already controlling a lamp, use [authorized target reports](2026-12-14-panel-target-routing.md#what-to-measure-next) to compare a turn with an icon tap. On the unassigned panel the [settings-list control](../docs/research-handoff.md#read-only-diagnostic-plan) remains independent of target routing. The app and a later direct live read identified the installed version string as `1.2.4_0018`, matching this archive; a hub-free event source remains unconfirmed.
