---
title: >-
  Finding 150: At 22 degrees every place tried holds and 2.5 m behind at 2.0 m up is among the best
category: projects
tags: [drone, finding, audit]
node: finding
id: 150
number: 150
status: recorded
sources:
  - "conversation"
created: 2026-12-12T10:53:38Z
updated: 2026-12-12T10:53:38Z
summary: >-
  At 22 degrees every place tried holds and 2.5 m behind at 2.0 m up is among the best
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-12
---

# Finding 150: At 22 degrees every place tried holds and 2.5 m behind at 2.0 m up is among the best

*2026-12-12 01:16-05:45, round `tilt22`, 40 flights of 100 s: the camera turned upright, 22 degrees down ([[projects/drone/findings/finding-148-a-card-and-string-measurement-puts|finding 148]]), the tracker fix on ([[projects/drone/findings/finding-145-the-early-losses-are-the-tracker|finding 145]]), the Pi's detector, a picture every 0.13 s with 0.2 s of added delay. **That is faster than the Pi manages with everything running** ([[projects/drone/findings/finding-149-with-everything-running-the-pi-sees|finding 149]]), so the numbers are a best case. Problems F13 and S15.*

## What was found

All 40 flights ran their 100 s. Two flights a cell; in band (within 0.7 m of the set distance) / nearest in either flight:

| Lens up, behind | GPS on | GPS off, on the ground speed |
|---|---|---|
| 1.6 m, 2.5 m | 78% / 1.08 m | 73% / 1.11 m |
| 1.8 m, 2.5 m | 78% / 1.10 m | 77% / 1.15 m |
| 1.8 m, 2.75 m | 77% / 1.11 m | 61% / **0.80 m** |
| 1.8 m, 3.0 m | 75% / 1.25 m | 67% / 1.24 m |
| 2.0 m, 2.25 m | 71% / 1.04 m | 67% / 1.05 m |
| **2.0 m, 2.5 m (the goal)** | **76% / 1.10 m** | **71% / 1.11 m** |
| 2.0 m, 2.75 m | 76% / 1.17 m | 55% / **0.70 m** |
| 2.0 m, 3.0 m | 72% / 1.27 m | 63% / 1.19 m |
| 2.2 m, 2.5 m | 76% / 1.10 m | 68% / 1.11 m |
| 2.2 m, 3.0 m | 68% / 1.13 m | 50% / **0.70 m** |

- The feet are in the picture in 92-98% of the readings (67-78% at the places that held with the level camera), and the close misreads are gone (mean error within 0.05 m).
- **2.5 m behind at 1.8 to 2.0 m up is the place:** as good in band as any and over 1.0 m with and without GPS. 2.25 m gives up band for nothing.
- With GPS off three places came under 1.0 m, both flights each: not explained, and not the misreads.
- Ground speed error 0.04-0.08 m/s.

## Record

- `sim/flights/places/tilt22/`, `tools/audit/results/follow_places/tilt22.csv`.

## Leads to

[[projects/drone/problems/F13-the-level-camera-cuts-off-the-feet|F13]], [[projects/drone/problems/S15-the-simulated-camera-is-not-the-one|S15]]; the owner's choice of place.
