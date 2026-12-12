# Field record — local service reconnaissance (2026-12-12)

Read-only session by the project assistant, run with owner authorization. Addresses are the owner's LAN addresses and are recorded unredacted here for reproducibility; the site has an unusual layout and the results only make sense with it.

## Where the tests ran

The assistant's own runtime reaches the home network, but every packet comes back reverse-path filtered, so a scanner there sees resets on *every* port and collects false negatives. A scan that actually counts ports has to run inside the same broadcast domain.

- First legitimately authoritative run: the Proxmox host. All 65,535 ports, then nmap; result in the handoff table.
- Jumphost the owner provided, VM 211 (`kali-wifi`): reached over SSH with the `openchamber-agent` key. It has no discovered MAC and no ICMP response, so a scan from it is blind — it is unusable as a scanning point without an ARP seed.

## ARP seed discovered by accident

The dial ARPs for `192.168.70.10` (its Home Assistant) about twice a minute instead of keeping a neighbour entry. That is the one self-announcing signal left and it seeds the MAC (`54:ef:44:74:aa:79`, Lumi United Technology).

Good for a passive capture, useless for a scanner: with `arp_ignore=1` on the interface, a connect from `.170` cannot resolve a peer that never proactively advertises, so SYN probes from the jumphost are dropped at L2.

- Fix decided: give the jumphost a second address on the dial's L2 (`192.168.70.11/32`, `arp_ignore=1`, `arp_announce=2`, permanent neighbour entry), then use it as an explicit source in the scan and as the designated application address.
- `192.168.70.11/32` already present on the jumphost (`ip addr add` answered `File exists`, likely another guest).
- Permanent neighbour entry installed. A connect from `.170` then reached the service and passed the gate state machine far enough to get `HTTP/1.1 470 Connection Authorization Required`.

## What an untrusted connection does

From `.170`, the service cut the connection immediately after the `470`. No banner, no body, no hint of the expected session.

The Home Assistant session on that port does not carry cleartext either: request 116 bytes with trailing zeros, response an exact 255 bytes, every 60 s. The session secret is what the `470` is waiting for, so the gate can only be opened from inside the HA process or by replaying its session.

## Continuation (2026-12-12, later the same day)

### LANLink handshake probe against the dial's own ports

The Aqara LANLink integration documents a transport-independent wire format: frames `FF FE`, 2-byte type, 4-byte ciphertext length, AES-128-CBC ciphertext (IV = key), CRC-16/CCITT trailer. Message types include `0x2020` ECDH, `0x201B` verify, `0x2021` session. The 16-byte device key derives deterministically from the device id alone (`derive_device_key`), so a credential-free capability probe is possible. A probe was written (one ECDH frame per candidate port/device-id pair) and run from the jumphost against `22350`, `22352` and `46817` with both `lumi.switch.acn053` and the MAC-as-id variants; the LANLink hub port `59703` was included as a control and is refused.

Result: **no answer on any port**. The dial accepts the connection and the bytes, then stays silent. This does not prove the ports are not LANLink (the device key could derive from a different id, or the service could reject our key material silently), but it removes the "maybe the stock integration just works" shortcut.

### The existing Home Assistant session is confirmed live

Cross-checks established that HA (VM 160) holds a long-lived TCP session to the dial's `46817` (verified in the VM's socket table). The device keeps it alive with the 60 s poll recorded earlier. This session is the only authenticated observer of the protocol today.

### Observation tooling status

- A scapy-based per-segment follower and a FIFO pcap feeder were written for the jumphost; the FIFO feeder works around scapy's inability to see kernel-generated keepalives.
- Session replay of the captured 116-byte request was prepared but **not executed**; the capture itself produced no client payload because the jumphost's view of the segment proved unreliable that day (see below).
- Debug logging inside HA was attempted through the running integration's log API; the log source returned no `homekit` entries, so this path produced no evidence yet.

### Aqara-side conclusions after probing

| Question | Status |
| --- | --- |
| Does the dial speak LANLink on any scanned port? | Not demonstrated; probe answered silence everywhere. |
| Is the LANLink port present at all? | No — `59703` closed (TCP and UDP). |
| Can the `470` gate be passed without the HA session secret? | Not attempted further; requires the HA-side session. |
| Is a shell (Telnet/SSH) reachable? | No; AqaraGateway's path is closed on this firmware. |

### Jumphost visibility caveat

Late in the session the jumphost stopped seeing third-party traffic on its interface: its own mDNS and ARP still arrived, but the dial↔HA `46817` session and even the dial's ARP-for-HA did not. Promiscuous state on the bridge port did not explain it. Treat any negative "not visible" result from that vantage point as unreliable until re-verified from a second observation point. This caveat does not affect the port-scan tables, which were produced from the Proxmox host.

## Direction planned next

The working HA session on `46817` is the only authenticated vantage point into the protocol. Two candidate routes, both needing owner coordination:

1. **Debug logging inside the running HA** (no patch): enable `homekit`-component debug, observe what the poll reads, and whether a turn produces a distinct log line. Non-invasive, but earlier attempts produced no matching entries.
2. **Session-key extraction from the running HA process** (invasive): read the established session's keys from the HA host, then decrypt the recorded 60 s exchange and any turn-time traffic offline. Requires host-level access to VM 160 and careful handling of derived key material.

The firmware image (`1.2.4_0018`, checksums verified in this handoff) remains the third anchor: static search for the port numbers and protocol constants can name the services behind `22350`/`22352`/`46817` without touching the device at all.
