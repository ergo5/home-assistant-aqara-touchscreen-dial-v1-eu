# From the Dial V1 light screen to a target command

**2026-12-13 · EU archive · `lumi.switch.acn053` · `1.2.4_0018`**

The light screen can turn signed input into a target command. Its switch icon also uses the same command path. The source fields `45` and `trg=3` alone cannot distinguish a turn from an on-screen action or identify direction. The trace establishes internal communication between panel programs. A hub-free LAN event remains unverified.

## Which handler gets the step?

The [earlier UI trace](2026-12-13-firmware-lan-trace.md#how-the-light-screen-uses-a-turn) identified two kinds of handlers. The usual ones send a bounded absolute value. The optional ones pass the relative step to a separate property on a target.

| Optional handler in `bin/aqgui` | Evidence |
| --- | --- |
| Brightness | The `lightAdd` binding stores the point at object offset `+0xd8` at `0xcac4c`. The capability check reads it at `0xcade8`. The optional handler at `0xcb638` passes the decimal step to the setter at `0xcb690`. |
| Colour temperature | The `tempAdd` binding stores the point at `+0xe4` at `0xcd424`. The check reads it at `0xcda38`. The optional handler at `0xce000` passes the original step at `0xce074`, before comparing the bounded temperature against its previous value at `0xce09e`. |

For both controls, the optional write precedes the comparison that can suppress a display update at a limit. This would matter **if the handler were selected**. The bindings and dispatch entries alone do not establish that selection.

We resolved the six [brightness connections](2026-12-13-firmware-lan-trace.md#does-any-path-preserve-the-relative-step) and four temperature connections. For temperature, the slot pointer loads at `0x11b3f4`, `0x11b4b0`, `0x11b9e8` and `0x1248c4` resolve to `0xcdef8`, `0xf9b50`, `0xf69ec` and `0xaaad8` after clearing the Thumb bit. None of the ten pairs directly selects an optional handler. The relative brightness wrapper at `0xce308` and the temperature handler still have entries in the generic dispatch table. Dynamic selection remains open.

## Where the setter leads

The addresses below are ELF virtual addresses in the named executable. They identify a possible execution path in the archive. They do not measure traffic.

| Program | Trace |
| --- | --- |
| `aqgui` | `pointSetSlot` at `0xb6c34` updates the target at `0xb6c6a` and handles the control timer at `0xb6c7a–0xb6c96`. The timer connects to `pointControlTimeoutSlot` at `0xb784e`. That callback copies the stored target from `+0x1a0` at `0xb67de–0xb67e4` and emits the backend signal at `0xb6836`. A timer can separate input from command delivery. One write per detent is unproven. |
| `aqgui` | The connection at `0xb78f2` pairs signal `0xb6154` with `backendSetPointSlot` at `0x2c920`. It calls `backendSysserviceSetPointSlot` at `0x2c940`. This calls `devicePointSetBack` at `0x3a81a`. The call at `0x18afd8` selects ubus object `device`, method `action.back`, reaching `ubus_invoke_fd` at `0x1dcaa4`. |
| `sysservice` | The `device` table at `0x130c10` references the method list at `0x12d228`. Entry `0x12d2a0` points to `methodDeviceActionBack` at `0xb9cf0`. It parses the request at `0xb9e84`, calls `deviceManagerHandleLocalAction` at `0xb9fdc` and returns a ubus reply at `0xba030`. |
| `sysservice` | The local action handler builds source metadata at `0xc1bda` and passes the target ID, source, resource and value to `agentResourceValueWriteRemote` at `0xc1dda`. The writer at `0x30d40` builds a `panel.action` message of type `local` with command `write`. It calls `agentTransmit` at `0x30f1c`. |
| `ha_master` | The `panel.action` entry at `0x37211c` points to `0x2acc34`. The `local` / `write` entry at `0x47f678` selects `0x2ae2e4`. This handler checks for `did`, `res`, `src` and `value`. It constructs a `write_done` response containing the target ID, source and resource. This response alone does not establish a physical change at a lamp. |

The five ubus field definitions agree in both executables at `aqgui:0x2e7150` and `sysservice:0x12db00`. They are `devName`, `deviceId`, `resourceId`, `pointTimeStamp` and `value`. There is no separate gesture or direction field in this structure.

The word `local` in the agent command describes a message inside the panel. In `sysservice`, `agentConnect` calls `socket(1, 5, 0)` at `0x13e26`. The resulting descriptor is saved at `0x407d0` and read at `0x3ea8c` before the call to `agentSendJsonMessage`. This is a Unix-domain sequenced-packet socket. Any forwarding beyond the panel requires separate evidence. [Linux address families](https://github.com/torvalds/linux/blob/v6.6/include/linux/socket.h#L175-L176), [socket types](https://github.com/torvalds/linux/blob/v6.6/include/linux/net.h#L64), [Unix-domain socket scope](https://man7.org/linux/man-pages/man7/unix.7.html)

## What the source identifies

A switch-icon click gives a control case independent of rotation. The connection at `aqgui:0x15df90` reaches `lvextDevLightSwitchClickSlot`. It emits the toggle signal at `0x15cc7e`. The binding at `0x12418a` leads through `0xcc270` and `0xcc1bc` to `0xcc0fc`, which passes `0` or `1` to the same setter through the table at `0x2e7f34`. The resource and value differ from a brightness write.

In `sysservice`, the common action handler supplies constants 45 and 3 at `0xc1bd6` and `0xc1bcc`. The [offline formatter check](../tools/README.md#check-how-the-panel-labels-a-control-action) passed four synthetic cases with two fictional panel IDs and two timestamps. It emulates the caller's argument setup and `gatewaySourceDataPackaging` with a substitute clock and library routines. It never submits a command.

| Evidence | Source string |
| --- | --- |
| EU archive, synthetic input | `45,,12345,panel_test.trg=3,,` |
| [Community observation](https://github.com/absent42/Aqara-LANLink/issues/3#issuecomment-7680952476), CN unit with M3 and one Aqara Zigbee bulb, redacted | `45,,[ts],[dial did].trg=3,,0` |

Both strings have source field `45` and trigger `3`. The bulb report has an extra trailing zero. The trace does not establish where that difference arises. A target report with these markers can support attribution to a panel. It cannot by itself establish the input gesture.

## A conditional report in ha_master

At `0x2ae38a`, the handler tests the target ID. A nonzero result takes a path that includes a separate case for `8.0.2282` and a general write at `0x2ae5f4`. On a zero result, the handler packages the target ID, original resource name and value, then supplies `20.5.85` at `0x2ae59c` to the call at `0x2ae5a6`. This branch builds an `auto.report` message at `0x82dce`. Its report name is `/lumi/res/report/attr` at `0x82e2c`. The resource wrapper is conditional and carries a target action. No evidence ties it specifically to rotation, an exposed MQTT topic or a LAN subscription. The [162 configuration files](2026-12-13-firmware-lan-trace.md#image-and-method) contain no literal `20.5.85`.

**Follow-up, 2026-12-14.** The [target routing trace](2026-12-14-panel-target-routing.md) found a consumer of `20.5.85` in `ha_driven` and a conditional CoAP over UDP write. Compare the target resource and value across gestures even when the outer ID is absent. For an unassigned unit, the [settings-list control](../docs/research-handoff.md#read-only-diagnostic-plan) remains independent of target writes.

## Reproduction and limits

Use the [pinned image and method](2026-12-13-firmware-lan-trace.md#image-and-method). Read each executable directly with `unsquashfs -cat -o 2489448` on the verified OTA. Resolve virtual addresses per ELF load segment. Check the Thumb bit on function pointers, imported calls via PLT relocations, and the argument registers at each call. Cross-check the sending and receiving tables independently.

| File | SHA-256 |
| --- | --- |
| `bin/aqgui` | `476a0ec5b2d075ead1ede561351f37d2060caf891edbd80e652346c74e471571` |
| `bin/sysservice` | `0ac586bed30de174dd89932a499494283069101d42a8b73f566272783a9ed06b` |
| `bin/ha_master` | `50ea996534390cb303f0921f7813a169c21de8f629cf9cedd232c810519d22e3` |

Only the source formatter and its argument setup were emulated for this follow-up. All other links are static observations. The app and a later direct live read identified the installed version string as `1.2.4_0018`, matching this archive; the running binary was not checksum-verified against it. Runtime branch selection and hub-free delivery remain unverified.
