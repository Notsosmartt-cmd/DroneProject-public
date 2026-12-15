---
title: >-
  Finding 157: The node reads a sideways camera as well as an upright one
category: projects
tags: [drone, finding, audit]
node: finding
id: 157
number: 157
status: recorded
sources:
  - "conversation"
created: 2026-12-12T16:59:09Z
updated: 2026-12-12T16:59:09Z
summary: >-
  The node reads a sideways camera as well as an upright one
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-12
---

# Finding 157: The node reads a sideways camera as well as an upright one

*2026-12-12 11:45-12:00. Problem F10. The same rendered clips were cut to the mounted camera's tall shape and played through the node twice: upright, and turned as the rolled sensor delivers them with `camera_roll_deg = 90`.*

## What was measured

Four close-follow clips (one person, a close crossing, a turn back, a group), 390 pictures each, with the node's own detector on the PC:

| Detector input | Same number of people found | Same lock | Boxes apart, 95% of the time under | Shirt scores apart, 95% of the time under |
|---|---|---|---|---|
| 320 | 100% | 100% | under 1 px (logged in whole pixels) | 0.00 |
| 640 | 100% | 99-100% | 1 px | 0.04 |

On the Pi with the real camera, the turned detector on the chip, `camera_roll_deg = 90` and the ground speed on: 14.0 results a second over 40 s, the Pi 26% busy, 18.5 ms a ground-speed picture.

## What this does not show

- **Nobody was in view of the Pi's camera**, so the real camera's boxes have not been checked on a person there, nor the shirt checks' time.
- These clips used the node's own detector, not the chip's 8-bit one.
- No flight yet: the rolled follow (6 flights, set `rolled`) is queued.

## Record

- `tools/audit/roll_compare.py tools/audit/results/2026-12-12/roll/log`. The clips (3.1 GB) were deleted after the run.
- Code: `node/src/vision/camera_roll.hpp`, `pipeline.cpp`; settings `camera_roll_deg` (0 unless set) and `camera_sim_roll` (the simulator's upright picture is turned first). 99 unit tests pass.

## Leads to

[[projects/drone/problems/F10-the-node-cannot-read-a-camera-rolled|F10]], step 5 of [[projects/drone/plan/turned-detector]].
