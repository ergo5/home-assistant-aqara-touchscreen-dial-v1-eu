# DFU dry-run preflight blocked by connectivity — 2026-12-19

## Authorization and scope

The owner explicitly authorized **one** instrumented wrong-checksum DFU dry run:
one flat JSON write to the hidden HomeKit firmware-update characteristic, a
1024-byte random-file download, status notifications and a timestamped HTTP
log. Reflash, reboot and additional firmware-document writes were excluded.

The owner had previously reported that the panel was rebooted after the first
aborted attempt. The effect of that reboot on the inferred DFU busy state is
still unknown.

## Preflight result

No firmware-document write was attempted. The authorized dry run therefore did
not take place.

- Two earlier read-only direct HAP attempts on 2026-12-18 had timed out during
  connection, including one after the owner reported the reboot.
- On 2026-12-19 the known panel endpoint did not answer one bounded ICMP check
  or one bounded TCP connection check on the pairing's current port.
- The checked DHCP lease data and the Proxmox/router neighbour tables contained
  no current entry for the panel. This does not distinguish a powered-off
  panel, a disconnected Wi-Fi session, expired diagnostic data or changed
  addressing. No network configuration was changed and no broad scan was run.
- The temporary HTTP server was not started, no payload was deployed and no
  `put_characteristics` call was made.

The next step is owner-assisted confirmation that the panel is powered and
connected, followed by a fresh read-only HAP connection. The single-write
authorization has not been consumed, but execution should resume only when the
owner confirms the panel is reachable.

## Instrumentation prepared offline

`tools/hap_dfu_dryrun.py` is a dedicated single-attempt runner. It refuses to
write unless all of these checks pass:

1. The payload is the flat form with only the expected fields, a string size of
   `1024`, version `1.2.4_0018`, `main` firmware and exactly 64 zero characters
   as the deliberately wrong checksum.
2. The URL is plain HTTP with path `/dryrun.bin`.
3. A fresh live read returns the same build and DID as the payload.
4. The status notification subscription is confirmed by reading back `ev=1`.
   This extra read is necessary because `aiohomekit` 4.0.1 can return `{}` both
   for a successful subscription and for some unsuccessful paths.

The authorized exchange contains exactly two HAP PUT operations: one `ev=true`
notification subscription to the status characteristic and one flat firmware
JSON document to the URL characteristic. The runner calls the firmware-document
`put_characteristics` exactly once, has no retry, reflash, reboot or unsubscribe
path, and closes the pairing afterwards. Polls and event callbacks carry UTC
timestamps.

An empty URL-write response is ambiguous: it can mean that a transfer started
or that a busy device accepted and ignored the document. The HTTP `access.log`
GET count and status events are the transfer evidence. Zero GETs after `{}` is
not success and must not trigger a retry. `tools/http_serve.py` writes UTC
timestamps, headers, sequential request numbers and `bytes_sent`; that byte
count is what the server wrote, not independent proof that the panel received
every byte.

The subscription and close semantics were checked against the installed
`aiohomekit` 4.0.1 source in the same Home Assistant container intended for the
run. Its IP `get_characteristics` implementation does not accept the documented
`include_events` keyword, so the runner uses a raw read-only HAP GET with
`ev=1` and requires the returned flag to be true or numeric 1. Context7 was unavailable
because of a quota error, so no external library documentation claim is used.

Nine standard-library unit tests passed with a fake pairing: valid payload,
rejected payload variants, exactly one write after confirmed subscription,
numeric `ev=1`, cleanup after a connection timeout, and write blocking for
`ev=false`, a subscription error, a DID mismatch and a live read error.

## Remaining gates

Before any future execution, verify the served file locally: exactly 1024
bytes, random content and a real SHA-256 different from the declared all-zero
checksum. Confirm the HTTP listener address without changing firewall or
network configuration. Abort before the write if notification readback, live
DID/build verification or any payload check fails.
