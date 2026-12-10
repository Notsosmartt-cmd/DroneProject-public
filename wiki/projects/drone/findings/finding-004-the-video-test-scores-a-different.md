---
title: >-
  Finding 4: The video test scores a different lock rule from the node
category: projects
tags: [drone, finding, audit]
node: finding
id: 4
number: 4
status: recorded
when: 2026-12-08 (the audit's day)
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  The video test scores a different lock rule from the node
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 4: The video test scores a different lock rule from the node

*Section of the audit: B. The passes are softer than they read.*

## What was found

**The video test scores a different lock rule from the node.** `sim/shirt_render/video_eval.py` keeps a Python copy of lock-and-remember with no cap on the evidence score. The node (`node/src/vision/lock.cpp`) clamps evidence to +-8 and doubles a frame's weight at low frame rates; both were added on 2026-12-05 and 2026-12-06, after the video runner was written. With the cap, two confident "not target" answers in a row take a lock from +8 to the -3 drop. Replaying the saved runs with the node's arithmetic:

| Run | As scored | With the node's cap and frame weight | Plus the node's takeover of an empty track |
|---|---|---|---|
| Perfect labels, 1280 px | 5 of 5, 99.6% locked | 5 of 5, 99.6% | 5 of 5 |
| Version 3.1, 1280 px | 5 of 5, 99.3% | 4 of 5, 90.8% | 4 of 5 |
| Version 3.1, 416 px | 4 of 5, 91.7% | 4 of 5, 84.1% | 3 of 5, three wrong locks (0.66 s) |
| Version 3.1, 416 px at 5 fps | 4 of 5, 93.7% | 4 of 5, 84.9% | 4 of 5 |
| Version 1, 1280 px | 4 of 5, 96.9% | 4 of 5, 90.8%; wrong-lock time 0.07 to 1.13 s | 4 of 5 |

Version 3.1 at 1280 px, back-view hold per clip with the cap: orbit 18.6% (two drops), tree_hide 23.1%, walk_away 36.8%, leave_return 72.0%, walk_away_fog 90.8%, the other six 100%. In walk_away 6 of 133 can't-tell frames were answered "not target", and that was enough. This is a Python copy of the node's evidence arithmetic over the video test's own tracks, not the node itself.

## Record

| No. | Finding | Figure | Measured | Saved output | Judged against |
|---|---|---|---|---|---|
| 4 | Video test with the node's evidence cap | version 3.1 at 1280 px: 5 of 5 to 4 of 5; locked 99.3 to 90.8%; worst back hold 18.6% | 16:38:53 | `lock_replay.txt`, `lock_detail.txt` | `node/src/vision/lock.cpp` against `sim/shirt_render/video_eval.py` |

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
