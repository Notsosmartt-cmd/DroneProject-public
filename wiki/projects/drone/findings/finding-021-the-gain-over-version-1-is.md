---
title: >-
  Finding 21: The gain over version 1 is real; its size is not settled
category: projects
tags: [drone, finding, audit]
node: finding
id: 21
number: 21
status: recorded
when: 2026-12-08 (the audit's day)
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  The gain over version 1 is real; its size is not settled
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 21: The gain over version 1 is real; its size is not settled

*Section of the audit: D. Model and data.*

## What was found

**The gain over version 1 is real; its size is not settled.**

| | Version 1 (0.87) | Version 3.1, saved model | Version 3.1, five more seeds |
|---|---|---|---|
| Real crops accepted, all 253 | 68.4% | 80.2% | 75.9-84.2% |
| Real fronts (94) | 98.9% | 94.7% | 92.6-98.9% |
| Real sides (65) | 76.9% | 84.6% | 70.8-90.8% |
| Real backs (69) | 20.3% | 49.3% | 39.1-58.0% |
| Threshold picked on val | | 0.30 | 0.07-0.29 |
| Version 3.1 test: targets found | 81.3% | 89.7% | 85.0-94.4% |
| Version 3.1 test: not target accepted | 3.9% | 2.0% | 0.9-2.3% |
| Version 3.1 test: can't tell called target | 17.6% | 6.9% | 6.3-24.5% |

## Record

| No. | Finding | Figure | Measured | Saved output | Judged against |
|---|---|---|---|---|---|
| 21 | Spread over six trainings of one recipe | real crops accepted 75.9-84.2%; backs 39.1-58.0%; test targets found 85.0-94.4% | 16:38:24; 11:15-11:20 | same two | recipe `sim/shirt_render/recipes/cls_v3.1_a.json` |

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
