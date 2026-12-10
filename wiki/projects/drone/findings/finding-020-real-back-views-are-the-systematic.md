---
title: >-
  Finding 20: Real back views are the systematic failure
category: projects
tags: [drone, finding, audit]
node: finding
id: 20
number: 20
status: recorded
when: 2026-12-08 (the audit's day)
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  Real back views are the systematic failure
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 20: Real back views are the systematic failure

*Section of the audit: D. Model and data.*

## What was found

**Real back views are the systematic failure** (by video and crop in finding 34). The saved version 3.1 model calls 26 of 69 real back views "not target"; over five more trainings of the same recipe with other seeds the count is 23-41. On the rendered test split the target seen from behind is called "not target" in 16 of 90 crops. With the node's capped rule (finding 4) these answers drop the lock.

## Record

| No. | Finding | Figure | Measured | Saved output | Judged against |
|---|---|---|---|---|---|
| 20 | Real back views called "not target" | saved model 26 of 69; five more trainings 23, 23, 29, 37, 41 | 16:38:24; trainings 11:15-11:20 | `classifier_rescore.txt`; `earlier_runs/seed1.json` to `seed5.json` | pool `real_2026-12-03` in `sim/shirt_render/data_pools.json`; reported figures in [[references/drone-data-versions]] |
| 20 | Rendered target seen from behind (test split) | of 90: 54 can't tell, 20 target, 16 not target | 16:40:58 | `classifier_spec_limits.txt` | label rule in the pool's `pool.json`: a plain back is "can't tell" |

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
