---
title: >-
  Finding 25: No audit record for version 3.1
category: projects
tags: [drone, finding, audit]
node: finding
id: 25
number: 25
status: recorded
when: 2026-12-08 (the audit's day)
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  No audit record for version 3.1
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 25: No audit record for version 3.1

*Section of the audit: D. Model and data.*

## What was found

**No audit record for version 3.1.** `docs/DATA_POOLS.md` rule 7 asks for the label and near-copy audits before training; the version 3.1 manifest records checks by eye only, and `learning_curve/` holds no version 3.1 output. The quoted distance to real crops (KID 0.120) belongs to withdrawn version 3.

## Record

| No. | Finding | Figure | Measured | Saved output | Judged against |
|---|---|---|---|---|---|
| 25 | Audit record for version 3.1 | none: nothing written to `sim/shirt_render/learning_curve/` after 2026-12-04 10:51 (withdrawn version 3); the cleanlab, FiftyOne and k-fold logs are version 1 only; batch `a` records checks by eye | read 16:39 | folder listing; `batches/a/batch.json` ("checked") | `docs/DATA_POOLS.md` rule 7; spec points 5, 6 and 9 |

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
