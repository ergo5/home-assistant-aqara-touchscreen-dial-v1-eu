# Research notes

Record dated observations, exact model/firmware, source links, methods and sanitized results here. Separate confirmed facts from hypotheses. Do not upload proprietary firmware, unredacted captures, secrets or private network details.

- [2026-12-14 — local rotary feasibility decision and Aqara reply](2026-12-14-local-rotary-decision.md)
- [2026-12-14 — ResourceSpace and click reports](2026-12-14-resource-space.md)
- [2026-12-12 — local service reconnaissance](2026-12-12-service-reconnaissance.md) — port surface, ARP behaviour, LANLink probe results, HA-session observation and next decode routes.
- [2026-12-13 — firmware control comparison](2026-12-13-firmware-control-comparison.md) — checked Dial V1 and non-dial Panel Switch S100 images; records shared rotation-related strings and the unavailable Smart Knob H1 binary.
- [2026-12-13 — firmware rotation trace](2026-12-13-firmware-lan-trace.md) — signed input inside the panel interface, lighting profiles and the limits of the generic resource mappings.
- [2026-12-13 — panel command path](2026-12-13-panel-command-path.md) — internal target writes, the switch-icon control case, source attribution and the conditional `20.5.85` report.
- [2026-12-14 — panel target routing](2026-12-14-panel-target-routing.md) — how the Dial and S100 consume `20.5.85`, when the Dial can use CoAP over UDP and what to measure on a target.
- [2026-12-14 — panel configuration](2026-12-14-panel-configuration.md) — where `add_subscribe` comes from, which resource it tracks and how LAN subscription handling differs.
- [2026-12-13 — Aqara Open Platform resource catalogue](2026-12-13-aqara-open-api-resource-catalogue.md) — authorized read-only lookup: the Europe server defines no resources for `acn053`; its control argument was corrected the same day by the China-server reading below.
- [2026-12-13 — Aqara official resource lists and firmware cross-check](2026-12-13-aqara-dial-resource-list.md) — the dial declares 19 resources with no rotation entry, the Smart Knob H1 declares nine rotary resources, and every rotation literal in the archived firmware also occurs in a knob-less panel image.
- [2026-12-13 — offline port attribution and live capture](2026-12-13-live-capture-port-analysis.md) — unresolved listener ownership, a possible timing correlation on an external connection and the limits of passive traffic measurements.
