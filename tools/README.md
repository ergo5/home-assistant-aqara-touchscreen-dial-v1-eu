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

## Check how the panel labels a control action

Use the same Python and Unicorn versions with a local copy of `bin/sysservice`
from the same verified archive that you are authorized to inspect. This check
only emulates the argument setup and source formatter. It supplies fictional
identifiers, replaces the clock and library routines locally, and stops before
the application handles a target. It makes no device, IPC or network calls.

```sh
python3 tools/check_dial_source.py /path/to/bin/sysservice
```

Expect `Panel source formatter: 4 synthetic cases passed`. A different executable
fails the hash check. [Source attribution and limits](../research/2026-12-13-panel-command-path.md#what-the-source-identifies)

## Compare the two panels' resource dispatchers

Use Python 3.10+ and Unicorn 2.1.4 with an authorized local copy of
`bin/ha_driven` from either [verified archive](../research/2026-12-13-firmware-control-comparison.md#verified-images).
Keep the binaries outside the repository. The check verifies the file hash
and runs two isolated sets of comparisons. The first starts after source
parsing and stops before the chosen handler. The second starts with a
matching non-group subject and stops before any delivery call. It uses
synthetic records, string comparisons and a substitute local identifier.
It needs no device, pairing data or network.

```sh
python3 tools/check_panel_dispatch.py /path/to/dial/bin/ha_driven
python3 tools/check_panel_dispatch.py /path/to/s100/bin/ha_driven
```

Each run should report eight passing dispatch cases and six passing routing
cases. Only `20.5.85` should select `devControl` in the first set.
[Cases and interpretation](../research/2026-12-14-panel-target-routing.md#offline-control)
