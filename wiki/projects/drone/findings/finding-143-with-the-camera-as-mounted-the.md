---
title: >-
  Finding 143: With the camera as mounted the 2.5 m follow fails and 3 m behind at 1.8 m up holds
category: projects
tags: [drone, finding, audit]
node: finding
id: 143
number: 143
status: recorded
sources:
  - "conversation"
created: 2026-12-12T03:31:52Z
updated: 2026-12-12T03:31:52Z
summary: >-
  With the camera as mounted the 2.5 m follow fails and 3 m behind at 1.8 m up holds
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-12
---

# Finding 143: With the camera as mounted the 2.5 m follow fails and 3 m behind at 1.8 m up holds

> **Flown with the camera level.** The owner tilted it that same evening, to about 22 degrees down ([[projects/drone/findings/finding-148-a-card-and-string-measurement-puts|finding 148]]); rounds `tilt*` fly that view.

> **Corrected by [[projects/drone/findings/finding-145-the-early-losses-are-the-tracker|finding 145]]:** "nearest" here stops at the loss. After it, two of the three flights at the goal came within 0.26 m and 0.15 m.

*2026-12-11 21:25-22:31, rounds cam2 and cam3, problems F13 and S15. The first follows flown with the camera as it is on the drone ([[references/drone-camera-mount-as-built]]): level, the picture turned upright (960 x 1280). Its small turn to the left is not measured and not included. At the Pi's speed with the Pi's own detector (YOLO11n at 320), GPS on, barometer drift on, 100 s each. The simulated wearer is 1.72 m tall.*

## What was found

| Camera | Lens up, behind | Lasted 100 s | Mean distance | More than 0.7 m too far | Nearest in each flight | Distance read from the feet |
|---|---|---|---|---|---|---|
| as mounted | **2.0 m, 2.5 m (the goal)** | **0 of 3** (59, 24, 24 s) | 2.2-2.7 m | 15-17% | **0.77, 0.61, 0.61 m** | 29-32% |
| as mounted | 1.6 m, 3.0 m | 2 of 3 (one lost at 42 s) | 3.2 m | 15-17% | 1.40, 1.22, 1.10 m | 71-75% |
| as mounted | **1.8 m, 3.0 m** | **3 of 3** | 3.2 m | 17% | 1.31, 1.25, 1.11 m | 67-69% |
| as mounted | 1.8 m, 3.5 m | 3 of 3 | 3.7 m | 18-20% | 1.63, 1.36, 1.37 m | 76-78% |
| assumed (25 degrees down) | 2.0 m, 2.5 m | 1 of 3 (two lost within 2 s) | 2.7 m | 15% | 0.99 m | 91% |

- **The goal as it stands is not safe with this camera.** With the feet out of the picture the node read the wearer up to about 1.1 m too far (95th percentile, wearer nearer than the set distance) and kept closing in.
- **1.8 m up and 3.0 m behind is the closest place tried that lasted every time** and stayed over the 1.0 m mark. 3.5 m leaves about 0.25 m more room at the nearest. Three flights each: enough to rule out the goal, not to rank 1.6 m against 1.8 m.
- Even at the good places the distance came from something other than the feet in a quarter to a third of the readings, and the node over-read by about 0.5 m at the near end. The rule in [[projects/drone/problems/F13-the-level-camera-cuts-off-the-feet|F13]] is still needed.
- The two early losses with the assumed camera came at 7-9 m as the drone set off; in many of those readings the head was cut off by the top edge, as a 25 degree tilt and a nose-down start would do. No flight with the level camera was lost at the start.

## Record

- WSL `~/node_logs/chain_20261210_cam2/`, `chain_20261210_cam3/`, true poses `~/node_logs/cam_*_flight.json`; sets `cam_*` in `tools/chain_gazebo_leg.sh`. The 1.6 m flights of cam2 never engaged (PX4 did not finish its return to the start at 1.36 m) and were flown again in cam3 with a higher take-off. Round cam1 was void (the script stopped itself).

## Leads to

The owner's choice of the follow place ([[projects/drone/plan/camera-mount-changes]]); then [[projects/drone/problems/F13-the-level-camera-cuts-off-the-feet|F13]], [[projects/drone/problems/S15-the-simulated-camera-is-not-the-one|S15]]; guards ([[projects/drone/problems/F7-bare-props-close-to-the-wearer|F7]]): at 1.8 m the propellers are level with the top of the head.
