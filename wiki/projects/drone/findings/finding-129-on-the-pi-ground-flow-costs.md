---
title: >-
  Finding 129: On the Pi ground-flow costs 40 ms a frame at half resolution and must run at the camera's rate
category: projects
tags: [drone, finding, audit]
node: finding
id: 129
number: 129
status: recorded
sources:
  - "conversation"
created: 2026-12-11T18:36:10Z
updated: 2026-12-11T18:36:10Z
summary: >-
  On the Pi ground-flow costs 40 ms a frame at half resolution and must run at the camera's rate
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-11
---

# Finding 129: On the Pi ground-flow costs 40 ms a frame at half resolution and must run at the camera's rate

*2026-12-11 13:40-13:55, ground-flow test 7 of [[projects/drone/plan/ground-flow-velocity-proposal|the proposal]] (problem F9): the node's vision pipeline on the Pi 4 (`vision_replay node/config/bench.conf`, the close-crossing clip of video test set 2, 390 frames at 1280 x 960; the Pi's own detector at 320 px and both classifiers; 1,500 MHz, not throttled, 48-50 °C), with and without the estimator. A fixed level attitude and height stand in for the autopilot (`gf_replay_height_m`); the timing is what counts.*

## What was found

| pipeline | frame time median / p95 | frames a second |
|---|---|---|
| without ground-flow | 282 / 299 ms | 3.5 |
| with it, full resolution | 343 / 462 ms (+61 / +163) | 2.9 |
| **with it, tracked at half resolution (`gf_scale` 0.5)** | **322 / 351 ms (+40 / +52)** | 3.1 |

1. **The estimator costs about 40 ms a frame on one Pi core at half resolution**, so alone it could give about 25 estimates a second, over the proposal's mark of 10.
2. **Run inside the vision pipeline it gives only the pipeline's rate**, 3 a second here with the detector on the Pi, about 7 with the AI Camera's detector (phase 8). Test 6 (finding 124) showed PX4 needs the velocity fast and fresh (10 a second from a 0.1 s span already cost runs; 30 a second worked). So on the drone the estimator must run in its own thread at the camera's rate, on its own frames, not wait for the detector.
3. Its accuracy at half resolution is not yet measured in the loop.

## Record

- The timing printed in the session (`/tmp/pi_gf.sh` on the Pi); `node/src/vision_replay.cpp` (the fixed source), `gf_scale` in `node/src/vision/pipeline.cpp`.

## Leads to

The estimator in a thread of its own at the camera's frame rate, fed every frame (`gf_scale` 0.5), its accuracy checked against the truth again in Gazebo, then the closed loop at the Pi's speed. [[projects/drone/problems/F9-the-follow-fails-under-gps-error|F9]].
