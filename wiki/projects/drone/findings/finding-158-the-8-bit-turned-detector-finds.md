---
title: >-
  Finding 158: The 8-bit turned detector finds people sideways as well as the stock one upright
category: projects
tags: [drone, finding, audit]
node: finding
id: 158
number: 158
status: recorded
sources:
  - "conversation"
created: 2026-12-12T17:00:30Z
updated: 2026-12-12T17:00:30Z
summary: >-
  The 8-bit turned detector finds people sideways as well as the stock one upright
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-12
---

# Finding 158: The 8-bit turned detector finds people sideways as well as the stock one upright

*2026-12-12 11:32-12:00, on the PC with the chip's 8-bit models. Problem D11, step 3 of [[projects/drone/plan/turned-detector]].*

## What was measured

312 pictures (every tenth) from the eight clips of video test set 2, cut to the mounted camera's tall shape, score 0.25. A person is found when a box overlaps the wearer's visible box by 0.3.

| 8-bit detector | Pictures | Wearer found | False boxes per 100 pictures |
|---|---|---|---|
| Turned | sideways | 99.7% | 3.2 |
| Stock | upright | 99.7% | 5.4 |

Seven clips are at 100% with both; the far one (`walk_away_9`) is at 97% with both. The marks were within 5 points of the stock one upright and at least 90%: **passed**.

The false boxes differ by about 7 in 312 pictures; do not read that as the turned one being better.

## What this does not show

- Rendered clips without the camera's look; that score and the real footage with 8 bits are running.
- The PC runs the converted model; the chip itself has been timed (14 a second) but has not been scored on these pictures.

## Record

- `tools/audit/results/2026-12-12/turned_detector_8bit.json`; `tools/imx500/score_turned.py --stride 10`.

## Leads to

[[projects/drone/problems/D11-the-cameras-own-detector-sees-people-sideways|D11]]; step 6 of the plan still waits for step 5's rolled follow.
