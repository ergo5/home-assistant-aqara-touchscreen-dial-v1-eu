# Hidden HomeKit services on the installed unit — 2026-12-14

## Scope and method

Read-only inspection of the accessory database Home Assistant already stores for
the owner's dial, at `<config>/.storage/homekit_controller-entity-map`. The file
was queried with `jq` through the hypervisor guest agent. No Home Assistant
entity, device or configuration was changed. Pairing material is not reproduced
here, only the derived identifiers.

The record was extended the same evening by the [live write test](#first-live-write-test-2026-12-14),
which did contact the device: reads first, then four writes to the control point,
over a separate HAP connection opened with the pairing Home Assistant already
holds. Everything up to that section is static or stored-database material.

This is a different evidence class from the earlier HomeKit observations. The
device page in Home Assistant shows the entities the integration maps. The stored
database holds everything the accessory published, including services marked
Hidden, which Home Assistant deliberately skips.

## Result that matters for this project

**The accessory publishes no rotary characteristic of any kind.**

Every one of the 17 published services is now accounted for:

| IID | Service | Content |
| --- | --- | --- |
| 1 | Accessory Information | Identify, Manufacturer (`Aqara`), Model (`XNMB11LM`), Name, Serial Number, Firmware Revision (`1.2.4`), Hardware Revision (`1.0`), two vendor fields |
| 2 | Protocol Information | Version |
| 4 | Wi-Fi Transport | Current Transport, Wi-Fi Capabilities, and the standard Wi-Fi control point |
| 5 | Accessory Runtime Information | Ping |
| 17 | Aqara custom `9715BF53-AB63-4449-8DC7-2785D617390A` | vendor software and platform fields |
| 18 | Aqara custom `F49132D1-12DF-4119-87D3-A93E8D68531E` | vendor account-binding fields |
| 19, 20 | Switch | Name, On, a vendor `Switch Index` |
| 22–27 | Programmable Switch | Name, Programmable Switch Event, Service Label Index |
| 28 | Service Label | Service Label Namespace |
| 29 | Temperature Sensor | Name, Current Temperature |
| 30 | Humidity Sensor | Name, Current Relative Humidity |

Home Assistant renders two switches, six programmable switches, temperature and
humidity. That is exactly the mapped subset. Services 17 and 18 are flagged Hidden
on every characteristic and were therefore previously unknown; they carry software
version, IoT-platform selection, account-binding and scene-execution fields, and no
input that could represent a turn of the dial.

Consequences:

- The earlier statement "Home Assistant shows no rotary entity" was about the
  mapped subset. It is now settled against the complete published list: the
  HomeKit transport does not carry dial rotation, hidden or otherwise. **HomeKit
  over IP is closed as a source of rotary events.**
- The button model is confirmed at six Programmable Switch services, which matches
  the six endpoints in the vendor resource list and in Aqara LANLink.
- No occupancy, proximity or screen characteristic is bridged into HomeKit either,
  although the vendor resource list defines those for the model. So HomeKit is a
  deliberately reduced view of the device, and the absence of rotation is a product
  decision rather than a mapping gap.

## Installed build matches the analysed image's version string

After the owner updated the unit, the Aqara app showed the installed build as
**`1.2.4_0018`**, the image analysed offline. A direct live read on 2026-12-14
also returned `Software Number` as **`1.2.4_0018`**, so the stored
`1.2.0_0006.0021` was a stale cache rather than the installed version. The
HomeKit `Firmware Revision` value `1.2.4` does not identify a build on its own.
The running binary was not checksum-verified against the archive.

On 2026-12-18 the stored accessory record still held the old value. A new direct
connection timed out before any characteristic read, so it did not provide a
fresh build observation. See the [build-view recheck](2026-12-18-serial-post-init-recheck.md#homekit-build-view-check).

## The hidden services in full

The owner has released this material for open publication; it is no longer held
under embargo. Service and characteristic instance IDs below are the physical
IIDs (`service * 4096 + index`). Values marked "live" were read from the device
on 2026-12-14; the rest come from the stored database.

Service 17, `9715BF53-AB63-4449-8DC7-2785D617390A`:

| IID | Characteristic | Format | Permissions | Observed |
| --- | --- | --- | --- | --- |
| 1114123 | Software New Status | int (−65535…65535) | read, notify, hidden | `-2` in the stored record, `-1` read live |
| 1114124 | Software New URL | string | **write**, hidden | write-only, empty |
| 1114125 | Software New Checksum | string | **write**, hidden | write-only, unset |
| 1114126 | Software Number | string | read, hidden | `1.2.0_0006.0021` stored, **`1.2.4_0018` live** |
| 1114127 | Software Behavior | string | read, hidden | `lumi.switch.acn053` |
| 1114128 | Selected IoT Platform | uint8 (0…4) | read, hidden | `1` |
| 1114129 | Run Scene | string | **write**, hidden | unset |

Service 18, `F49132D1-12DF-4119-87D3-A93E8D68531E`:

| IID | Characteristic | Format | Permissions | Observed |
| --- | --- | --- | --- | --- |
| 1179650 | Country Domain | string | read, **write**, hidden | empty |
| 1179651 | Lumi Did | string | read, hidden | `lumi1.<redacted>` (read live) |
| 1179652 | Lumi Bindkey | string | **write**, hidden | unset |
| 1179653 | Lumi Bindstate | bool | read, hidden | `true` |
| 1179654 | Selected Lumi Bindtype | uint8 (0…5) | read, hidden | `1` |

`Run Scene` executes a scene reference on the panel, `Lumi Bindkey` plus the
readable `Lumi Did` are the account-binding pair, and `Country Domain` takes a
region string. Those three are ordinary vendor plumbing. The interesting part is
`Software New URL` with `Software New Checksum` behind it: a firmware-install
control point that the accessory accepts from **any paired HomeKit controller**,
including a pairing the owner already holds.

## What the device does with a write to it

The setter does not take a URL string. It parses a JSON document and rejects
anything without the expected keys with vendor code `3007`. Two parser shapes
exist in the image: a flat document with `did`, `filePath`, `fileSize`,
`firmwareMD5`, `firmwareType` and `firmwareVersion` at top level (entry `0x2b4618`
and its twin `0x2b468c`), and the cloud envelope the app relays, an `sDev` array
with one `did` per device and a `firmware` array per device (entry `0x2b4700` and
twin `0x2b4744`). Both funnel into the same core (`0x2b4418` flat, `0x2b4194` per
sDev entry → `0x2b4788`), which extracts the fields, compares versions and calls
the start routine `0x2b4d40`. Which shape a given write reaches is not settled:
an `sDev` document was answered with `3007`, which a flat-only parser would also
return.

The flat form, which is the one a direct write can actually use:

```json
{"did":"<Lumi Did>","filePath":"http://host/path/file.bin",
 "fileSize":"<bytes as decimal string>",
 "firmwareMD5":"<32 or 64 hex>","firmwareVersion":"1.2.4_0018"}
```

`firmwareType` is optional and defaults to `"main"` (`0x2c76d8`); only `main`
reaches the burn, and only a non-null type skips the `access()` probe on the
staged path (`0x2b4d56`). `firmwareVersion` must carry all four components: the
setter parses it as `%u.%u.%u_%u`, parses the running firmware the same way minus
the build, and rejects a lower version or build with vendor code `3001`
(`0x2b4518`–`0x2b45c6`). Sending `1.2.4` alone therefore counts as build `0` and
is refused against an installed `0018`.

The sDev form (log format at `0x47ffa8`:
`did=…; type=…; md5=…; ver=…; type=…; size=…; url=…`) is the app's, and it reads
the same fields one level deeper plus `firmwareCRC32` as the size:

```json
{"sDev":[{"did":"<Lumi Did>","firmware":[{
  "filePath":"http://host/path","firmwareCRC32":"<size>",
  "firmwareMd5":"<32 or 64 hex>","firmwareType":"main",
  "firmwareVersion":"1.2.4_0018"}]}]}
```

The first live test showed the flat form is accepted and starts the transfer while
this sDev envelope is rejected with HAP `-70410` (vendor `3007`), so the exact
key names and types of the sDev parser are still open; see
[the live test](#first-live-write-test-2026-12-14) below.

`did` must equal `persist.sys.did`, otherwise the entry is rejected before any
transfer (`0x2c7e74`). The fetch task (`0x2c7b04`) builds the staged path
`<dfu_path>/<did>_dfu.bin` (`/data/dfu` by default), sends `Host`,
`Connection: keep-alive`, `User-Agent: Aqara Hub/1.0.0`, with a 180 s timeout and
three retries, and calls `dfu_pre.sh` through `system()` **before** the first byte
arrives (`0x2c8136`, wrapper `0x329ac`).

Two transport details matter for an attacker model:

- The scheme is compared against `"https"` (`0x2c7c2c`) but only selects the socket
  type: TLS via `bufferevent_openssl_socket_new` (`0x2c7c96`) or plain via
  `bufferevent_socket_new` (`0x2c7ec8`). **Plain HTTP is accepted.**
- On the TLS branch an `SSL_CTX` and `SSL` are created (`0x2c7c64`, `0x2c7c72`) and
  SNI is set, but neither `SSL_CTX_set_verify` nor
  `SSL_CTX_load_verify_locations` is called, so the certificate is not validated.
  HTTPS is encrypted but unauthenticated.

Responses must be HTTP `200`; a `Content-Length` header is used only when the
payload supplied no length, and body chunks are written with `fwrite`. On success
the stream is flushed and closed and the file is `chmod`ed to `0744` (`0x2c6e3a`).
`dfu_post.sh` is invoked from the evhttp error callback for the event types
`0x0a`–`0x0c` (`0x2c6f36`).

`dfu_pre.sh` and `dfu_post.sh` do not exist on the shipped rootfs; each invocation
therefore returns `127` from the shell and has no observable effect.

## The checksum field is the only gate

`0x2c6fc8` hashes the staged file and compares the result with the string supplied
in the write:

- the algorithm is selected by the supplied string's length — 64 hex characters
  select SHA-256 (`0x2c698c`, file streamed through `SHA256_Update`), anything else
  selects MD5 (`0x34234`), even though every log line and field name says md5;
- the comparison is `strcasecmp` (`0x2c713c`), so case does not matter;
- equal → status `9`, not equal → status `8`. A string shorter than two characters
  is trivially rejected.

The status field is what decides whether anything is written to NAND. The event
handler (`0x2b504c`) dispatches by status:

| Status | Meaning in the code | Action |
| --- | --- | --- |
| 1 | progress | report only |
| 2, 3 | intermediate | none |
| 4, 5 | fetch failed / non-200 / short write | vendor error `3005`, cleanup, no flash |
| 6 | transfer complete | run the checksum → emits 8 or 9 |
| 7 | intermediate | none |
| 8 | **checksum mismatch** | vendor error `3016`, cleanup, **no flash** |
| 9 | **checksum match** | `fw_manager.sh -n <staged path> &` (`0x2c8700`, spawn helper `0x32cf4`) |
| 10 | burning | status only |
| 11 | burn stage | status only |

So a deliberately wrong checksum downloads the image, fails at `0x2c6fc8`, reports
`3016` and returns without touching flash. That makes a dry run against the same
build safe in the sense that only `/data` is written.

## What the burn does once status 9 is reached

`-n` is the script's own "ignore sign" switch: `updater()` (`fw_manager.sh:2164`)
reads `local sign="0"` and sets `1` only for `-s`, so `fw_manager.sh -u -n <path>`
unpacks without any RSA signature check. It then:

1. `update_prepare` — deletes the OTA scratch directories, drops caches, kills the
   application and GUI monitors, checks free space;
2. `update_unpack` — `fw_unpack` the container, i.e. only the container's own
   integrity, with no vendor signature;
3. `update_start` — `check_env`, then `ota_radar`, which flashes the MG24 over
   `ttyS1` with `knob_update`; then `ota_kernel` and `ota_rootfs`, which write the
   active kernel slot and the inactive rootfs slot, erase first and verify by
   reading back and comparing MD5 without retrying past two attempts;
4. `update_done` — rewrites `bootcmd`/`bootargs` to prefer the new slot with the
   old one still in the command line as fallback, deletes the package and reboots.

No version comparison and no anti-rollback check exist **in the script** (`ota_radar`
even carries a `# todo check version`). The only version gate is the setter in
`ha_master` (`3001`, four-component compare), and it constrains the declared
`firmwareVersion` string, not the image: any container that unpacks can replace
the installed build once the JSON says the version is not lower. Recovery rests on
the A/B slots and on the Aqara app, not on the device validating the image.

## First live write test (2026-12-14)

Four writes were made to `Software New URL` with a plain HTTP server on the
hypervisor (LAN address and port redacted), serving random bytes so nothing
could unpack even if a burn were reached.

| # | Payload | Result |
| --- | --- | --- |
| 1 | flat form, 1024 B file, 64 zero characters as checksum | write accepted (empty HAP response), **one `GET /dryrun.bin` in the server log within seconds** |
| 2 | identical payload repeated | accepted, **no** second `GET` |
| 3 | flat form, different 2048 B file, new name | accepted, no `GET` |
| 4 | `sDev` envelope, 4096 B file | HAP `-70410` "invalid value in a write request" (vendor `3007`), no `GET` |

`Software New Status` was polled every 0.5 s throughout and stayed at `-1`;
notifications were not subscribed, so a sub-second `6` → `8` transition cannot be
excluded. `Software Number` still reads `1.2.4_0018`, and a 1024-byte random blob
cannot unpack, so **nothing was flashed and no slot was touched**.

Reading of the sequence:

- the flat form, not the `sDev` envelope, is what a direct characteristic write
  takes, and it does start the fetch;
- the silent accepts that follow it fit the busy guards rather than a parse
  failure: the start routine returns early when its active flag (`ctx+156`) or
  `sys.matter_dfu_pending` is set (`0x2b4d40`, both reported as vendor `3004`),
  while a setter-level error does surface, as attempt 4 proves;
- so after an aborted attempt the unit appears to hold state that blocks further
  attempts. `sys.matter_dfu_pending` is a `sys.*` property, so a reboot is
  expected to clear it; `persist.app.dfu_pending` survives one. This recovery
  remains unverified, and no way to clear either was found from the HomeKit side.

One detail to re-check next time: the logged request source was the server's own
address rather than the panel's. Header capture was added afterwards and the
attempt is worth repeating with a packet count, so the client address is not
trusted. Both addresses are redacted here.

## Risk accepted by a test

Writing the same `1.2.4_0018` image changes nothing functionally, but the burn is a
real one: kernel and rootfs are erased and rewritten, the MG24 gets reflashed, and
the unit reboots. Failure modes are a failed read-back, an interrupted write and a
boot from a half-written slot; the second slot, the old `bootcmd` fallback and the
app's own OTA remain. Without UART there is still no local un-brick, so a hard
brick means RMA or a later serial session.

## Limits

- The status numbering above comes from the code, not from an observed run: no
  transition past `-1` was caught, because notifications were not subscribed and
  the polling interval was too coarse for a 1 KB transfer.
- Whether attempt 1 reached the checksum comparison and reported `3016` is
  therefore unproven. What is proven is that the write path is live and that a
  transfer starts.
- `dfu_pre.sh` and `dfu_post.sh` are absent from the rootfs, so their content and
  side effects are unknown.
- The exact `sDev` key names and their types are still open; only the flat form has
  been exercised.
- The busy state after an aborted attempt was not observed to clear, so the guard
  reading is an inference from the code, not an observed error code. The owner
  reported on 2026-12-18 that the panel had already been rebooted. Its effect on
  the busy state remains unverified; a single instrumented repeat is the next
  step and requires separate authorization for the DFU write.
- Everything about the burn is still static analysis of `1.2.4_0018`; no reflash
  has been attempted.
