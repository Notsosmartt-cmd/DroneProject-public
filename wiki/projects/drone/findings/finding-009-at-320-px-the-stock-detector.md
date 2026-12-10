---
title: >-
  Finding 9: At 320 px the stock detector loses the target
category: projects
tags: [drone, finding, audit]
node: finding
id: 9
number: 9
status: recorded
when: 2026-12-08 (the audit's day)
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  At 320 px the stock detector loses the target
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 9: At 320 px the stock detector loses the target

*Section of the audit: B. The passes are softer than they read.*

## What was found

**At 320 px the stock detector loses the target.** The Pi-in-the-loop flights used the float detector at 320 px; the video test was scored at 416, 640 and 1280. At 320 px on video test set 1 the detector finds the target in 77.6% of visible frames (5.6% in walk_away_fog, 41.6% in walk_away, 71.2% in back_hold), against 90% at 416 and 98% at 1280. With perfect labels the set passes 2 of 5 marks and holds the lock 86.8% of the time, with three wrong-lock events from track mix-ups; with the version 3.1 model 2 of 5 and 81.1%. In walk_away the target is 8.6-12.5 m from the camera (`docs/VIDEO_TEST_PLAN.md`). Gazebo does not show this: its plain figures on a flat lawn are found in 93-99% of frames at 320 px (`docs/SIM_PLAN.md`, phase 6).

## Record

| No. | Finding | Figure | Measured | Saved output | Judged against |
|---|---|---|---|---|---|
| 9 | Stock detector at 320 px, video test set 1 | target found in 77.6% of visible time; walk_away_fog 5.6%, walk_away 41.6%; 2 of 5 pass marks with perfect labels and with the version 3.1 model | 11:22 and 11:25 | `earlier_runs/video_test_320px_oracle_summary.json`, `..._v31a_summary.json` | pass marks in `docs/VIDEO_TEST_PLAN.md` |

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
