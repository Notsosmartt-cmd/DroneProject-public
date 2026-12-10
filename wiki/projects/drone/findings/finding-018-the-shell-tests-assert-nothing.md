---
title: >-
  Finding 18: The shell tests assert nothing
category: projects
tags: [drone, finding, audit]
node: finding
id: 18
number: 18
status: recorded
when: 2026-12-08 (the audit's day)
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  The shell tests assert nothing
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 18: The shell tests assert nothing

*Section of the audit: C. Flight code (`node/`).*

## What was found

**The shell tests assert nothing.** `fault_test.sh`, `vision_fault_test.sh`, `track_test.sh`, `vision_test.sh` and `pi_loop_test.sh` print results and exit 0 whatever happened; a pass is a person reading the output. A run that prints no log path drops out of the "N of M". Two unit tests can pass with zero iterations (`test_main.cpp:635-652, 676-696`).

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
