# Diagnostic tools

Scoped helpers used by the research records. The offline firmware helpers only
read local files and do not contact the dial. `hap_dfu.py` can write a firmware
document to the panel, and `http_serve.py` opens a LAN server for the panel's
fetch; those are the only tools here that can participate in a device-state
change.

| Tool | Purpose | Used by |
| --- | --- | --- |
| `strrefs.py` | Annotate a Thumb disassembly with the `.rodata` strings each `movw`/`movt` pair loads. | [Property service protocol](../research/2026-12-14-property-service-protocol.md) |
| `findrefs.py` | Answer "who references this string" across `.text`, including literal pools. | same |
| `mock_prop.py` | Stand-in `property_service` on the abstract Unix socket, to capture client frames. | same |
| `run_emulated_service.sh` | Run an extracted daemon under `qemu-arm` in a private mount namespace and list the sockets it creates. | same |
| `hap_dfu.py` | Talk HAP to the dial from inside the Home Assistant container with the pairing HA already holds: read the hidden software fields, write a firmware document, poll the status. | [Hidden services](../research/2026-12-14-homekit-hidden-services.md) |
| `hap_dfu_dryrun.py` | Strictly gated single-attempt wrong-checksum runner with live DID/build checks and notification readback; no retry or reflash path. | [Dry-run preflight](../research/2026-12-19-dfu-dryrun-preflight.md) |
| `http_serve.py` | Fixed-address plain HTTP server with UTC timestamps, request numbers and header logging, for the fetch the dial makes. | same |

Prerequisites for the reverse-engineering helpers are binutils `objdump` built
with ARM support, `qemu-arm-static`, `pyelftools` for `strrefs.py`, and root or
a usable mount namespace for `run_emulated_service.sh`. `hap_dfu.py` runs inside
the Home Assistant container and needs the installed `aiohomekit`; set
`AQARA_HAP_TITLE` to the owner's config-entry title instead of storing it in the
repository. `http_serve.py` takes the explicit bind address as its first argument
and an optional port as its second. Expected output is printed to stdout and
each record in `research/` names the exact command line that produced it.

Authorization: any step that touches the device, the LAN or the vendor cloud is
documented in [the diagnostic plan](../docs/research-handoff.md#read-only-diagnostic-plan)
and needs the owner's explicit approval first. Reading a local firmware file is
not authorization to copy that file into the repository.

### Single wrong-checksum dry run

Use `hap_dfu_dryrun.py` only after separate, explicit authorization for one DFU
write. It requires the flat payload JSON and a log path, validates a fresh live
DID/build read and refuses to write until the status subscription reads back
`ev=1`:

```sh
AQARA_HAP_TITLE='<config-entry-title>' python3 tools/hap_dfu_dryrun.py \
  /private/path/payload.json /config/tmp/dryrun.log --seconds 120
```

The authorized exchange has two HAP PUTs: the status subscription and one
firmware document. An empty response to the latter is ambiguous; the HTTP GET
count and status events are the transfer evidence, and zero GETs must not cause
a retry. The server also logs `bytes_sent`, which does not independently prove
receipt by the panel.

The payload, DID and bind address stay outside the repository. The runner has
no retry, reflash, reboot or unsubscribe path. See the [2026-12-19 preflight](../research/2026-12-19-dfu-dryrun-preflight.md)
for the full gate list and the connectivity result that stopped that attempt
before any write.

## Offline synthetic checks

The five `check_*.py` tools emulate selected instructions from hash-verified
firmware executables with synthetic inputs and stubs. They stop before IPC,
message construction or network delivery. They are not producer, transport,
Home Assistant or hardware tests. Keep proprietary executables outside the
repository.

Use Python 3.10+ and `unicorn==2.1.4`. One exact provisioning option is:

```sh
python3 -m venv /tmp/opencode/aqara-dial-tests
/tmp/opencode/aqara-dial-tests/bin/pip install 'unicorn==2.1.4'
```

Use `/tmp/opencode/aqara-dial-tests/bin/python` in place of `python3` below, or
install the same version in another isolated environment.

### Reproduce the Dial V1 UI arithmetic check

Use a local copy of `bin/aqgui` from the
[verified Dial V1 EU archive](../research/2026-12-13-firmware-lan-trace.md#image-and-method)
that you are authorized to inspect. The check verifies its SHA-256 before
emulating isolated arithmetic and comparisons. It skips application calls and
requires no panel, hub, credentials or LAN access.

```sh
python3 tools/check_dial_ui.py /path/to/bin/aqgui
```

The expected output for `lumi.switch.acn053` build `1.2.4_0018` is:

```text
Settings index: 70 cases passed
Brightness: 700 cases passed
Colour temperature: 1407 cases passed
```

The input ranges are synthetic. Each case checks the computed value and the
equality flag before the branch that skips an unchanged result.
[Interpretation and limits](../research/2026-12-13-firmware-lan-trace.md#how-the-light-screen-uses-a-turn)

### Check how the panel labels a control action

Use a local copy of `bin/sysservice` from the same verified archive. This check
only emulates the argument setup and source formatter. It supplies fictional
identifiers, replaces the clock and library routines locally, and stops before
the application handles a target.

```sh
python3 tools/check_dial_source.py /path/to/bin/sysservice
```

Expect `Panel source formatter: 4 synthetic cases passed`. A different executable
fails the hash check. [Source attribution and limits](../research/2026-12-13-panel-command-path.md#what-the-source-identifies)

### Compare the two panels' resource dispatchers

Use a local copy of `bin/ha_driven` from either
[verified archive](../research/2026-12-13-firmware-control-comparison.md#verified-images).
The tool verifies the file hash and runs four isolated sets of comparisons with
synthetic inputs. It uses substitutes for string comparisons and the local
identifier getter.

```sh
python3 tools/check_panel_dispatch.py /path/to/dial/bin/ha_driven
python3 tools/check_panel_dispatch.py /path/to/s100/bin/ha_driven
```

Each build should pass 23 cases. No test calls a delivery handler or changes a
configuration file.

| Comparison | Cases | Scope |
| --- | ---: | --- |
| Resource dispatch | 8 | Starts after source parsing. Only `20.5.85` selects `devControl` in this set. |
| Configuration | 4 | Assumes an existing record and checks when a matching time skips an add. |
| Target routing | 6 | Assumes a matching non-group subject and stops before delivery. |
| LAN names | 5 | Compares two recognized labels and three controls. No packets are constructed. |

[Resource and routing cases](../research/2026-12-14-panel-target-routing.md#offline-control) · [Configuration and LAN name cases](../research/2026-12-14-panel-configuration.md#offline-controls)

### Check resource updates and switch clicks

Use the verified executables from the archives above. Each command checks the
input's SHA-256 before emulating selected instructions locally.

```sh
python3 tools/check_resource_space.py /path/to/dial/bin/ha_driven
python3 tools/check_resource_space.py /path/to/s100/bin/ha_driven
python3 tools/check_click_resources.py /path/to/dial/bin/sysservice
```

The first two runs each check 22 cases, from a synthetic resource update through
the DeviceControl recipient filter. They stop at recipient-selection or
send-preparation branches and do not demonstrate subscriber delivery. The third
checks the IDs and integer values prepared by the Dial's switch-click handler in
28 cases. [Results and limits](../research/2026-12-14-resource-space.md#offline-checks)

Across all seven invocations, the suite covers **2,299 synthetic checks**.
