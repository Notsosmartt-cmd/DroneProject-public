---
title: >-
  Finding 44: A lock rule that holds back views without wrong locks exists, in replay
category: projects
tags: [drone, finding, audit]
node: finding
id: 44
number: 44
status: recorded
when: 21:45-21:55, `tools/audit/lock_search.py`
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  A lock rule that holds back views without wrong locks exists, in replay
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 44: A lock rule that holds back views without wrong locks exists, in replay

*Section of the audit: I. Lock rule, render speed and the Pi (added 22:10 the same day).*

## What was found

**A lock rule that holds back views without wrong locks exists, in replay** (21:45-21:55, `tools/audit/lock_search.py`). The classifier answers saved frame by frame in video-test runs were replayed under 612 rules (216 coarse and 288 finer on the 15 seed-model runs, 108 asymmetric on all 26 runs). Counting evidence per second of answers (4 units a second) instead of per frame, with the cap at 20, a frame's log-odds clipped to +3 / -1.5 and the drop at -6, held every back view of the 15 v3.1 model runs (five 128 px seeds, five relabelled, five 192 px) with no wrong lock and no lock in the look-alikes-only clip; the node's rule passed none of them. On the 11 older runs it was not chosen on, it passes v3.1 and perfect labels at 1280 px; at 416 and 640 px perfect labels fail the same marks, so those are the detector's. Faster gathering of "target" than of "not target" evidence locked onto a look-alike, so it was left out. Cost: a wrong lock needs about 4.3 s of steady clear "not target" answers to drop (today about 0.1-0.4 s). It is in the node as a config switch, default unchanged (`evidence_mode = per_second`; 61 unit tests, 638 checks pass); the Gazebo sets with it are still owed. The replay uses the video test's own tracks, not the node's tracker.

## Record

| No. | Finding | Figure | Measured | Saved output | Judged against |
|---|---|---|---|---|---|
| 44 | Lock rules replayed on saved video-test runs | per-second evidence (4 a second, cap 20, clip +3 / -1.5, drop -6): 15 of 15 seed-model runs pass all five marks, no wrong lock; the node's rule 0 of 15 | 21:45-21:55 | `sim/shirt_render/runs/audit/lock_search.json` (git-ignored); the rule is in `node/src/vision/lock.cpp` behind `evidence_mode` | pass marks in `docs/VIDEO_TEST_PLAN.md` |

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
