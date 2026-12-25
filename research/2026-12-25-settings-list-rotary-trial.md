# Idle baseline and settings-list rotary trial — 2026-12-25

## Summary

With owner authorization, two remaining items from [ROADMAP.md](../ROADMAP.md)
were executed on the unassigned `DS-K01D` / `lumi.switch.acn053` unit running
`1.2.4_0018` (confirmed earlier the same day via live HomeKit read, and
unchanged after an owner-initiated firmware check reported no newer version):

1. **Verified 35 s idle baseline** on the router bridge (`br-lan.99`): confirmed
   visibility of periodic `230.0.0.1:10008/udp` multicast (length 208),
   60-second HomeKit polling on TCP `40833`, external TCP `11121` keepalive,
   DNS (`53/udp`), mDNS (`5353/udp`), and ARP. No traffic occurred on TCP
   `22350` or `22352`.
2. **90 s settings-list navigation trial** on the unassigned panel: the owner
   confirmed that the settings list moved on screen in response to dial turns
   and ended the window with an Aqara firmware-update check. **Zero local LAN
   packets** (no `22350`, `22352`, `40833` HomeKit event, `5683` CoAP, or extra
   `10008` multicast) were emitted during dial navigation.

## Method

- Capture point: router-side VLAN bridge (`br-lan.99`) using
  `tcpdump -p -i br-lan.99 -nn -tt -q -l -s 64 'host <panel>'` with metadata
  only; no raw `.pcap` file was written.
- Window 1 (35 s): untouched idle baseline.
- Window 2 (90 s): owner opened the settings list, performed CW/CCW steps
  (confirming on-screen list movement) and touch navigation, and triggered a
  firmware-update check at the end of the window.

## Observations

- **Idle baseline (35 s):**
  - `10008/udp -> 230.0.0.1:10008` (length `208`): observed once in the 35 s window.
  - HomeKit TCP `40833`: `116` B poll / `253` B response.
  - External TCP `11121`: `302` B / `55` B.
  - DNS (`53/udp`), mDNS (`5353/udp`), ARP: normal background.
  - TCP `22350`, `22352`, UDP `5683`: `0` packets.
- **Settings-list trial (90 s):**
  - `+0 s` to `+57 s`: identical to idle baseline (`10008/udp` every ~30 s,
    `40833` HomeKit poll, `11121` keepalive `220` B / `119` B, DNS/mDNS/ARP).
  - `+58 s` to `+82 s`: external TCP `11121` bursts (`318`/`302` B -> `55` B,
    and `303` B -> `135` B at `+70 s` and `+82 s`, consistent with waking the
    panel and running the firmware-update check at the end of the trial).
  - Local LAN ports (`22350`, `22352`, `40833` unsolicited events, `5683`):
    `0` packets.

## Conclusion

- The `br-lan.99` capture path is verified to see both unicast and
  `230.0.0.1:10008/udp` multicast traffic from the panel.
- On an unassigned `DS-K01D` running `1.2.4_0018`, physical CW/CCW turns that
  scroll the on-screen settings list produce **no observable local LAN packet**
  that exposes the input or direction.
- Testing whether assigning a compatible target in Aqara Home produces a
  direction-bearing local message remains open and requires a target device.
