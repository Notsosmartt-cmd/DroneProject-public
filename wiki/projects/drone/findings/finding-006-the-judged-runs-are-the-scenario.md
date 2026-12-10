---
title: >-
  Finding 6: The judged runs are the scenario the parameters were tuned on
category: projects
tags: [drone, finding, audit]
node: finding
id: 6
number: 6
status: recorded
when: 2026-12-08 (the audit's day)
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  The judged runs are the scenario the parameters were tuned on
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 6: The judged runs are the scenario the parameters were tuned on

*Section of the audit: B. The passes are softer than they read.*

## What was found

**The judged runs are the scenario the parameters were tuned on.** `docs/SIM_SETUP.md` records the sets in order: phase 6 gave 6 of 10, a fix, then 10 of 10; phase 8 gave 5 of 10, 8 of 10, then 10 of 10. The hiding box was narrowed from 1.2 m to 0.7 m after it hid the target from the detector for longer than the 3 s timeout (`sim/gazebo/make_world.py`). One counted pass (`run_20261205_134712`) spent 3.00 s without the target against the 3.0 s stop. The 41 hides are two geometries repeated.

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
