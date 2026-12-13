# Offline trace of Dial V1 rotation resources

**Result, 2026-12-13.** The archived `lumi.switch.acn053` firmware `1.2.4_0018` constructs generic accumulated-angle characteristics for `0.24.85` and `0.29.85`. The trace did not establish a model-specific path from the wall dial's own rotation to a LAN report carrying either ID. The full build installed on the observed unit remains unconfirmed. [Pinned OTA image](https://github.com/absent42/Aqara-Firmware-Archive/blob/5b20215448a7a27270c17bd9a70cf249ebc0f172/Touchscreen%20Dial%20V1/lumi.switch.acn053/1.2.4_0018/20260916102843_lumi.switch.acn053_AIOT_V1.2.4_0018_20260909_2beb30.bin)

## Image and method

- Verified the archived Git LFS object at revision `5b20215448a7a27270c17bd9a70cf249ebc0f172`. It is `23070824` bytes and has SHA-256 `9ae8a299a796651c95a77fffb9965f0f896cb9f8a46c0679bda8634d460d1c39`.
- Read selected files from the SquashFS 4.0 image at byte offset `2489448` with `20046442` bytes used. The inspected executables are 32-bit ARM ELF images. Resolved Thumb references to the resource and characteristic names with Capstone 5.0.6 and pyelftools 0.32. Checked the paired references in disassembly by following the destination object across the calls.
- Searched `bin/ha_master`, `bin/aqgui`, `bin/ha_driven`, and 162 selected JSON and configuration files under `etc/prop-model`, `etc/mha_master_conf`, and `usr/share/aqgui/device_json`. The catalogue search includes the model-to-PID and type-to-model lookup files. This is static analysis of an archive. Hardware observations and packet contents are outside its scope.

## Observations

In `ha_master`, the ID and name pointers are supplied while building the same property object. The addresses below are ELF virtual addresses of the Thumb instructions that finish loading the respective pointers.

| Resource ID | Characteristic name | ID / name pointer loads |
| --- | --- | --- |
| `0.24.85` | `char_RemoteSwitchRotateSumAnglePercent` | `0x17eee6` / `0x17ef02` |
| `0.24.85` | `char_SwitchRotateCumulatePercent` | `0x1b478e` / `0x1b47aa` |
| `0.29.85` | `char_RemoteSwitchPressRotateSumAnglePercent` | `0x17e912` / `0x17e92e` |

A second construction block pairs the remote-switch names with the same IDs at `0x16d9e0` / `0x16d9fa` and `0x16dbb6` / `0x16dbd0`. These references establish the property mappings in this image. The inspected blocks construct descriptors and provide no model-specific LAN send evidence. AqaraGateway maps the same IDs to `rotate_angle` in a shared model definition. [AqaraGateway mapping](https://github.com/niceboygithub/AqaraGateway/blob/2b69a6239e11cfb9c085b0252e05d56f718d1b25/custom_components/aqara_gateway/core/utils.py#L995-L1015)

The GUI data has a separate path. In `bin/aqgui`, the knob callback region references `__knobEventCb`, `ui_data`, and the curtain widget. Neither `aqgui` nor `ha_driven` contains either ID as a null-terminated literal. The exact model occurs as a GUI alias in `device_json/12_switch_2c.json` under `supportOthers`. The alias has `modelId` and `name` fields. The two IDs occur together in the separate `69_vrf_point_t1.json` catalogue. None of the searched catalogue files contains the exact dial model and either ID together.

## Feasibility status

The recovered references leave open runtime selection of properties and report destinations. A device-specific LAN report with an increasing or decreasing angle, or an explicit direction, still needs independent evidence before selecting a transport. The current Aqara Home configuration has no assigned control target for the planned native-control trial. [Diagnostic plan](../docs/research-handoff.md#read-only-diagnostic-plan), [Issue #2](https://github.com/ergo5/home-assistant-aqara-touchscreen-dial-v1-eu/issues/2)
