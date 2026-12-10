---
title: >-
  Finding 23: The set is small against its own spec
category: projects
tags: [drone, finding, audit]
node: finding
id: 23
number: 23
status: recorded
when: 2026-12-08 (the audit's day)
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  The set is small against its own spec
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 23: The set is small against its own spec

*Section of the audit: D. Model and data.*

## What was found

**The set is small against its own spec.** 431 training target crops (1,293 after the three-fold balance) against 20,000-25,000; 44 in val; 107 in test, of which fog 3, rain 4, snow 5, haze 9. The spec's coverage rule (30 target crops per heading, distance, light and scene cell) cannot be met at this size.

## Record

| No. | Finding | Figure | Measured | Saved output | Judged against |
|---|---|---|---|---|---|
| 23 | Training set size | 431 target crops (1,293 after balancing); 44 val; 107 test, of which fog 3, rain 4, snow 5, haze 9 | 16:37:36 | `data_splits.txt` | spec step 1 table: 20,000-25,000 target crops; point 4: 30 per cell |

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
