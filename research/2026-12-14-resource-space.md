# Which reports reach recipient selection and send preparation?

**Aqara Touchscreen Dial V1 EU · `lumi.switch.acn053` · archived `1.2.4_0018`**

In the traced automation process, an incoming report can reach recipient-selection and send-preparation branches when the panel already tracks that device and resource, a subscriber record matches both, and another lookup accepts the record's first identifier. The same code can handle updates received from a peer. A match tells us which report the subscriber requested, but the synthetic checks stop before message construction and do not demonstrate LAN delivery. To identify a turn we also need the producer, the event fields and the direction. [Project decision and Aqara reply](2026-12-14-local-rotary-decision.md)

## From a report to a subscriber

Addresses below are ELF virtual addresses in the Dial's `bin/ha_driven`. We compared the local executables byte for byte with their entries in the verified archives. The second build is Panel Switch S100 `lumi.switch.acn066`, `1.2.0_0005`. [Archive revision and hashes](2026-12-13-firmware-control-comparison.md#verified-images)

| Stage | What the Dial code does |
| --- | --- |
| Receive | In `OpResReportAttr`, a nonempty resource name and value reach virtual slot `+0x1c` at `0xaae12`. The BindingTable slot points to `0x29818`, which calls the ResourceSpace update at `0x298f8`. The separate call at `0xaae26` can dispatch a target command such as `20.5.85` independently of the lookup result. |
| Look up the report | `0xd8b20` calls `0xd7900` to look up the device ID and then its resource ID. A miss returns at `0xd8b40`. A hit stores the new value and timestamp before iterating registered callbacks. A record with zero callbacks still gets updated. |
| Register interest | Panel configuration and its reload call the registration function `0xd87bc` at `0xd4620` and `0xceb40`. LAN subscription processing and its loader call it at `0xcda9c` and `0xd2316`. The panel configuration includes a target device and a resource on it. [Configuration trace](2026-12-14-panel-configuration.md) |
| Select the recipient | The DeviceControl callback at `0xcfd54` leads to `0xcfaac`. It skips empty values. It compares the reported device ID and resource ID with both strings in each subscriber record at `0xcfafc–0xcfb2a`. The additional list lookup at `0xcfb48` must succeed to reach `0xcfb6c`. |
| Prepare delivery | The selected branch at `0xcf41c` prepares `/lumi/gw/res/down` and calls the LAN sender through virtual slot `+0x3c` at `0xcf630`. On receipt, `lanResDown` can call the BindingTable update slot at `0x8e904`. A separate configured-target branch calls `publishLocalMsg` at `0xcfcdc` and builds `20.4.85` with target feedback. Neither branch establishes that the local panel originated an input gesture. |

## Physical controls and resource names

In the Dial's `bin/sysservice`, `switchSetState` can call the wireless-click handler through slot `+0x10` at `0x95d32`. Initialization stores the table returned by `0x93a18` at `0x97cd8`. Its entry at `0x12ce18` points through `0x938c4` to `resReportWrilessClickState` at `0x4e158` (firmware spelling). The handler sets an integer value. When reporting is enabled, `0x46e64` formats the packed resource ID using `0x477f8`. The tested descriptors select the internal `agentResourceValueReport` call at `0x46f78`.

| Synthetic switch input | Resource handed to the report function |
| --- | --- |
| `0x11`, `0x12`, `0x13` | `13.4.85`, `13.5.85`, `13.6.85`, respectively |
| `0x81` through `0x86` | `13.21.85` through `13.26.85`, respectively |

The value at that boundary follows the integer passed by the caller. The physical mapping of the selectors and the correspondence with Home Assistant's six button entities remain unknown. In particular, the Smart Knob H1 catalogue uses `13.5.85` and `13.6.85` for angles, while this function in the EU wall panel can produce both IDs from click inputs. Resource ID interpretation depends on the device and producer. [Official model comparison](2026-12-13-aqara-dial-resource-list.md)

The Dial GUI processes signed steps as `UI_DATA_KNOB_PER_EVENT`. The trace ends inside the panel for that input. We could not connect it, `0.24.85` or `0.29.85` to a report sent by the Dial to a LAN subscriber. Target state, switch clicks and signed turns have separate producers in the paths examined. [Signed UI input](2026-12-13-firmware-lan-trace.md), [target commands](2026-12-14-panel-target-routing.md)

## Offline checks

- **ResourceSpace** — 22 cases passed on each archived panel. Missing devices, mismatched resources and prefixes miss the index. A matching entry updates even with zero callbacks. For an installed callback, the cases exercise empty values, missing subscriber records, a mismatched peer and matching records. With matching synthetic entries, `0.24.85`, `0.29.85` and an invented resource name all reach the branch before message construction. The index accepts names supplied by its caller. The tests use artificial records and stop before sending.
- **Click reporting** — 28 cases passed on the Dial. Nine selectors each used the synthetic values 1 and 2, then ran with reporting disabled. One out-of-range selector checked the default branch. The enabled cases stopped at the internal reporting function and checked the resource and value. The missing link is a physical turn causing a direction-bearing report on the LAN.

The checks execute selected instructions from hash-verified files using Unicorn 2.1.4. Fixtures and substitutes are documented in the scripts. The app and a later direct live read identified the installed version string as `1.2.4_0018`, matching this archive; the running binary was not checksum-verified against it. [Commands and dependencies](../tools/README.md#check-resource-updates-and-switch-clicks)
