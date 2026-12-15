---
title: >-
  Finding 120: Ground-flow velocity matches Gazebo's truth when points are tracked frame by frame
category: projects
tags: [drone, finding, audit]
node: finding
id: 120
number: 120
status: recorded
sources:
  - "conversation"
created: 2026-12-11T14:46:13Z
updated: 2026-12-11T14:46:13Z
summary: >-
  Ground-flow velocity matches Gazebo's truth when points are tracked frame by frame
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-11
---

# Finding 120: Ground-flow velocity matches Gazebo's truth when points are tracked frame by frame

*2026-12-11 09:20-10:10, software test 2 of [[projects/drone/plan/ground-flow-velocity-proposal|the ground-flow proposal]] (problem F9). Two recorded Gazebo runs over the grass texture: a hover-and-turn run in the textured Grass and trees copy (turns up to 5 degrees in 0.3 s) and a 2.5 m follow run in a copy of the follow course with that texture on its ground (`sim/gazebo/worlds/shirt_follow_mpfb_textured.sdf`; speeds to 2.4 m/s). `tools/ground_flow/gazebo_test2.py`: corners on the ground part of the picture, outside the people's boxes, tracked with OpenCV's Lucas-Kanade; placed on the ground with the true camera pose; the second camera position solved with the true attitude. So this measures the picture side; test 1 measured attitude, height and timing.*

## What was found

| run, method | true speed under 0.1 m/s | 0.1-0.6 m/s | over 0.6 m/s | frames with an estimate |
|---|---|---|---|---|
| hover, chained, 0.3 s | 0.000 mean | 0.002 | (none) | 100% |
| follow, one jump of 0.3 s | 0.005 | 0.30 (p90 0.90) | **1.07** (p90 1.99) | 100% |
| follow, one jump of 0.07 s | 0.005 | 0.07 | 0.09 (p90 0.20) | 100% |
| **follow, chained frame by frame over 0.3 s** | **0.000** | **0.002** | **0.006** (p90 0.008) | 99% |

1. **Tracking frame by frame, with a forward-backward check (a point kept only if tracking it back lands within 0.5 px), and solving over the whole 0.2-0.4 s span is accurate to under 0.01 m/s** at follow speeds. It meets every test 2 mark (0.12 m/s up to 0.6 m/s, 15% above it, hover under 0.05, an estimate in 90% of frames) with a wide margin.
2. **One long jump fails** (1.07 m/s mean error above 0.6 m/s): on the tiled grass texture, at 40-70 px of image motion, the tracker locks onto the wrong repeat of the pattern. A short jump works but, by test 1, magnifies the turn and timing errors; the chained method keeps the long span test 1 asks for.
3. The camera's frames and the true pose agreed in time to within one frame (a search over time shifts put the best fit at -6 ms).

These are clean conditions: Gazebo's ideal camera, a flat textured ground, the true attitude and height. Test 3 (what breaks it) and the real attitude and height come next.

## Record

- `tools/audit/results/2026-12-11/ground_flow_test2/results.txt`; recordings in WSL `~/node_logs/` (`chain_20261210_gf2`, `chain_20261210_gf3`; `gf_hover_flight.json`, `gf_follow_flight.json`, `gf_follow.avi`); sets `gf_hover`, `gf_follow` in `tools/chain_gazebo_leg.sh` (`FLIGHT_LOG` now also logs the follow's true pose).

## Leads to

Test 3 of the proposal (ground types, light, slopes, objects in view, the walker masked or not), then test 4 (the barometer's height against the picture's) and test 5 (camera faults), with the chained tracker. [[projects/drone/problems/F9-the-follow-fails-under-gps-error|F9]].
