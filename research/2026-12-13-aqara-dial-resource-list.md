# Aqara official resource lists for `lumi.switch.acn053` — 2026-12-13

## Question

Which device resources does Aqara itself declare for the Touchscreen Dial V1 model, and does any of them carry rotary input? A second model whose rotation behaviour is known, the Smart Knob H1, is used as the control.

## Method

Read-only inspection of the Aqara Developer Platform console, Device Resource page, after the owner registered the account. The catalogue is server-scoped: the Europe server returns no entry for `lumi.switch.acn053`, while the **China Mainland** server lists it as “Touchscreen Dial V1”. Model entries were expanded and their declared resources recorded.

No device was controlled, no resource was written, no push subscription was created, and no home network or Home Assistant resource was contacted. Credentials and tokens are excluded by design.

## Dial V1 (`lumi.switch.acn053`), China Mainland server — 19 resources

| ResourceId | Attribute name | Value type | Transmission |
| --- | --- | --- | --- |
| `0.1.85` | temperature_value | float | Readable/Reportable |
| `0.2.85` | humidity_value | float | Readable/Reportable |
| `0.32.85` | base_temperature | float | Readable/Reportable |
| `1.85.85` | motor_vibration_level | float | Readable/Writable/Reportable |
| `3.100.85` | human_body_status_reporting | uint8_t | Readable/Reportable |
| `4.1.85` | ctrl_ch0_status | uint8_t | Readable/Writable/Reportable |
| `4.2.85` | ctrl_ch1_status | uint8_t | Readable/Writable/Reportable |
| `4.3.85` | ctrl_ch2_status | uint8_t | Readable/Writable/Reportable |
| `4.32.85` | proximity_wake_function | uint8_t | Readable/Writable/Reportable |
| `4.120.85` | screen_cleaning | uint8_t | Readable/Writable/Reportable |
| `8.0.58` | device_position_description | string | Readable/Writable/Reportable |
| `8.0.2014` | device_protect_option | uint8_t | Readable/Writable/Reportable |
| `8.0.2259` | power_on_state | uint8_t | Readable/Writable/Reportable |
| `8.0.2339` | subscription_device_sequence1 | string | Readable/Writable/Reportable |
| `14.50.85` | Approach_wakeup_distance_gear | uint32_t | Readable/Writable/Reportable |
| `14.147.85` | configuration_channel_display | uint32_t | Readable/Writable/Reportable |
| `14.160.85` | base_type1 | uint32_t | Readable/Writable/Reportable |
| `14.172.85` | rotation_sensitivity | uint32_t | Readable/Writable/Reportable |
| `14.175.85` | device_list_style | uint32_t | Readable/Writable/Reportable |

`rotation_sensitivity` is a configuration value: the console describes it as the minimum rotation angle that produces one percent of adjustment, with presets of 1.8°, 3.6°, 7.2° and 10.8°, plus an adaptive setting. It is not an input event.

## Control: Smart Knob H1 (`lumi.switch.rkna01`), same server

The same page declares rotation input for the knob, which is the behaviour this project needs from the dial:

| ResourceId | Attribute name | Value type | Transmission |
| --- | --- | --- | --- |
| `13.2.85` | rotate_cumulate_angle | float | Readable/Reportable |
| `13.3.85` | rotate_current_angle | float | Readable/Reportable |
| `13.5.85` | rotate_current_angle_percent | float | Readable/Reportable |
| `13.6.85` | rotate_cumulate_angle_percent | uint8_t | Readable/Reportable |
| `13.9.85` | press_rotate_cumulate_angle | float | Readable/Reportable |
| `13.10.85` | press_rotate_current_angle | float | Readable/Reportable |
| `13.11.85` | press_rotate_cumulate_time | uint32_t | Readable/Reportable |
| `13.12.85` | press_rotate_curr_angle_per | float | Readable/Reportable |
| `13.13.85` | press_rotate_cumu_angle_per | float | Readable/Reportable |

Signed angle and percentage values, including “current” and “cumulative” variants, are exactly the representation a rotary event needs.

## Interpretation

- Aqara declares **no rotation angle, rotation direction or rotation event resource for `lumi.switch.acn053`**. The model's only rotation entry is a sensitivity setting.
- The control model proves the catalogue expresses rotary input when a product supports it: nine rotary resources are declared for `rkna01` on the same server. This removes the earlier weakness in the comparison, where the absence of a resource for a knob model could have been a catalogue gap.
- These lists also contradict the firmware lead recorded in [offline firmware inspection](../docs/research-handoff.md#offline-firmware-inspection-2026-12-13). The Dial V1 entries are not `0.24.85`/`0.29.85`; the knob's rotation resources live under the `13.x.85` prefix. The shared occurrences of `0.24.85`/`0.29.85` in both images, and the absence of `13.x.85`-style rotary resources from the dial's own model definition, support the conclusion that the dial does not report rotation through the AIOT resource model.
- The `14.172.85` sensitivity entry matches Aqara LANLink's shipped Dial V1 mapping, so the vendor definition and the community catalogue agree.
- The Europe server omitting the model, together with the China server defining it without rotary resources, closes the Aqara cloud API route for rotation on the owner's account.

## Firmware cross-check against the identifier family (2026-12-13)

The catalogues give the exact resource names Aqara uses for rotary input, so the archived images could be re-examined against the right identifiers instead of the earlier guesses. The same verified Dial V1 image and the non-dial Panel Switch S100 image were compared offline.

| Literal | Dial V1 `bin/ha_master` | Panel S100 `bin/ha_master` | Dial V1 `bin/aqgui` | Panel S100 `bin/aqgui` |
| --- | ---: | ---: | ---: | ---: |
| `13.2.85` | 1 | 1 | 1 | 1 |
| `13.3.85` | 2 | 2 | 1 | 1 |
| `13.5.85` | 1 | 1 | 1 | 1 |
| `13.6.85` | 1 | 1 | 0 | 0 |
| `13.9.85` | 1 | 1 | 0 | 0 |
| `13.10.85` | 1 | 1 | 0 | 0 |
| `13.11.85` | 1 | 1 | 0 | 0 |
| `13.12.85` | 1 | 1 | 0 | 0 |
| `13.13.85` | 1 | 1 | 0 | 0 |
| `rotation_sensitivity` | 0 | 0 | 0 | 0 |
| `14.172.85` | 0 | 0 | 0 | 0 |

Occurrences in `bin/aqgui` are not isolated: they sit inside generic resource-name runs alongside unrelated identifiers such as `8.0.2045`, `14.25.85`, `sensorId`, `modelSupport` and `speedSupport`, and the surrounding offsets are structurally the same in both images. Every one of these identifiers therefore appears in a panel product that has no knob, which excludes them from being Dial V1 feature evidence.

## Consequences

- Do not implement a cloud or LANLink polling path expecting rotation; there is no declared resource to read or subscribe to.
- The rotation literals checked in the firmware also occur in the knob-less image. These dictionary entries cannot establish a Dial V1 report. A [separate trace of the panel interface](2026-12-13-firmware-lan-trace.md#signed-input-in-the-panel-interface) shows an internal signed step whose external delivery remains unverified.
- The vendor defines no rotary resource for `lumi.switch.acn053` and its model list is otherwise complete and consistent with LANLink's shipped mapping. A local rotation interface would therefore be undeclared, not merely undocumented by Aqara's catalogue.
- The only remaining way to establish feasibility is direct observation of the running device: identify what the two unexplained TCP listeners carry, and record whether a physical turn produces any local message at all.

## Limits

The console lists published model definitions, not traffic captured from the owner's unit. A device could in principle send an undeclared identifier, so this is strong evidence against an intended rotation interface rather than a proof of impossibility. The catalogues were read from the China Mainland server; the Europe server had no entry for either model.
