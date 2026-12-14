# Hidden HomeKit services on the installed unit — 2026-12-14

## Scope and method

Read-only inspection of the accessory database Home Assistant already stores for
the owner's dial, at `<config>/.storage/homekit_controller-entity-map`. The file
was queried with `jq` through the hypervisor guest agent. The device was not
contacted, no request was sent to it, and no Home Assistant entity, device or
configuration was changed. Pairing material was not extracted, and device
identifiers are reported as field name and length only.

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

## Installed build differs from the analysed image

`Software Number` on the accessory reports `1.2.0_0006.0021`. The verified archive
revisions for `lumi.switch.acn053` are `1.2.3_0002`, `1.2.4_0016`, `1.2.4_0017` and
`1.2.4_0018`. The offline firmware work in this repository therefore describes a
**newer** build than the one running on the owner's unit, and the HomeKit `Firmware
Revision` value `1.2.4` does not identify a build on its own.

This answers the open roadmap question about the installed firmware, with a
correction: the unit is not on `1.2.4_0018`. Any procedure taken from the analysed
image must be re-validated against the installed build before it is applied.

## Withheld pending coordinated disclosure

Services 17 and 18 also expose a vendor maintenance control point that is writable
by any paired HomeKit controller, including the pairing this project's own Home
Assistant instance already holds, and the firmware-update path behind it on the
device side does not behave as its own integrity check would suggest.

Field names, permissions, observed values and the analysis of the device-side code
path are **not published here**. They are recorded in a local embargoed note
(`research/embargo/`, excluded from this repository by `.gitignore`) and are being
reported to the vendor under coordinated disclosure. This project will not exercise
that control point on the owner's unit, and no write was attempted.

The decision to withhold is about the vendor having time to fix it, not about the
existence of the finding: the existence is stated above, and it does not affect the
conclusion that HomeKit cannot deliver dial rotation on this model.

## Limits

- Values are those Home Assistant last read or received as events. The software
  status field holds a negative sentinel whose meaning was not interpreted.
- A stored database can be older than the accessory. It reflects the pairing Home
  Assistant holds; the live `/accessories` response was not fetched.
