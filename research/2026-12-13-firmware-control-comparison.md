# Firmware control comparison — 2026-12-13

## Question

Are the Dial V1 firmware strings `0.24.85` and `0.29.85` evidence of a Dial V1-specific rotation implementation, or are they present in Aqara code shared with other panel models?

## Source and method

Used archive revision [`5b20215448a7a27270c17bd9a70cf249ebc0f172`](https://github.com/absent42/Aqara-Firmware-Archive/tree/5b20215448a7a27270c17bd9a70cf249ebc0f172). Downloaded the two available LFS images and verified file size and MD5 against each `release.json`, plus SHA-256 against its LFS pointer. Located the SquashFS filesystem in each image, extracted `bin/ha_master`, and searched its byte strings. No image was flashed or sent to a device.

The planned known-rotary control, Smart Knob H1 (`lumi.switch.rkna01`), is not available as a binary in this archive revision. Its model and release metadata list versions `0.0.0_1420` (KR/US) and `0.0.0_1530` (CN), but the corresponding firmware files are absent. A different panel model is used as a limited control instead.

## Verified images

| Model | Firmware | Size | MD5 | SHA-256 |
| --- | --- | ---: | --- | --- |
| Touchscreen Dial V1 (`lumi.switch.acn053`) | `1.2.4_0018`, EU | `23070824` | `d4d99709d7cb2ef7fd8fad89c52beb30` | `9ae8a299a796651c95a77fffb9965f0f896cb9f8a46c0679bda8634d460d1c39` |
| Panel Switch S100 (`lumi.switch.acn066`) | `1.2.0_0005`, EU among listed regions | `26695784` | `4ddf4b1b12324ae2f8a4ded04d497a80` | `99744038c09029ea28ac37cef9cd3308512517f8e206704b0d45c83b928df1e1` |

## Results

- Both images contain SquashFS and `bin/ha_master`.
- In both `ha_master` binaries, `0.24.85` and `0.29.85` occur exactly once in a null-terminated resource/character-name table. Nearby entries include `char_RemoteSwitchRotateCurAnglePercent`, `char_RemoteSwitchRotateSumAnglePercent`, and names for pressed-rotation angles.
- The decimal strings `22350` and `22352`, and the strings `rotate_angle`, `RotationAngle`, `RotationDirection` and `RotationEvent`, were not found in either extracted `ha_master`.

## Interpretation and limits

Finding the same rotation-related resource strings in a different Aqara panel model supports the explanation that they belong to a shared AIOT resource dictionary or common daemon code, not a feature wired specifically for the Dial V1. This does **not** show whether the non-dial S100 itself supports rotation, nor whether the Dial V1 reports these resources. The Smart Knob H1 binary—the useful known-rotary control—was unavailable, and no checked per-model configuration ties either ID to `acn053`.

Therefore the firmware evidence remains a lead, not proof of local rotation support. The roles of TCP ports `22350` and `22352` also remain unidentified.

## Sources

- [Dial V1 release record](https://github.com/absent42/Aqara-Firmware-Archive/blob/5b20215448a7a27270c17bd9a70cf249ebc0f172/Touchscreen%20Dial%20V1/lumi.switch.acn053/1.2.4_0018/release.json)
- [Dial V1 firmware LFS pointer](https://github.com/absent42/Aqara-Firmware-Archive/blob/5b20215448a7a27270c17bd9a70cf249ebc0f172/Touchscreen%20Dial%20V1/lumi.switch.acn053/1.2.4_0018/20260916102843_lumi.switch.acn053_AIOT_V1.2.4_0018_20260909_2beb30.bin)
- [Panel Switch S100 release record](https://github.com/absent42/Aqara-Firmware-Archive/blob/5b20215448a7a27270c17bd9a70cf249ebc0f172/Panel%20Switch%20S100/lumi.switch.acn066/1.2.0_0005/release.json)
- [Panel Switch S100 firmware LFS pointer](https://github.com/absent42/Aqara-Firmware-Archive/blob/5b20215448a7a27270c17bd9a70cf249ebc0f172/Panel%20Switch%20S100/lumi.switch.acn066/1.2.0_0005/20260922201119_lumi.switch.acn066_AIOT_V1.2.0_0005.0017_20260922_497a80.bin)
- [Smart Knob H1 model record](https://github.com/absent42/Aqara-Firmware-Archive/blob/5b20215448a7a27270c17bd9a70cf249ebc0f172/Smart%20Knob%20H1%20(With%20Neutral)/lumi.switch.rkna01/model.json)
