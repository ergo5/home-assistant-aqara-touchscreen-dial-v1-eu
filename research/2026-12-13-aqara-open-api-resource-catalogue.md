# Aqara Open Platform resource catalogue — 2026-12-13

## Question

Does Aqara's own Open Platform define any device resource for `lumi.switch.acn053`, in particular a rotation resource that a Home Assistant integration could subscribe to?

## Method

Registered a developer account on the Aqara Developer Platform and created the default project application. Region: Europe (`https://open-ger.aqara.com/v3.0/open/api`). Authorization used the documented `config.auth.getAuthCode` and `config.auth.getToken` intents for the owner's own Aqara account, with a short-lived token (1 h). Requests were signed with the documented MD5 rule over `Appid`, `Keyid`, `Nonce`, `Time` plus the App Key.

All calls were read-only catalogue queries (`query.resource.info`). No device was controlled, no linkage or push configuration was created, and no home network or Home Assistant resource was contacted. Credentials, tokens and verification codes are not recorded here.

## Result

Signature validation succeeded. The `Keyid` must be sent in its console form with the `K.` prefix; without the prefix the platform returns code 106 (`invalid sign`).

| Model | Product | Resources returned (Europe server) |
| --- | --- | --- |
| `lumi.switch.n1aeu1` | Smart Wall Switch H1 EU, single rocker | 6 |
| `lumi.plug.maeu01` | Smart Plug T1 EU | 11 |
| `lumi.switch.acn053` | Touchscreen Dial V1 | **0** |
| `lumi.switch.rkna01` | Smart Knob H1 (with neutral) | **0** |
| `lumi.gateway.acn012` | Hub M3 | **0** |

The console's own Device Resource catalogue for the Europe server shows 101 models and no entry for `lumi.switch.acn053`. A device list request returned HTTP-level code 403 and was not pursued.

## Interpretation

The non-empty results for two EU wall switches and a plug show that the query, signature and authorization were working. The empty result for the dial therefore means **the European Open Platform exposes no resource definition for this model**, not that the device cannot rotate.

The control cases make this concrete: `lumi.switch.rkna01` is Aqara's wired Smart Knob H1, a product whose rotation is documented by third-party integrations, and it also returns zero resources on the Europe server. `lumi.gateway.acn012` (Hub M3) behaves the same. The European catalogue simply does not cover these products, so their resources cannot be read through this endpoint.

Correction added the same day: the inference drawn from `lumi.switch.rkna01` above was invalid. The catalogue is server-scoped, and the Smart Knob H1 **is** defined on the China Mainland server, where it declares nine rotation resources. The vendor's real model definition for the dial, read on that server, is recorded in [Official resource lists](2026-12-13-aqara-dial-resource-list.md): it contains no rotary resource at all. The Europe-server finding in this record stands on its own; the control argument does not.

## Consequences for the project

- The Aqara cloud Open API is not a usable route to dial rotation on the owner's EU account: no resource identifiers exist to poll or subscribe to, and message push delivers only subscribed resources.
- The same applies to cloud-based community integrations for this model: they can only work from their own hard-coded tables, not from a catalogue lookup. A China-region key was not tested because the console issues region-scoped keys and the project key is valid for Europe.
- The rotation evidence that remains reachable is local: the firmware analysis already recorded, and an owner-authorized live observation of the dial while turning it.
- A possible follow-up inside the same platform is a support request asking whether Aqara intends to publish `acn053` resources in the European catalogue.

## Limits

The account was authorized by the owner for this research step. The token expired after one hour and was not stored. Only the Europe server was queried, so this record says nothing about the China catalogue contents.
