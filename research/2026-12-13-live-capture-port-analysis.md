# Offline port attribution and live capture — 2026-12-13

## Scope and safety

The owner asked to continue with offline firmware analysis and bounded, passive captures at the router. Firmware work used the already checksum-verified public OTA image, extracted only under `/tmp`. Captures used the existing router bridge, `tcpdump -p`, a 64-byte snapshot, a host filter and output to `/dev/null`; no capture file was retained. No interface, router, Home Assistant or dial configuration was changed. No service was restarted.

## Offline scan of the full Dial V1 image

The verified `1.2.4_0018` SquashFS was extracted to a temporary directory. A full-filesystem scan checked decimal strings and 16-/32-bit big- and little-endian encodings for the observed ports. The decimal strings `22350` and `22352` do not occur in the image. Raw binary integer matches were widespread and were not sufficient to attribute listeners.

Several checks help distinguish false positives from actual configuration:

- In `bin/ha_master`, instances of `22352` appear as ARM `movw` immediates paired with `movt #56`, constructing addresses inside the `.rodata` section. One such address resolves to a generic resource-name table. This is a pointer halfword, not a TCP port.
- `bin/ha_master` contains HomeKit server state and imports `bind`/`listen`; it is started by `bin/fw_manager.sh`. This is consistent with the previously observed HomeKit-like service, but does not map a particular listening port to the executable.
- `bin/ha_lanbox` identifies itself as “Home Automation LanBox”, contains the `_aqara-setup._tcp.` service string, and has generic TCP `listener_task` code. It also contains strings named `ha_port` and `ev_port`, but the archive contains no values or cross-references mapping them to `22350` or `22352`. `fw_manager.sh` starts `ha_lanbox` alongside `ha_master`. It is a candidate owner for a dynamic listener, not a proven attribution.
- `bin/ha_driven` documents a default UDP LAN port of `6666` and multicast port `10008`; the live multicast flow is consistent with that code, but this does not explain the two TCP listeners.

**Result:** the archived image does not identify which process owns TCP `22350` and `22352`. The next static step would need code-level cross-references in the relevant daemons; no claim of port ownership is made here.

## Passive router capture

Captures were made on the router-side client bridge at different times with `tcpdump -p` (no promiscuous-mode request), maximum 64 bytes per packet, and the test device as the only host filter. Output was packet headers and lengths only; packet payloads were not printed or saved.

Observed background traffic:

- DNS queries to the local resolver recur about every three seconds.
- A fixed-size UDP multicast packet (208-byte payload) to port `10008` recurs about every 30 seconds.
- An external TCP flow on port `11121` recurs with outgoing payloads of 220 and 302 bytes. Its remote service identity is unknown; payload bytes were not captured.

In the capture where the owner reported counterclockwise turns at approximately 19:38, an additional 341-byte outgoing TCP payload appeared at 19:38:02, about two seconds after the reported turn sequence; a 55-byte response followed. This is a **candidate timing correlation**, not a decoded rotary event. The regular 220-/302-byte traffic also continued, and no payload was decoded. A later capture did not reproduce a 341-byte packet; exact timing of the physical actions in that repeat was not confirmed.

These observations do not establish that the dial sends a local rotation event. The 341-byte packet was on an external TCP flow, not a demonstrated LAN event, and it could be unrelated background traffic. The device had no Aqara Home control target assigned during the test, so turning it “in a void” may produce no target-control message. The earlier packet-size correlation must remain a hypothesis.

## Current conclusion and next evidence needed

- The Europe cloud catalogue omits the model; the China catalogue defines the dial but no rotary resource. Cloud API polling/push therefore cannot provide a supported rotation event.
- Firmware resource literals are shared with a knob-less panel and do not prove rotary support.
- TCP `22350`/`22352` remain unattributed; this firmware scan did not identify a listener.
- The only remaining feasibility test is repeatable live observation. A useful test needs an owner-selected, compatible, non-critical Aqara target and an observation point that sees both local and outbound traffic. Without a configured target or confirmed action timestamps, a negative or timing-only result is inconclusive.

The raw capture was not retained. No IP addresses, MAC addresses, credentials or account identifiers are recorded here.
