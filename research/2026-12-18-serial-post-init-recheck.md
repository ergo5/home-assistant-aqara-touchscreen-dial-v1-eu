# Serial console and `post_init.sh` recheck — 2026-12-18

## Scope and evidence

This is an offline recheck of the archived EU `lumi.switch.acn053` firmware
`1.2.4_0018`, the build reported by the Aqara app and read directly from the
panel on 2026-12-14. No panel configuration, firmware, NAND environment or
Home Assistant configuration was changed.

The local OTA file still matches the previously published identity: `23070824`
bytes, SHA-256
`9ae8a299a796651c95a77fffb9965f0f896cb9f8a46c0679bda8634d460d1c39`.
The files relevant to this record have these SHA-256 values:

| File in the extracted SquashFS | SHA-256 |
| --- | --- |
| `etc/inittab` | `843256c5f0bfc243c9e0e1ce9db55d75073f5cb118bef1e7d735c47cd3a84e3a` |
| `etc/init.d/rcS` | `ee57fa67d08f2b102c92113e1849277a02aa68aa81ac9d58a201b81f36a88264` |
| `bin/fw_manager.sh` | `4458231ec26ac8d91160b7e137968acaf251b3e384cbf6ea591b7c5ba667809b` |
| `bin/app_start.sh` | `11d9b8dc3d9fd2fc6d4b059a4bb7122b8f088d7f511c3eb25670fd85eaf4cdb7` |

The only emulated command for this recheck was BusyBox `--list` under
`qemu-arm-static`; it did not emulate the board or contact a device. The list
contains `login`, `sh` and `telnetd`. The extracted image also contains
`/usr/sbin/telnetd`.

## Serial-console facts established by this build

- `/linuxrc` links to `bin/busybox`.
- `/etc/inittab` runs `/etc/init.d/rcS` at sysinit and respawns `/bin/login`.
  The normal console is therefore a login prompt, not an established
  passwordless root shell.
- `/etc/passwd` links to `/misc/passwd`. `rcS` creates that file with a default
  password entry if it is absent. The credential material is intentionally not
  reproduced here.
- The physical UART pins, electrical levels, U-Boot interrupt method and a safe
  login-recovery procedure are **not** established by this rootfs. The S1E
  precedent cited below is a different model and cannot supply those details
  for `DS-K01D`.

`fw_manager.sh` has explicit runtime UART controls:

| Code path | Behaviour in the script |
| --- | --- |
| Normal `run_prepare`, `persist.app.tty_enable != "true"` | Writes the UART-disable register through `/bin/riu_w`. |
| Normal `run_prepare`, `persist.app.tty_enable = "true"` | Starts `telnetd` in the background. |
| `fw_manager.sh -t -i` | Disables UART through the same register write. |
| `fw_manager.sh -t -j` | Enables UART through the corresponding register write. |
| `fw_manager.sh -t -k` | Enables UART and starts `telnetd` if `pgrep` finds none. |

These commands require a shell already. They do not provide a network route to
a shell on the shipped unit. The earlier authorized LAN scan found no Telnet
listener, which is consistent with this debug path not being enabled in the
observed stock configuration.

## Exact `post_init.sh` control flow

The hook is present in this build; it was not removed as it was on some later
S1E firmware. Its position and the early exit matter:

1. `rcS` mounts `/data`, starts the property service and runs `app_start.sh -g`.
   On this build, `-g` starts `aqgui` when the factory-result property permits
   it.
2. If `/data/scripts/post_init.sh` is executable, `rcS` runs it in the
   background and immediately executes `exit 0`.
3. Without the hook, `rcS` continues with `fw_manager.sh -r`, `app_start.sh -y`
   and `app_start.sh -m`.
4. `fw_manager.sh -r` selects the configured platform. In the AIOT path it runs
   preparation and the current daemon startup sequence, including
   `app_monitor.sh`.
5. `app_start.sh -y` starts `sysservice`; `app_start.sh -m` starts
   `gui_monitor.sh`.

Consequently, an executable hook is not merely an additive startup script. It
**replaces the remaining stock `rcS` sequence**. A custom hook that only starts
Telnet would skip required services unless it explicitly accounted for them.
The earlier `app_start.sh -g` must not be duplicated blindly either.

## The vendor generator is not a drop-in Dial V1 procedure

`fw_manager.sh -t -f` writes `/data/scripts/post_init.sh` for the selected cloud
platform and marks it executable. This confirms a vendor-provided test
mechanism for creating a hook, but the generated AIOT content differs materially from
this build's normal startup:

| Generated AIOT hook | Normal AIOT startup in this build |
| --- | --- |
| Starts `mdnsd`, `mosquitto`, `ha_agent`, `zigbee_agent`, `ha_basis`, a fixed-argument `ha_master`, `Z3GatewayHost_MQTT` and `ha_driven`. | Runs preparation, conditionally starts BLE support, then starts `ha_basis`, `ha_lanbox`, `ha_driven` and `ha_master` with arguments derived by `get_hap_params`; starts `app_monitor.sh`. |
| Does not run `fw_manager.sh -r`, `app_start.sh -y` or `app_start.sh -m`. | Those calls are the normal remainder of `rcS`; they cover preparation, the platform daemon set, `sysservice` and `gui_monitor.sh`. |

The generator looks generic rather than model-specific. This static comparison
does not prove that its output boots the Dial V1 correctly. **Do not run
`fw_manager.sh -t -f` and assume the generated hook is safe for this model.**
Any future candidate must preserve or deliberately replace the complete normal
startup path and must be reviewed against these exact scripts before a reboot.

## Public precedent and its limit

The Aqara Smart Switch S1E project documents UART access, custom startup hooks
and Telnet on that other model. Its installer writes a custom
`/data/scripts/post_init.sh`, and its documentation warns about the risk of
opening the unit, interrupting boot and changing firmware. It also records that
later S1E firmware removed the hook/Telnet path.

- [S1E project warning and integration context](https://github.com/niceboygithub/AqaraSmartSwitchS1E/tree/fb467ca18e82ab48c3b53bd62dcd991dbfa23a22)
- [S1E UART/Telnet procedure, different model](https://github.com/niceboygithub/AqaraSmartSwitchS1E/blob/fb467ca18e82ab48c3b53bd62dcd991dbfa23a22/homeassistant/telnet.md)
- [S1E custom hook installer, different model](https://github.com/niceboygithub/AqaraSmartSwitchS1E/blob/fb467ca18e82ab48c3b53bd62dcd991dbfa23a22/homeassistant/install_s1e2ha.sh)

This is precedent for the general mechanism only. It is not hardware validation
for the Touchscreen Dial V1 EU, and this record does not adopt its pinout,
U-Boot, password or firmware-modification steps.

## HomeKit build-view check

The stored Home Assistant accessory database was read again through the
hypervisor guest agent without dumping pairing material. On 2026-12-18 its
hidden `Software Number` value was still `1.2.0_0006.0021`, so the cache has not
refreshed itself.

A subsequent direct read through the existing pairing, using the same
`tools/hap_dfu.py read` mode that previously succeeded, timed out after 10
seconds while connecting. After the owner reported that the panel had already
been rebooted, a second read-only attempt also timed out while connecting. No
characteristic read or write completed in either attempt, and no DFU write was
attempted. These failures do not supersede the successful live reading of
`1.2.4_0018` on 2026-12-14, but they do not constitute fresh confirmations on
2026-12-18. The stale stored value must not be used as the installed-build
reference.

## Decision and hardware gates

The **static** serial-console/`post_init.sh` recheck is complete:

- the hook mechanism and Telnet applet exist in the exact analysed build;
- the stock scan remains negative for a running Telnet service;
- the hook's early-exit semantics are confirmed;
- the vendor-generated hook is not accepted as a proven-safe Dial V1 startup
  procedure;
- no remote UART/Telnet enablement path has been demonstrated.

Before any hardware step, obtain separate owner authorization for opening or
modifying the panel. Start with passive identification and observation only.
Do not change NAND variables, passwords, persistent properties, startup scripts
or firmware as part of reconnaissance. Pinout, voltage, U-Boot behaviour and a
recovery path need model-specific evidence first. Any persistent hook or Telnet
enablement is a separate modification, not a read-only diagnostic. The DFU busy
state and all reflash work remain outside this recheck.

## Reproduction anchors

Against an authorized extraction of the checksum-verified image:

```sh
sha256sum etc/inittab etc/init.d/rcS bin/fw_manager.sh bin/app_start.sh
sed -n '1,8p' etc/inittab
sed -n '130,167p' etc/init.d/rcS
sed -n '470,549p' bin/fw_manager.sh
sed -n '1963,2051p' bin/fw_manager.sh
sed -n '2072,2081p' bin/fw_manager.sh
sed -n '2216,2251p' bin/fw_manager.sh
sed -n '488,530p' bin/app_start.sh
qemu-arm-static -L <sysroot> <sysroot>/bin/busybox --list
```

The proprietary image and extracted executables stay outside the repository.
