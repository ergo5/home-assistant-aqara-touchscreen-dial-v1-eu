# Live HomeKit build check and DFU dry-run execution — 2026-12-25

## Summary

After the owner confirmed that the panel was back on the network, two pending
items from [ROADMAP.md](../ROADMAP.md) were executed against the existing
HomeKit pairing:

1. **Read-only live HomeKit build and status read:** succeeded. The panel
   reported `1.2.4_0018`, a valid `lumi1.*` DID, and DFU status `-1`.
2. **Authorized single-attempt wrong-checksum DFU dry run:** executed once with
   `tools/hap_dfu_dryrun.py` (`--seconds 60`) and `tools/http_serve.py`. The
   URL characteristic write returned `{}` with notification subscription
   confirmed (`ev=1`), **zero HTTP GET requests** reached the local server, and
   no `3016` or other status event arrived.

## Pre-execution checks

- `python -m unittest tests/test_hap_dfu_dryrun.py` passed locally (`9` tests).
- A standalone read-only `aiohomekit` check inside the Home Assistant container
  connected to the existing pairing and read:
  - `(1, 1114123)` (status): `{'value': -1}`
  - `(1, 1114126)` (build): `{'value': '1.2.4_0018'}`
  - `(1, 1179651)` (DID): present with expected `lumi1.*` prefix
- On the LAN HTTP server host, a 1024-byte random `dryrun.bin` was generated and
  verified locally (`1024` bytes, SHA-256 `77c496d4ef150419f31117c1d68e74763f57020370d76bc795554bb2b90706cf`,
  distinct from the payload's 64-zero checksum).
- `tools/http_serve.py` was bound to the LAN server address on port `8899` and
  confirmed listening before the dry-run script started.

## Observed dry-run sequence (UTC)

1. `08:34:39.578`: `http_serve.py` ready on `<lan-server>:8899`.
2. `08:34:58.765`: `hap_dfu_dryrun.py` validated the flat payload shape (`fileSize="1024"`,
   `firmwareVersion="1.2.4_0018"`, `firmwareType="main"`, 64-zero checksum,
   plain HTTP `/dryrun.bin` URL).
3. `08:35:02.625`: Live preflight read confirmed build `1.2.4_0018`, matching
   DID, and `status={'value': -1}`.
4. `08:35:03.222`: Status notification subscription confirmed by raw HAP readback
   (`ev=1`).
5. `08:35:03.222`–`08:35:03.240`: Single `put_characteristics` write to
   `(1, 1114124)` returned `{}`.
6. `08:35:33.743`: First poll timeout (`AccessoryDisconnectedError: Timeout while waiting for response`).
7. `08:35:44.246`: Reconnect timeout (`AccessoryDisconnectedError: Timeout while waiting for connection to device`).
8. `08:35:47.453`–`08:37:02.518`: Subsequent 0.5 s polls recovered and
   consistently returned `status={'value': -1}`.
9. `08:37:02.519`: Observation ended and pairing closed. No retry or second
   write was attempted.

## Interpretation and open questions

- **HTTP `access.log` recorded 0 GET requests** during the entire window. Per
  [the preflight record](2026-12-19-dfu-dryrun-preflight.md), an empty `{}`
  write response followed by zero GETs is not a successful transfer.
- **Unresolved cause (hypothesis):** Unlike the 2026-12-14 test where a LAN
  transfer started, this attempt produced a ~44 s HAP disconnect/recovery gap
  after the `{}` write without any HTTP fetch or status event. Possible causes
  include residual DFU state handling, an internal curl/fetch failure before
  connecting, or LAN reachability between the panel and the `<lan-server>:8899`
  listener; none of these was isolated in this single-attempt run.
- All temporary server files, payloads, and logs were removed from the hosts
  after reading the logs.
