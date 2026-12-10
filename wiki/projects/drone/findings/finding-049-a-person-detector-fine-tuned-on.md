---
title: >-
  Finding 49: A person detector fine-tuned on renders finds the far and fogged target at the Pi's 320 px
category: projects
tags: [drone, finding, audit]
node: finding
id: 49
number: 49
status: recorded
when: 2026-12-08 (the audit's day)
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  A person detector fine-tuned on renders finds the far and fogged target at the Pi's 320 px
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 49: A person detector fine-tuned on renders finds the far and fogged target at the Pi's 320 px

*Section of the audit: I. Lock rule, render speed and the Pi (added 22:10 the same day).*

## What was found

**A person detector fine-tuned on renders finds the far and fogged target at the Pi's 320 px** (training 22:28-22:35, video test 22:36-22:41, Pi 22:43). YOLO11n trained single-class on version 3.1 batch `a`'s training stills (`sim/shirt_render/train_detector.py`, 416 px, 40 epochs, from the stock weights; validation precision 0.956, recall 0.909). On video test set 1 at 320 px with perfect classifier labels (`tools/audit/det_video.sh`, `recall_by_distance.py`): target found in 99% of visible frames at 8-10 m and 98% at 10-12 m against the stock detector's 74% and 83%; 100% in walk_away_fog against 6%; all five pass marks against two. On the Pi: 9.94 frames a second, median 98.6 ms, against 9.25 and 106.5 ms for the stock weights. Finding 9 is answered on the simulated test; the clips are renders like the training stills, so a real camera may differ. Saved: `tools/audit/results/2026-12-08/pi_detector_timing.json`; runs in `sim/shirt_render/runs/audit/det_v31ft416_320/` (git-ignored).

## Record

| No. | Finding | Figure | Measured | Saved output | Judged against |
|---|---|---|---|---|---|
| 49 | Fine-tuned detector on the video test at 320 px, perfect labels | target found 99% (8-10 m), 98% (10-12 m), 100% fog; stock 74%, 83%, 6% | 22:36-22:41 | `sim/shirt_render/runs/audit/det_v31ft416_320/` (git-ignored) | roadmap step 14's exit (90% at 8-12 m) |
| 49 | Fine-tuned detector on the Pi at 320 px | 9.94 frames a second, median 98.6 ms | 22:43 | `pi_detector_timing.json` | the Stage 0 speed gate |

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
