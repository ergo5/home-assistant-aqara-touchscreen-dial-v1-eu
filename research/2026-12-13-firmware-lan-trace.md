# Offline trace of Dial V1 rotation resources

**Result, 2026-12-13.** The archived `lumi.switch.acn053` firmware `1.2.4_0018` constructs generic accumulated-angle characteristics for `0.24.85` and `0.29.85`. The trace did not establish a model-specific path from the wall dial's own rotation to a LAN report carrying either ID. The app and a later direct live read identified the installed version string as `1.2.4_0018`, matching this archive; the running binary was not checksum-verified against it. [Pinned OTA image](https://github.com/absent42/Aqara-Firmware-Archive/blob/5b20215448a7a27270c17bd9a70cf249ebc0f172/Touchscreen%20Dial%20V1/lumi.switch.acn053/1.2.4_0018/20260916102843_lumi.switch.acn053_AIOT_V1.2.4_0018_20260909_2beb30.bin)

## Image and method

- Verified the archived Git LFS object at revision `5b20215448a7a27270c17bd9a70cf249ebc0f172`. It is `23070824` bytes and has SHA-256 `9ae8a299a796651c95a77fffb9965f0f896cb9f8a46c0679bda8634d460d1c39`.
- Read selected files from the SquashFS 4.0 image at byte offset `2489448` with `20046442` bytes used. The inspected executables are 32-bit ARM ELF images. Resolved Thumb references to the resource and characteristic names with Capstone 5.0.6 and pyelftools 0.32. Checked the paired references in disassembly by following the destination object across the calls.
- Searched `bin/ha_master`, `bin/aqgui`, `bin/ha_driven`, and 162 selected JSON and configuration files under `etc/prop-model`, `etc/mha_master_conf`, and `usr/share/aqgui/device_json`. The catalogue search includes the model-to-PID and type-to-model lookup files.
- Used Unicorn 2.1.4 to check isolated arithmetic and comparison instructions from `bin/aqgui` (SHA-256 `476a0ec5b2d075ead1ede561351f37d2060caf891edbd80e652346c74e471571`). The rest of the trace is static. No panel, lamp or network session was involved.

## Observations

In `ha_master`, the ID and name pointers are supplied while building the same property object. The addresses below are ELF virtual addresses of the Thumb instructions that finish loading the respective pointers.

| Resource ID | Characteristic name | ID / name pointer loads |
| --- | --- | --- |
| `0.24.85` | `char_RemoteSwitchRotateSumAnglePercent` | `0x17eee6` / `0x17ef02` |
| `0.24.85` | `char_SwitchRotateCumulatePercent` | `0x1b478e` / `0x1b47aa` |
| `0.29.85` | `char_RemoteSwitchPressRotateSumAnglePercent` | `0x17e912` / `0x17e92e` |

A second construction block pairs the remote-switch names with the same IDs at `0x16d9e0` / `0x16d9fa` and `0x16dbb6` / `0x16dbd0`. These references establish the property mappings in this image. The inspected blocks construct descriptors and provide no model-specific LAN send evidence. AqaraGateway maps the same IDs to `rotate_angle` in a shared model definition. [AqaraGateway mapping](https://github.com/niceboygithub/AqaraGateway/blob/2b69a6239e11cfb9c085b0252e05d56f718d1b25/custom_components/aqara_gateway/core/utils.py#L995-L1015)

The GUI data has a separate path. In `bin/aqgui`, the knob callback region references `__knobEventCb`, `ui_data`, and the curtain widget. Neither `aqgui` nor `ha_driven` contains either ID as a null-terminated literal. The exact model occurs as a GUI alias in `device_json/12_switch_2c.json` under `supportOthers`. The alias has `modelId` and `name` fields. The two IDs occur together in the separate `69_vrf_point_t1.json` catalogue. None of the searched catalogue files contains the exact dial model and either ID together.

## Signed input in the panel interface

The archived Dial V1 application `bin/aqgui` is a 32-bit ARM Linux executable. Its settings list consumes a signed relative movement. The direction of a physical clockwise turn and the number of input units per detent still need measurement.

To reproduce the trace, resolve the reference to the null-terminated `UI_DATA_KNOB_PER_EVENT` string in the GUI data table. Check adjacent 40-byte records against their names and IDs, then follow the matching event ID through the Thumb code in the same executable. Addresses refer to this archived build only.

**Address correction.** The previous trace applied the code segment's offset to the event table. The table belongs to the second ELF `PT_LOAD` segment, which maps file offset `0x2b3488` to virtual address `0x2d3488`. The record at file offset `0x2c3bd0` therefore has virtual address `0x2e3bd0`. The event ID is unchanged.

| Stage | Static observation |
| --- | --- |
| Event table | The record at `0x2e3bd0` contains ID 253 (`0xFD`). Its pointer at `0x2e3bdc` names `UI_DATA_KNOB_PER_EVENT` at `0x27e2e0`. Adjacent IDs 252 and 254 identify the background image and radar setting. |
| Producer | `persenterKnobPerSlot` at `0x117354` passes the incoming four-byte value to the UI data setter under ID 253. The signal connection text names `knobPerSignal` and that slot. |
| Settings list | `lvextSettingUiDataUpdateSlot` checks ID 253 at `0x14b966`. After visibility and message-window checks, it reads the event and calls `lvextListViewChildNext` at `0x14ba24`. The latter tests the sign, adds the value to the current index and limits the result to the list bounds. |
| Light control | `lvextDevLightUiDataUpdateSlot` checks the same ID at `0x15e3fe` and reads it at `0x15e6b8`. One control mode selects different actions for positive and negative values and repeats by the magnitude of the input. |
| Panel brightness | `lvextBrightKnobSlot` checks ID 253 at `0x151486`. This is a separate handler from the light control screen. |

The ID is internal to the GUI. A link from this value to either angle resource or to a LAN message remains unverified. In the comparison Panel Switch S100 image, the GUI lacks the exact strings `UI_DATA_KNOB_PER_EVENT` and `persenterKnobPerSlot`. [Image versions and hashes](2026-12-13-firmware-control-comparison.md)

## How the light screen uses a turn

The light screen passes the signed input to different handlers depending on the selected control. The two paths below calculate an absolute target value. A turn at a limit can produce no change, and the same input sign can have opposite effects on different controls.

| Control | Signal and connection | Calculation after the UI checks |
| --- | --- | --- |
| Brightness, mode 0 | At `0x15e9de` the screen calls `lvextDevLightAddSignal` (`0x15c8a8`). The connection at `0x1241ce` selects `lightLightAddLightSlot` (`0xcba08`). | Add the step to the current level at `0xcba88`. Clamp to the stored limits and skip an unchanged value at `0xcbb42–0xcbb50`. |
| Colour temperature, mode 1 | At `0x15ea82` the screen calls `lvextDevLightAddTempSignal` (`0x15c91c`). The tunable-white connection at `0x11b400` selects `tempLightLightAddTempSlot` (`0xcdef8`). | Subtract the step from the current numeric value and clamp at `0xcdf20–0xcdf30`. Skip an unchanged value at `0xcdf58–0xcdf5a`. |

To verify the connections, follow the two global offset table loads before each call. The brightness pair at `0x1241be` and `0x1241c2` resolves to `0xcba09` and `0x15c8a9`. The temperature pair at `0x11b3f4` and `0x11b3f6` resolves to `0xcdef9` and `0x15c91d`. The low bit marks Thumb code. Both handlers format the new value as a decimal integer and call the internal `pointSetSlot` (`0xb6c34`) at `0xcbb6c` and `0xcdf82` respectively. The trace ends inside the application.

**Offline check.** The [reproducible check](../tools/README.md) passed 2,177 synthetic cases. It applied steps `-10, -3, -1, 0, 1, 3, 10` to every starting value in a ten-row list (0–9), a brightness range (1–100) and a temperature range (200–400). It checked both the computed result and the equality flag. For example, a step of `+3` takes brightness from 50 to 53 and the temperature value from 300 to 297. At brightness 100 the same step leaves the value unchanged. These ranges are test inputs. Physical direction, units per detent, active device limits and report frequency remain unknown.

The [community test with an M3](https://github.com/absent42/Aqara-LANLink/issues/3#issuecomment-7680952476) observed absolute brightness on one assigned lamp. That result is consistent with the brightness calculation. A lamp state alone cannot recover every turn, especially at a limit. For a future controlled trial, record the selected control, starting value, limits and source attribution alongside the direction of each turn.

### Does any path preserve the relative step?

`lightLightAddLightByAddPointSlot` (`0xcb638`) formats the signed input before reading the current brightness. It calls the setter at `0xcb690` using a separate target field (`+0xd8`). `lightAddPointAbleIs` tests whether that field is populated at `0xcade8`. None of the six inspected brightness signal connections directly selected this handler. To reproduce that check, resolve the slot pointer loads at `0x11b3bc`, `0x11b478`, `0x11b978`, `0x11ba76`, `0x1241be` and `0x124850`. The handler also appears in the dispatch table at `0x2eedd0`. Its runtime use on the Dial V1 remains open.

The compiled light tables pair `lightAdd` with `1.10.85` (ID and name pointers at `0x2d7e8c` and `0x2d7fcc`) and `tempAdd` with `1.11.85` (`0x2d8314` and `0x2d8454`). Both pairs also appear in the S100 GUI. Neither name occurs in the 162 Dial V1 configuration files checked. In `3_mode_change_light.json`, the dimmer `lumi.dimmer.rcbac1` uses `1.10.85` for `channel_mask`, consistent with its [LANLink model definition](https://github.com/absent42/Aqara-LANLink/blob/4f972bb1899e0bf0fd351e7ab3aceea7dc66b016/custom_components/aqara_lanlink/device/models/dimmer_rcbac1/data.json#L110-L115). These IDs need model-specific context. Neither is established as a Dial V1 rotation report.

The [follow-up command trace](2026-12-13-panel-command-path.md) checks four additional temperature connections and follows the common setter through `sysservice` to `ha_master`. The switch icon uses the same path. The source markers alone do not identify a turn.

## Lighting profiles and virtual targets

Of 70 JSON profiles in the Dial V1's `usr/share/aqgui/device_json`, 15 include `light` in at least one `link_support` entry's `function_range`. These files are byte-for-byte identical in the S100 control image. Collecting unique nonempty `modelId` values from those 15 profiles and their `supportOthers` entries gives 58 names. They include `app.group.light`, `app.group.color` and `app.group.temperature`. No named lighting target starts with `virtual.`. The `7_temp_light.json` profile has an empty model field, so the catalogue alone cannot establish which targets the app will accept.

A community test delivered commands to two software Matter lights grouped via M3 with internet access. Aqara Studio documents importing Home Assistant lights and supports deployment on a private server. Whether a wall-mounted Dial V1 EU can select such an imported light directly without an Aqara hub remains open. [Community test](https://github.com/absent42/Aqara-LANLink/issues/3#issuecomment-7680952476), [Home Assistant import](https://docs.aqara.com/docs/aqara-studio/device-integration/home-assistant/), [Studio deployment models](https://docs.aqara.com/docs/aqara-studio/overview/introduction/)

## Feasibility status

The recovered references leave open runtime selection of properties and report destinations. A device-specific LAN report with an increasing or decreasing angle, or an explicit direction, still needs independent evidence before selecting a transport. The current Aqara Home configuration has no assigned control target for the planned native-control trial. [Diagnostic plan](../docs/research-handoff.md#read-only-diagnostic-plan), [Issue #2](https://github.com/ergo5/home-assistant-aqara-touchscreen-dial-v1-eu/issues/2)
