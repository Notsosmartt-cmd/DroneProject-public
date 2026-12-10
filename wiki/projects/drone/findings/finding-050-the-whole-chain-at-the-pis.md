---
title: >-
  Finding 50: The whole chain at the Pi's 320 px passes the video test once in three seeds
category: projects
tags: [drone, finding, audit]
node: finding
id: 50
number: 50
status: recorded
when: 22:52-23:02
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  The whole chain at the Pi's 320 px passes the video test once in three seeds
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 50: The whole chain at the Pi's 320 px passes the video test once in three seeds

*Section of the audit: I. Lock rule, render speed and the Pi (added 22:10 the same day).*

## What was found

**The whole chain at the Pi's 320 px passes the video test once in three seeds** (22:52-23:02). The fine-tuned detector of 49 with version 3.1 classifier seeds 1-3 at 320 px, replayed under both lock rules (`tools/audit/lock_search.py`): under the node's rule today every seed fails the back-view mark (worst clip 20-23% of its back-view time locked); under the per-second rule the worst back-view share is 94-100%, no wrong lock and no lock in the look-alikes-only clip, seed 2 passes all five marks, and seeds 1 and 3 take 3.9 s to lock again after the 9.7 s hidden stretch of `leave_return` (the mark is 2 s; seed 2: 0.9 s). Saved: `chain320.txt`.

## Record

| No. | Finding | Figure | Measured | Saved output | Judged against |
|---|---|---|---|---|---|
| 50 | Whole chain at 320 px, three seeds, both lock rules | per-second rule: 1 of 3 passes all marks, worst back 0.94, no wrong lock; node's rule today: 0 of 3 | 22:52-23:04 | `chain320.txt` | pass marks in `docs/VIDEO_TEST_PLAN.md` |

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
