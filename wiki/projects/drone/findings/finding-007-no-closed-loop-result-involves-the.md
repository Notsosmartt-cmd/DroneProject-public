---
title: >-
  Finding 7: No closed-loop result involves the shirt classifier
category: projects
tags: [drone, finding, audit]
node: finding
id: 7
number: 7
status: recorded
when: 2026-12-08 (the audit's day)
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  No closed-loop result involves the shirt classifier
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 7: No closed-loop result involves the shirt classifier

*Section of the audit: B. The passes are softer than they read.*

## What was found

**No closed-loop result involves the shirt classifier.** `node/config/sim.conf` sets `identity = colour` with a fixed hue of 225 degrees and an empty `classifier_model`. The only other figure in the world is green (`sim/gazebo/make_world.py`), so there is no blue look-alike and no print. The classifier's one run in the node is the 45-second hover smoke test in `docs/SIM_SETUP.md`.

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
