# Feasibility decision for local rotary events

**Recorded 2026-12-14 · Aqara Touchscreen Dial V1 EU · `lumi.switch.acn053`**

The project will keep the proposed Home Assistant rotary integration on hold. Aqara Technical Support answered the project owner's question about this exact operating mode. The owner supplied the exchange on 2026-12-14. This is the date the project recorded it. The reply gave no firmware build.

> Can a third-party controller receive a local event that distinguishes clockwise from counterclockwise turns on this model, with the panel running stock firmware and without an additional Aqara hub or internet access during operation?
>
> No.

Support said it would pass the request to its product team. The reply gave no release commitment or timeline. The quotation comes from private correspondence shared by the owner. It addresses a third-party controller receiving direction under the conditions in the question.

## Evidence behind the decision

- The panel GUI consumes a signed input internally. The offline checks in EU build `1.2.4_0018` also show how tracked resource values and switch clicks reach internal handlers. External delivery of a rotary event remains unverified. [GUI trace](2026-12-13-firmware-lan-trace.md), [resource and click checks](2026-12-14-resource-space.md)
- The owner's HomeKit Device inventory includes switches, button events, temperature and humidity. The complete 17-service accessory list subsequently confirmed two hidden Aqara services and no rotary characteristic anywhere in the published HomeKit view. The vendor resource list contains a sensitivity setting but no rotation resource. [HomeKit baseline](../docs/research-handoff.md#device-identity-and-current-baseline), [complete HomeKit services](2026-12-14-homekit-hidden-services.md), [model resource lists](2026-12-13-aqara-dial-resource-list.md)
- A community test with the China-market panel, an M3 and an assigned bulb observed brightness reports from the bulb. A target value can result from several actions, and reaching a limit can hide further turns. That setup answers a separate question about controlling an assigned device. [Community test](https://github.com/absent42/Aqara-LANLink/issues/3#issuecomment-7680952476), [target routing](2026-12-14-panel-target-routing.md)

## When to revisit

Revisit the decision if Aqara documents support for this model and operating mode, or if someone supplies a reproducible local event from a stock EU panel with both directions distinguishable, no additional Aqara hub and no runtime internet. Record the firmware, setup and event fields. The existing diagnostic plan can be used to verify such a report. [Research handoff](../docs/research-handoff.md#read-only-diagnostic-plan), [architecture issue](https://github.com/ergo5/home-assistant-aqara-touchscreen-dial-v1-eu/issues/3)
