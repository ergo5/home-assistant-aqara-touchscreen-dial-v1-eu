# Property service protocol and LAN route verdict — 2026-12-14

## Scope and method

Offline work only. The checksum-verified `lumi.switch.acn053` `1.2.4_0018`
image was used as an ARM sysroot. Binaries were disassembled with `objdump`
(Thumb) and run under `qemu-arm-static` inside a private mount namespace, rooted
at an extracted copy of the image squashfs. The dial and the owner's LAN were not
contacted during this work. Nothing in the repository was written by the emulated
service.

## Wire format, captured from the real client

The clients `bin/agetprop` and `bin/asetprop` connect to an **abstract Unix
socket** named `property_service` (the `bind()` recorded under emulation is
`sun_path = "\0property_service"`, `addrlen 19`). Frames are plain text,
NUL-terminated, one request per write:

| Direction | Frame |
| --- | --- |
| request | `GET <name>\0` |
| request | `SET <name> <type> <value>\0` |
| request | `DUMP\0` |
| reply | `ACK <name> <value>` |
| reply | `NAK …` |
| change event | `CHG <name> <value>` |

The server also refuses writes to names beginning with `ro.` and `persist.`
according to its own checks, and keeps its persistent database at
`/tmp/property.db` with `.bak` and `.bad` siblings. `/proc/self/exe`,
`/var/run/property_service.pid` and `/dev/mtdblock8` are referenced during
startup.

Captured exchange, from the emulated run against a stand-in server:

```
GET ro.sys.fw_ver\0        -> ACK ro.sys.fw_ver 1.2.4_0018
SET persist.app.dummy test123\0
```

`agetprop` with no argument issues `DUMP` and prints `[%s]: [%s]` per line.

## Transport reachability

Emulating `bin/property_service` with its production arguments recorded:

- `socket(AF_UNIX, SOCK_STREAM)` then `bind("\0property_service")` then
  `listen(4)` — the service interface.
- one `socket(AF_INET, SOCK_DGRAM)` bound to `127.0.0.1:0`, used with
  `sendto()` to `127.255.255.255` — a loopback broadcast announcement.
- **No `AF_INET` `listen()` was reached.** The TCP port the daemon takes from
  `ro.sys.prop_port` was observed to be **randomised at start**: the dump during
  the run showed `ro.sys.prop_port = 55389`, produced by a `srand`/`rand`
  expression in the binary rather than a stored constant.

Consequence: the property service is a **local** interface. It is not one of the
two unexplained TCP listeners, because those were stable across the owner's two
observation days while this value is chosen per start, and because the service
never listens on a routable socket. There is no network path to `SET` through it.

## Attribution of TCP 22350 and 22352

A scan of every Thumb immediate in every executable in the image for the decimal
values `22350` and `22352`, and for their `htons` byte-swapped forms `20055` and
`20567`, produced no hit in any network daemon. The values are not compiled in.

The listener code that matches the observed behaviour lives in `bin/ha_master`,
which carries the source path strings `lanstub/lan_agent.cpp`,
`lanstub/lan_central.cpp` and `lanstub/lan_task.cpp` together with a listener
framework and these runtime settings:

```
persist.app.station_port
persist.app.station_alive_port
persist.app.central_port
persist.app.cloud_port
persist.app.station_did
sys.lan_linked
sys.central_online
sys.central_meshed
persist.app.central_active
persist.app.central_keepalive
```

`bin/ha_lanbox` is the companion ("Home Automation LanBox", it advertises
`_aqara-setup._tcp.` and browses for services over mDNS) and holds the same
`property_service` client code. Both use an ECDH handshake actor
(`tecdh_task`, `aecdh_task`, `tsecdh_peer`, `asecdh_peer`) for their link setup.

Working conclusion, stated as attribution rather than proof: the two silent TCP
listeners are the panel's Aqara Home station links, hosted by `ha_master` with
ports taken from `persist.app.station_port` and
`persist.app.station_alive_port`, and guarded by that ECDH handshake. This
explains the observations that a port scan sees accept-then-silence, that TLS and
MQTT get no answer, and that the LANLink handshake frame is ignored: the framing
and the handshake differ from the hub variant. Confirmation needs either the live
values of those two properties, which requires a shell, or a decoded handshake.

## Verdict on the no-opening route

The aim of this phase was a network path to `telnetd` without opening the unit.

- Property service: local only, no LAN listener, no `SET` from the network.
- Station listeners: ECDH-guarded, framing not reproduced from the public LANLink
  primitives, so no demonstrated write path.
- HomeKit: the reachable interface carries a firmware-update control point, see
  [the hidden-services record](2026-12-14-homekit-hidden-services.md). That path
  has since been exercised with a wrong-checksum transfer and is no longer an
  unexplored route; it remains the only demonstrated network write path in this
  research, not a demonstrated rotary-event transport.

The route that is proven by public precedent on this platform remains the serial
console plus the `/data/scripts/post_init.sh` hook.

## Reproducing

```sh
# client frames against a stand-in server
python3 mock_prop.py "ACK ro.sys.fw_ver 1.2.4_0018" 8 &
qemu-arm-static -L <sysroot> <sysroot>/bin/agetprop ro.sys.fw_ver
qemu-arm-static -L <sysroot> <sysroot>/bin/asetprop persist.app.probe hello

# service syscalls
QEMU_STRACE=1 qemu-arm-static -L <sysroot> <sysroot>/bin/property_service \
    -i <sysroot>/etc/build.prop -p <sysroot>/data/storage/prop.dat
```

`<sysroot>` is the extracted squashfs. The service needs `/var/run`, `/tmp`,
`/data/storage` and `/dev/urandom` to exist under it. Scripts used:
`strrefs.py` (annotate Thumb string loads), `findrefs.py` (string to
cross-reference), `mock_prop.py`, `run_ps.sh`, `net_probe.sh`. They live outside
the repository under `/tmp/opencode/aqara-re/`; a cleaned copy belongs in `tools/`
if this line is pursued further.
