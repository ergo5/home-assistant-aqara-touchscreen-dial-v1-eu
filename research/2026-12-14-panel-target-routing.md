# How the panel routes a target command

**2026-12-14 · Touchscreen Dial V1 EU · `lumi.switch.acn053` · archived `1.2.4_0018`**

The panel can unpack `20.5.85` into a target device ID, resource name and value. The same comparison selects device control on the Panel Switch S100, which has no dial. **Watching for this ID alone would miss the distinction between turning the dial and tapping a control.** The receiving code can use the inner command without preserving the outer ID.

The Dial archive contains a conditional CoAP over UDP path for a write to a known peer. We found no evidence here of a public subscription for Home Assistant, a broadcast of signed steps or a way for an unassigned panel to deliver turns. Which route runs on an installed unit remains unknown.

## From report to command

Follow the [target-dependent branch in `ha_master`](2026-12-13-panel-command-path.md#a-conditional-report-in-ha_master). Addresses below are ELF virtual addresses in the Dial build. These are matching producer and consumer paths in different programs. We did not observe a live handoff between them.

| Stage | Static evidence |
| --- | --- |
| Produce the report | The call at `ha_master:0x2ae5a6` passes the wrapped target action to `0x834a0`. In `0x82ca0` the non-heartbeat path can invoke `ha_auto` / `inject` with `200.3.2` at `0x82d84` and continue to build `auto.report` at `0x82dce`. The latter uses `/lumi/res/report/attr`, `src` and `res_list` before the writer call at `0x82e78`. |
| Check the additional consumer | In `lib/libha_auto.so`, `ha_auto_inject` at `0x187c` compares the method against a table. Entry `0x11ee8` names `200.3.2` and the relocation at `0x11eec` resolves to `attr_changed`. This is an internal callback. |
| Receive a report | In `bin/ha_driven`, the registration at `0x9ff04` and `ToLocalMessage` at `0xa817a` refer to `auto.report`. The report builder at `0xafa18` loads the `OpResReportAttr` table at `0xafbda`. Its execute method at `0xaac2c` iterates the resources and calls `0xd4ec8` at `0xaae26`. |
| Select the action | After parsing the source, the dispatcher compares the name with `20.5.85` at `0xd4f0a–0xd4f14`. Equality leads to the call at `0xd4f20`. The selected `devControl` method at `0xcef28` reads the nested `did`, `res_name` and `value` at `0xcefec`, `0xcf022` and `0xcf054`. |

## Where the records come from

The Dial can load saved records at startup and persist changes after panel configuration. **The archive cannot tell us which records exist on an installed panel.** Both `ha_driven` binaries contain the filename `device_control.conf`. Neither archived SquashFS filesystem includes a file with that name. To repeat the inventory check, list the [verified images](#offline-control) with `unsquashfs -ls -o OFFSET IMAGE` and compare the final path component exactly.

| Dial code path | Static evidence |
| --- | --- |
| Resolve the filename | The `Config` constructor at `0x17a40` installs the table at `0xea580`. Slot `+0x38` points to `0x17d80`, which appends `device_control.conf` at `0x17dac–0x17db2`. |
| Read on initialization | `LanUdp` initialization calls `0xd25bc` at `0x9410a`, reaching `0xce588`. The loader resolves the name at `0xce5be–0xce5c0`, checks for the file at `0xce5c6` and can read it at `0xce5fa`. A missing file returns before record parsing. |
| Save after configuration | `OpPanelConfig` has an execute entry at `0xf8eac` pointing to `0xa98d8`. It calls `0xd406c`, which checks operations including `add_subscribe` and `del_subscribe`. After processing records it can call `0xd105c` at `0xd44e0`. That routine resolves the same filename at `0xd183e–0xd1840`, serializes the data and invokes the file writer at `0xd186c`. |

The [configuration follow-up](2026-12-14-panel-configuration.md) traces a producer of these records through `cloud_aiot` and compares it with a separate LAN subscription handler. No file on a running panel was read or changed.

## Which route can carry the write?

`devControl` looks up records at `0xcf088`. The record parser reads `subjectId`, `pid`, `rid`, `type` and `funcType` at `0xce892`, `0xce8e6`, `0xce938`, `0xce9dc` and `0xcea80`. The assignments at `0xcebae–0xcebf0` put these fields at offsets `+0x28`, `+0x88`, `+0x58`, `+0x40` and `+0xb8` respectively.

The code handles `funcType=group` separately. For a non-group record, it checks the target, resource and `type=subscribe` at `0xcf106–0xcf12a`. A match allows the routing logic to compare `pid` and `subjectId` against a value returned by the same getter. The table calls this value the local identifier. The meaning of `pid` beyond this routing decision is unresolved. The word `subscribe` here describes an internal record. It does not establish an API for external listeners.

| Path in `ha_driven` | Evidence and limits |
| --- | --- |
| Agent | An empty lookup or exhausted search leads to `0xcf236`. Equality with the local identifier for either `pid` or `subjectId` leads to a second agent call via `0xcf2d8`. Both calls reach `0xcd534` and `0xa3738`. The `OpWriteResource` implementation at `0xb87e8` passes a gateway write to the agent. `ToAgentMessage` can map it to `auto.control` at `0xa73b8`. Subsequent delivery is unresolved. |
| Cloud handling | After both local comparisons fail, an empty `pid` at `0xcf18a` leads to `0xcf2ea`. The call at `0xcf2fa` leads through `0xce484` to an `OpCloudDevWrite` object at `0xaefb4`. No cloud delivery was measured. |
| LAN peer | After both local comparisons fail with a nonempty `pid`, the virtual call at `0xcf1a0–0xcf1a2` selects slot `+0x30`. On the `LanUdp` implementation this reaches `0x94f5c` and then `0x9484c`. The code builds the gateway write label `/lumi/gw/res/write` and calls `lanRpcSend` at `0x94d54`. Additional lookups and delivery checks can still prevent a send. |

**How the LAN call was resolved.** The `AutomaticImp` constructor calls the `LanUdp` constructor at `0x8b12a`. In turn, `LanUdp` constructs `DeviceControl` at `0x8cb3a` and stores it at offset `+0x20`. The latter saves the parent pointer at `+4` at `0xcceec`. The getter at `0x8c4b0` returns this control object. The dispatch code calls the getter at `0xaae1c` and `devControl` retrieves the parent at `0xcf194`. The `LanUdp` table at `0xf5f14` has Thumb pointer `0x94f5d` in slot `+0x30`.

Within `lanRpcSend` at `0x94294`, a successful path calls `0x8d414` at `0x94634`. After a further lookup at `0x8d4b4`, the call at `0x8d4fc` can reach `sendCoap` at `0x8ce78`, `sendTo` at `0x8ccd0` and the imported `sendto` at `0xde616`. This establishes a possible outbound command. It does not establish which device would receive it or whether a hub is needed.

## Offline control

Use the [verified archives](2026-12-13-firmware-control-comparison.md#verified-images) from [revision `5b20215`](https://github.com/absent42/Aqara-Firmware-Archive/tree/5b20215448a7a27270c17bd9a70cf249ebc0f172). Read each file with `unsquashfs -cat -o OFFSET IMAGE FILE` and compare its SHA-256. The [previous trace](2026-12-13-panel-command-path.md#reproduction-and-limits) records the Dial `ha_master` hash. Resolve ARM Thumb calls and relocations with Capstone 5.0.6 and pyelftools 0.32.

| Model and build | Offset | File | SHA-256 |
| --- | ---: | --- | --- |
| Dial V1 `1.2.4_0018` | 2489448 | `bin/ha_driven` | `b360065524844372d5fa047fe309583aace625eb4bd3b0d646ef730e6c1b2002` |
| Dial V1 `1.2.4_0018` | 2489448 | `lib/libha_auto.so` | `c3cd8cad0958d39659d3678510133b36802916c27e4e59650d6da614a28538b5` |
| S100 `lumi.switch.acn066` `1.2.0_0005` | 2492008 | `bin/ha_driven` | `236198e342f331f66249faf267a8314c3dc61faa9930f46eae486a9ad47522c2` |

The [Unicorn 2.1.4 tool](../tools/README.md#compare-the-two-panels-resource-dispatchers) includes two checks for this trace. The first starts at `0xd4ef0` on the Dial and `0xd4918` on the S100. It runs only the comparison blocks, substitutes string equality and stops before each handler. All eight cases passed on each build.

| Synthetic resource | Result on both builds |
| --- | --- |
| `20.5.85` | Selected `devControl` at `0xcef28` on the Dial and `0xce950` on the S100. |
| `20.1.85`, `20.6.85`, `20.7.85`, `8.0.2156` | Selected four other handlers. |
| `0.3.85`, `0.24.85`, `0.29.85` | Fell through this comparison block. Other consumers remain possible. |

The second test loads the original type constants and enters the comparison block at `0xcf10e` on the Dial and `0xceb36` on the S100. It assumes a non-group subject match, supplies a synthetic identifier for the getter and substitutes string operations. All six cases passed on each build. The route names below refer to the Dial destinations. The S100 check verifies the corresponding branches only.

| Synthetic record, one change per test | Branch reached before delivery |
| --- | --- |
| Matching resource, `type=subscribe`, distinct subject and nonempty peer `pid` | LAN call preparation |
| Resource differs | Next record |
| Type differs | Next record |
| `pid` equals the local identifier | Agent |
| `subjectId` equals the local identifier | Agent |
| Empty `pid` | Cloud handling |

These tests do not exercise source validation, record provisioning, delivery, physical gestures or the network. The app and a later direct live read identified the installed version string as `1.2.4_0018`, matching this archive; the running binary was not checksum-verified against it.

## What to measure next

- **No assigned target.** The [settings-list control](../docs/research-handoff.md#read-only-diagnostic-plan) can compare idle, turns and equivalent touch navigation when the owner is present. Silence in that trial cannot rule out a route that requires a configured target.
- **An assigned light with authorized controller reports.** Compare alternating turns at mid-range brightness with an icon tap and idle. Record the target resource, old and new values and source separately. Keep any reported signed step separate from a direction inferred from brightness. The [source markers](2026-12-13-panel-command-path.md#what-the-source-identifies) alone cannot identify a gesture. A missing outer `20.5.85` is inconclusive.

A [community bulb observation](https://github.com/absent42/Aqara-LANLink/issues/3#issuecomment-7680952476) supports looking at the target. Its CN installation used an M3. The [LANLink model definition](https://github.com/absent42/Aqara-LANLink/blob/4f972bb1899e0bf0fd351e7ab3aceea7dc66b016/custom_components/aqara_lanlink/device/models/switch_acn053/data.json) does not declare `20.5.85`. Neither source demonstrates hub-free rotary delivery on the EU unit.
