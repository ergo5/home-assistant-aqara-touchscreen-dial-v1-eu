# Roadmap

## Phase 0 — Research (current)
- [ ] Verify device identity and supported transports.
- [ ] Audit existing Matter, Zigbee, LANLink, SDK and firmware references.
- [ ] Document current HA entities and observed limitations.
- [ ] Establish a reproducible, privacy-preserving local event diagnostic procedure.

## Phase 1 — Feasibility
- [ ] Demonstrate local rotary events in both directions and button events.
- [ ] Identify supported transport and document setup requirements.
- [ ] Verify operation without internet and without an additional Aqara hub.
- [ ] Publish decision record; if infeasible, document limitations instead of inventing an implementation.

## Phase 2 — Integration
- [ ] Implement async transport, config flow, event entities and reconnect handling.
- [ ] Test event accuracy, latency, duplicate suppression and failures.
- [ ] Validate with real hardware and supported HA versions.

## Phase 3 — Distribution
- [ ] Installation and troubleshooting documentation.
- [ ] CI, tests and release workflow.
- [ ] HACS metadata and compatibility checks; release only after validation.
