# Diagnostic tools

Scoped, read-only helpers used by the research records. None of them contacts the
dial or the owner's network; they operate on a locally extracted firmware image
or on a captured Home Assistant state file supplied by the operator.

| Tool | Purpose | Used by |
| --- | --- | --- |
| `strrefs.py` | Annotate a Thumb disassembly with the `.rodata` strings each `movw`/`movt` pair loads. | [Property service protocol](../research/2026-12-14-property-service-protocol.md) |
| `findrefs.py` | Answer "who references this string" across `.text`, including literal pools. | same |
| `mock_prop.py` | Stand-in `property_service` on the abstract Unix socket, to capture client frames. | same |
| `run_emulated_service.sh` | Run an extracted daemon under `qemu-arm` in a private mount namespace and list the sockets it creates. | same |

Prerequisites: binutils `objdump` built with ARM support, `qemu-arm-static`,
`pyelftools` for `strrefs.py`, and root or a usable mount namespace for
`run_emulated_service.sh`. Expected output is printed to stdout; each record in
`research/` names the exact command line that produced it.

Authorization: these tools only read files you point them at. Any step that
touches the device, the LAN or the vendor cloud is documented in
[the diagnostic plan](../docs/research-handoff.md#read-only-diagnostic-plan) and
needs the owner's explicit approval first.
