---
title: >-
  Finding 174: The portrait camera finished five matched crossing runs
category: projects
tags: [drone, finding, audit]
node: finding
id: 174
number: 174
status: recorded
when: 2026-12-12
sources:
  - "conversation"
created: 2026-12-13T04:33:16Z
updated: 2026-12-13T04:33:16Z
summary: >-
  The portrait camera finished five matched crossing runs
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-13
---

# Finding 174: The portrait camera finished five matched crossing runs

## What was found

Switching to the as-built upright portrait camera preserved completion in the normal course and improved completion in the crossing course for seeds 11–15. Both profiles captured and scored all planned runs. All ten pairs matched on measured inputs outside the camera package.

| Course and profile | Finished | Fully framed and visible, full follow | Fully framed and visible, 12–18 s |
|---|---:|---:|---:|
| Normal landscape | 5/5 | 7,052/8,349 (84.5%) | 774/774 (100%) |
| Normal portrait | 5/5 | 7,397/7,991 (92.6%) | 783/783 (100%) |
| Crossing landscape | 3/5 | 4,845/7,482 (64.8%) | 619/822 (75.3%) |
| Crossing portrait | 5/5 | 5,791/7,977 (72.6%) | 594/804 (73.9%) |

Denominators are received vision frames and include 473 landscape and 262 portrait crossing frames without bridge truth in the full window. The two early landscape stops change the duration of the full-window comparison. Each portrait crossing had three logged interruptions, with recovery in 3.70–4.40 s. Crossing engagement times were 20.52–22.27 s in landscape and 21.32–22.49 s in portrait, measured on each run's controller clock. Minimum horizontal separations were 0.026 m and 0.021 m respectively. They describe horizontal projection without verifying clearance.

## Record

[[projects/drone/rounds/R035-compare-the-as-built-camera-with-the|R035]] used the same controller build and routes with the landscape and as-built profiles. The full comparison and each interruption's timestamped projection are in `sim/flights/s20_full_camera_pairs.json` and `sim/flights/s20_all_crossing_projection.json`. Five matched seeds give one screening result for the camera package. The trajectories and camera frames in each run are correlated.

## Leads to

Use the portrait setup for [[projects/drone/problems/S21-verify-matched-clear-and-occluded-gazebo-visibility|S21]] and keep both profiles' captures as regression inputs.
