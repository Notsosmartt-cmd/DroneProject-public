---
title: >-
  Finding 14: One missed frame hands the lock to a rival
category: projects
tags: [drone, finding, audit]
node: finding
id: 14
number: 14
status: recorded
when: 2026-12-08 (the audit's day)
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  One missed frame hands the lock to a rival
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 14: One missed frame hands the lock to a rival

*Section of the audit: C. Flight code (`node/`).*

## What was found

**One missed frame hands the lock to a rival** (`lock.cpp:55-77`, called at `pipeline.cpp:331`). When the locked track has no box in a frame and another track holds evidence at or above the lock-on score, the lock moves in that frame and stays. The third column of the table in finding 4 is this rule.

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
