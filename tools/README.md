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
Keep the binaries outside the repository. The tool verifies the file hash
and runs four isolated sets of comparisons with synthetic inputs. It uses
substitutes for string comparisons and the local identifier getter.
It needs no device, pairing data or network.

```sh
python3 tools/check_panel_dispatch.py /path/to/dial/bin/ha_driven
python3 tools/check_panel_dispatch.py /path/to/s100/bin/ha_driven
```

Each build should pass 23 cases. No test calls a delivery handler or changes
a configuration file.

| Comparison | Cases | Scope |
| --- | ---: | --- |
| Resource dispatch | 8 | Starts after source parsing. Only `20.5.85` selects `devControl` in this set. |
| Configuration | 4 | Assumes an existing record and checks when a matching time skips an add. |
| Target routing | 6 | Assumes a matching non-group subject and stops before delivery. |
| LAN names | 5 | Compares two recognized labels and three controls. No packets are constructed. |

[Resource and routing cases](../research/2026-12-14-panel-target-routing.md#offline-control) · [Configuration and LAN name cases](../research/2026-12-14-panel-configuration.md#offline-controls)

## Check resource updates and switch clicks

Use Python 3.10+ and Unicorn 2.1.4 with the verified executables from the archives above. Each command checks the input's SHA-256 before emulating selected instructions locally.

```sh
python3 tools/check_resource_space.py /path/to/dial/bin/ha_driven
python3 tools/check_resource_space.py /path/to/s100/bin/ha_driven
python3 tools/check_click_resources.py /path/to/dial/bin/sysservice
```

The first two runs each check 22 cases, from a synthetic resource update through the DeviceControl recipient filter. The third checks the IDs and integer values prepared by the Dial's switch-click handler in 28 cases. These checks stop before delivery. [Results and limits](../research/2026-12-14-resource-space.md#offline-checks)
