---
title: >-
  Finding 26: Known render faults still in the pool
category: projects
tags: [drone, finding, audit]
node: finding
id: 26
number: 26
status: recorded
when: 2026-12-08 (the audit's day)
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  Known render faults still in the pool
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 26: Known render faults still in the pool

*Section of the audit: D. Model and data.*

## What was found

**Known render faults still in the pool.** Dark fog colour in 56 train and val stills and 107 test stills (kept, `pool.json`); 94 test stills excluded for speckle.

## Record

| No. | Finding | Figure | Measured | Saved output | Judged against |
|---|---|---|---|---|---|
| 26 | Dark fog colour | 56 train and val stills, 107 test stills, kept in the pool; effect on results not yet compared by sky | recorded 2026-12-05; read 16:39 | the pool's `pool.json` (`known_faults`) | the pool's own fault record |
| 26 | Speckle from the scenes' own haze boxes | 94 test stills, excluded | recorded 2026-12-05; read 16:39 | `pool.json`, `batches/a/batch.json`, `batches/a/excluded_stills.json` | |

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
