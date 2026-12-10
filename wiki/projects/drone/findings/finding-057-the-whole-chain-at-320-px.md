---
title: >-
  Finding 57: The whole chain at 320 px with version 3.2 classifiers: back views held in every seed under the per-second rule
category: projects
tags: [drone, finding, audit]
node: finding
id: 57
number: 57
status: recorded
when: 07:58-08:18
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  The whole chain at 320 px with version 3.2 classifiers: back views held in every seed under the per-second rule
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 57: The whole chain at 320 px with version 3.2 classifiers: back views held in every seed under the per-second rule

*Section of the audit: I. Lock rule, render speed and the Pi (added 22:10 the same day).*

## What was found

**The whole chain at 320 px with version 3.2 classifiers: back views held in every seed under the per-second rule** (07:58-08:18). Fine-tuned detector (49), version 3.2 seeds 1-3: per-second rule, worst back-view share 100% in all three, no wrong lock, seed 1 passes all five marks, seeds 2 and 3 miss only the re-lock after the 9.7 s hidden stretch; the node's per-frame rule: back views fail in all three (worst 4-45%). Version 3.1 in the same test (50): 1 of 3, worst back 94-100%. Saved: `results/2026-12-09/chain320_v32.txt`.

## Record

| No. | Finding | Figure | Measured | Saved output | Judged against |
|---|---|---|---|---|---|
| 57 | Whole chain at 320 px, version 3.2 seeds 1-3 | per-second: 1 of 3 all marks, worst back 1.00; per-frame: 0 of 3 | 2026-12-09 07:58-08:18 | `results/2026-12-09/chain320_v32.txt` | pass marks in `docs/VIDEO_TEST_PLAN.md` |

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
