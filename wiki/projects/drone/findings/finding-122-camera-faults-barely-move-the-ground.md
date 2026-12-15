---
title: >-
  Finding 122: Camera faults barely move the ground-flow velocity on the follow course
category: projects
tags: [drone, finding, audit]
node: finding
id: 122
number: 122
status: recorded
sources:
  - "conversation"
created: 2026-12-11T15:30:50Z
updated: 2026-12-11T15:30:50Z
summary: >-
  Camera faults barely move the ground-flow velocity on the follow course
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-11
---

# Finding 122: Camera faults barely move the ground-flow velocity on the follow course

*2026-12-11 10:45-11:30, software test 5 of [[projects/drone/plan/ground-flow-velocity-proposal|the ground-flow proposal]] (problem F9), on the grass follow recording of test 2: each fault injected into the recorded frames, or into the attitude's timing, on its own (`tools/ground_flow/gazebo_test2.py --chain`, 0.3 s spans, every sixth frame as a start).*

## What was found

| fault | pairs with an estimate | error over 0.6 m/s, mean / p90 (m/s) |
|---|---|---|
| none (test 2) | 99% | 0.006 / 0.008 |
| blur 1.5 px / 3 px | 99% / 100% | 0.006 / 0.008-0.009 |
| noise 4 / 10 levels of 255 | 99% | 0.006 / 0.008 |
| JPEG quality 50 | 99% | 0.006 / 0.008 |
| 20% of frames dropped | 95% | 0.006 / 0.007 |
| attitude read 5 ms late | 99% | 0.007 / 0.011 |
| attitude read 20 ms late | 99% | 0.015 / 0.029 |

1. Blur, noise, compression and dropped frames, at and beyond the renders' camera-effect ranges, change nothing measurable.
2. A camera-gyro offset matters, but on the follow course far less than test 1's worst case: at the turn rates flown here a 20 ms offset costs 0.015 m/s mean (test 1: 3.9 m/s at a steady 60 deg/s with one-jump spans). The proposal's tolerance mark: an offset of 20 ms keeps the error under 0.03 m/s (p90) on this course.

Not tested here: rolling shutter (Gazebo's camera exposes the whole frame at once; the AI Camera reads out over about 19 ms), exposure changes, and the real camera's timestamps (hardware item H5).

## Record

- `tools/audit/results/2026-12-11/ground_flow_test2/test5_faults.txt`.

## Leads to

Test 4 (height from the barometer against height from the picture) and test 6 (closed loop: the estimate fed to PX4 as vision velocity with GPS fusion off, in Gazebo). [[projects/drone/problems/F9-the-follow-fails-under-gps-error|F9]].
