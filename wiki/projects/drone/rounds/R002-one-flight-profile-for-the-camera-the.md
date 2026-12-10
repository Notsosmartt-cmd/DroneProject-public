---
title: >-
  R002: One flight profile for the camera, the heights and the follow distance
category: projects
tags: [drone, round, simulator]
node: round
id: R002
seq: 2
kind: simulator
status: done
call: adopted
prev: "[[projects/drone/rounds/R001-gazebo-baseline-with-todays-models]]"
when: 2026-12-09 22:00-22:20
next: "[[projects/drone/rounds/R003-follow-distances-from-9-m-to-2]]"
sources:
  - "local: sim/flight_profile.json"
  - "local: docs/SIM_SETUP.md"
created: 2026-12-10T04:06:10Z
updated: 2026-12-10T04:06:10Z
summary: >-
  The Gazebo camera, the node's configs, the truth tools and the follow test now read one file; the simulated camera is the AI Camera's lens tilted 25 degrees down. Results before this round do not compare with results after it.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# R002: One flight profile for the camera, the heights and the follow distance

← [[projects/drone/rounds/R001-gazebo-baseline-with-todays-models|R001]] · [[projects/drone/rounds/rounds|all rounds]] · [[projects/drone/rounds/R003-follow-distances-from-9-m-to-2|R003]] →

**Kind:** simulator · **Status:** done · **Call:** adopted. Everything flown before it is not compared with anything flown after it.

## What changed and why

The Gazebo drone flew PX4's own camera (level, 99.7 degrees across) while the renders use the AI Camera's 66.3 degrees, so a person was 1.8 times smaller in Gazebo than the real camera would show; the hover tests held 2.5 m, the follow test 5 m, the stills 2-13 m ([[projects/drone/findings/finding-080-the-simulated-drone-camera-is-not|finding 80]]). Now one file, `sim/flight_profile.json`, sets the Gazebo camera (the AI Camera's lens, 1280 x 960, tilted 25 degrees down), the node's configs, the truth tools, the follow test and its marks; `python -I tools/flight_profile.py --check` compares every place. Problem closed: [[projects/drone/problems/S1-camera-heights-and-follow-distance-were-set|S1]]; also [[projects/drone/problems/S11-results-did-not-say-which-simulator-they|S11]] and [[projects/drone/problems/F5-the-range-check-assumed-a-level-lens|F5]].

## How it was judged

- `--check` says all in step.
- Gazebo's `camera_info` reports the profile's focal length.
- True boxes and detected boxes agree in a flight, and the range estimate holds.

## Results

- `camera_info`: fx 979.888 px at 1280 x 960.
- First follow with it (4 m behind): true and detected boxes 16 px apart on a person about 330 px tall; range within 0.20 m of the truth (median), an estimate on every frame.
- The node's height-based range assumed a level lens (2.6 m read for a true 2.0 m at 2 m behind, 2 m up, with the tilt); it now works from the head and feet rows with the tilt and the drone's pitch (`node/src/control/target_geometry.cpp`).
- `DRONE_CAM=stock` reproduces the earlier flown viewpoints from the old logs (7.2 / 9.9 / 11.6 m; camera 4.7 / 5.1 / 5.6 m up; back 80%).
- Gaps the check reports: the stills' viewpoint grid starts 4 m from the camera, so follows nearer than that are in no still ([[projects/drone/problems/C13-near-views-for-the-follow-goal|C13]]).

## Not done here

- The baseline sets of R001 have not been flown again with the profile camera (first on [[projects/drone/plan/work-order|the work order]]).
- The yaw loop's bearing still assumes a level lens ([[projects/drone/problems/L8-the-yaw-loop-and-the-trackers-shift|L8]]).

## Outputs

- How it works and how to change it: `docs/SIM_SETUP.md`, "One camera, one height, one follow distance"
- Record: [[projects/drone/findings/finding-080-the-simulated-drone-camera-is-not|finding 80]], [[projects/drone/findings/finding-081-one-profile-for-the-camera-the|finding 81]]
