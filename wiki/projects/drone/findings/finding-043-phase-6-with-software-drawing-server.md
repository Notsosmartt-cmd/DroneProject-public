---
title: >-
  Finding 43: Phase 6 with software drawing (`--server-software`)
category: projects
tags: [drone, finding, audit]
node: finding
id: 43
number: 43
status: recorded
when: 2026-12-08 18:47-18:49
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  Phase 6 with software drawing (--server-software)
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 43: Phase 6 with software drawing (`--server-software`)

*Section of the audit: H. Simulation: start-up fix, slow follow and phase 6 again (added 21:30 the same day).*

## What was found

**Phase 6 with software drawing (`--server-software`).** real-time factor 0.69-0.79; 2 stopped runs (a 2 s hide lasts about 2.9 s of real time against the 3 s stop), then stopped

## Record

- Flown: 18:47-18:49
- Saved output: `sim_phase6_software_drawing.txt`
- Judged against: real time is needed for the node's timers

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
