# Diagnostic tools

## Reproduce the Dial V1 UI arithmetic check

Use Python 3.10+ and Unicorn 2.1.4 with a local copy of `bin/aqgui` from the
[verified Dial V1 EU archive](../research/2026-12-13-firmware-lan-trace.md#image-and-method)
that you are authorized to inspect. Keep the executable outside the repository.
The check reads this file locally and verifies its SHA-256 before emulating
isolated arithmetic and comparisons. It skips application calls and requires
no panel, hub, credentials or LAN access.

With the dependency already installed, run the following from the repository root.

```sh
python3 tools/check_dial_ui.py /path/to/bin/aqgui
```

The expected output for `lumi.switch.acn053` build `1.2.4_0018` is

```text
Settings index: 70 cases passed
Brightness: 700 cases passed
Colour temperature: 1407 cases passed
```

The input ranges are synthetic. Each case checks the computed value and the
equality flag before the branch that skips an unchanged result.
[Interpretation and limits](../research/2026-12-13-firmware-lan-trace.md#how-the-light-screen-uses-a-turn)
