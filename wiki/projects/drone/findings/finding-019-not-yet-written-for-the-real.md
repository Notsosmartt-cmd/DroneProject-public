---
title: >-
  Finding 19: Not yet written for the real aircraft:
category: projects
tags: [drone, finding, audit]
node: finding
id: 19
number: 19
status: recorded
when: 2026-12-08 (the audit's day)
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  Not yet written for the real aircraft:
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 19: Not yet written for the real aircraft:

*Section of the audit: C. Flight code (`node/`).*

## What was found

**Not yet written for the real aircraft:** a camera source (the node reads `gazebo`, `network` or `video` frames only); a parameter file for the Pixhawk (the Hold-on-offboard-loss settings exist only in `sim/gazebo/params/sitl.params`, and its `COM_RCL_EXCEPT 4` must not reach the aircraft); a flight config.

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
