---
title: >-
  Finding 28: Nothing has moved sideways or forward
category: projects
tags: [drone, finding, audit]
node: finding
id: 28
number: 28
status: recorded
when: 2026-12-08 (the audit's day)
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  Nothing has moved sideways or forward
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 28: Nothing has moved sideways or forward

*Section of the audit: E. Simulation against the real flight.*

## What was found

**Nothing has moved sideways or forward.** `forward_enabled = false`; the review counted no non-zero forward command in 226,256 logged rows. There is no wind in either world. Slow follow, camera pitch and roll, and holding position in wind are untested.

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
