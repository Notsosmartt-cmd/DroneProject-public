---
title: >-
  Finding 17: Smaller items from the review:
category: projects
tags: [drone, finding, audit]
node: finding
id: 17
number: 17
status: recorded
when: 2026-12-08 (the audit's day)
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  Smaller items from the review:
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 17: Smaller items from the review:

*Section of the audit: C. Flight code (`node/`).*

## What was found

**Smaller items from the review:** NaN passes every cap (`controller.cpp`, `altitude_hold.cpp`); unknown or misspelt config keys are accepted silently, and a misspelt `source` falls back to the scripted sweep; errors are normalised with the config image size, not the frame's (`pipeline.cpp:347-349`); SIGHUP, SIGPIPE or an uncaught exception end the process with no Hold request.

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
