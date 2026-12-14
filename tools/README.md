# Diagnostic tools

Scoped helpers used by the research records. The firmware helpers are read-only
and do not contact the dial; `hap_dfu.py` and `http_serve.py` do, once the operator
runs them, and they are the only tools here that can change device state.

| Tool | Purpose | Used by |
| --- | --- | --- |
| `strrefs.py` | Annotate a Thumb disassembly with the `.rodata` strings each `movw`/`movt` pair loads. | [Property service protocol](../research/2026-12-14-property-service-protocol.md) |
| `findrefs.py` | Answer "who references this string" across `.text`, including literal pools. | same |
| `mock_prop.py` | Stand-in `property_service` on the abstract Unix socket, to capture client frames. | same |
| `run_emulated_service.sh` | Run an extracted daemon under `qemu-arm` in a private mount namespace and list the sockets it creates. | same |
| `hap_dfu.py` | Talk HAP to the dial from inside the Home Assistant container with the pairing HA already holds: read the hidden software fields, write a firmware document, poll the status. | [Hidden services](../research/2026-12-14-homekit-hidden-services.md) |
| `http_serve.py` | Fixed-address plain HTTP server with request and header logging, for the fetch the dial makes. | same |

Prerequisites: binutils `objdump` built with ARM support, `qemu-arm-static`,
`pyelftools` for `strrefs.py`, and root or a usable mount namespace for
`run_emulated_service.sh`. `hap_dfu.py` runs inside the Home Assistant container
and needs the installed `aiohomekit`; it also depends on the entry title in the
script matching the owner's config entry. Expected output is printed to stdout and
each record in `research/` names the exact command line that produced it.

Authorization: these tools only read files you point them at. Any step that
touches the device, the LAN or the vendor cloud is documented in
[the diagnostic plan](../docs/research-handoff.md#read-only-diagnostic-plan) and
needs the owner's explicit approval first.
