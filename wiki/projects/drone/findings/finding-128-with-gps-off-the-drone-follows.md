---
title: >-
  Finding 128: With GPS off the drone follows on the node's own ground-flow velocity
category: projects
tags: [drone, finding, audit]
node: finding
id: 128
number: 128
status: recorded
sources:
  - "conversation"
created: 2026-12-11T18:24:26Z
updated: 2026-12-11T18:24:26Z
summary: >-
  With GPS off the drone follows on the node's own ground-flow velocity
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-11
---

# Finding 128: With GPS off the drone follows on the node's own ground-flow velocity

*2026-12-11 12:31-13:24, ground-flow test 6 (closed loop) of [[projects/drone/plan/ground-flow-velocity-proposal|the proposal]], problem F9. The estimator is now in the node: `node/src/control/ground_flow_geom.*` (the geometry, unit-tested: exact with roll, pitch and a turn, mistracked points thrown out) and `node/src/vision/ground_flow.*` (corners on the ground part of each frame, outside people's boxes, tracked frame to frame with a forward-backward check, the camera's move solved over `gf_span_s` = 0.1 s with PX4's attitude and the node's height plus the camera's 0.24 m mounting height). A thread sends every new estimate to PX4 as MAVLink ODOMETRY (`gf_send_odometry`, the MAVSDK mocap plugin) from take-off on. Options off by default (`ground_flow`, `gf_send_odometry`).*

## What was found

**Against the truth, GPS fused, not sending** (one follow run over the grass texture, 1,919 estimates, about 19 a second): error 0.063 m/s mean, 0.105 p90 at true speeds over 0.6 m/s; 0.055 / 0.095 at 0.1-0.6 m/s; 0.039 / 0.087 near hover. About ten times test 2's error, which used the true attitude and height; inside the proposal's marks (0.12 m/s up to 0.6, 15% of speed above).

**Closed loop: GPS fusion off 10 s after arming, the barometer drift on, PX4 flying on the node's estimate alone** (the 2.5 m follow, adopted stack, textured grass ground):

| runs | lasted the 100 s | in band (1.8-3.2 m) | wrong follow over 1 s |
|---|---|---|---|
| 5, one per PX4 start (round gfn4) | **4 of 5** (one lost the wearer near its end) | 69-78% | none |
| 2 more (round gfn3, runs 1-2) | 2 of 2 | 75-83% | one 1.3 s |
| GPS on, for comparison (R024, R025) | 3 of 3 | 77-82% | at most 1.0 s |
| GPS off, nothing in its place (gf6) | 0 of 3 | PX4 landed "blind" | |

PX4 reported the vision velocity in use and a valid position after GPS was switched off, in every run. Under GPS error (round R022) the same follow lasted 0 of 6.

Found on the way: the first wiring computed the estimate only once tracking had begun, so with GPS off before the lock PX4 landed blind; it now runs from take-off in its own thread. Between runs the node exits and PX4, with no velocity, lands blind; so multi-run sets are flown one run per PX4 start (`gfn_one_*`).

## Record

- `tools/audit/results/2026-12-10/chain_gfn1/`, `chain_gfn3/`, `chain_gfn4/`; WSL `~/node_logs/chain_20261210_gfn*/` (each run's `_gf.csv`: every estimate and whether it was sent; `estimator_after.txt`: PX4's estimator flags).
- Sets `gfn_check`, `gfn_follow`, `gfn_one_[a-e]` in `tools/chain_gazebo_leg.sh`; 90 unit tests pass.

## Leads to

Test 7 (the estimator's cost on the Pi 4 beside the classifiers), test 8 (the misfit points as an obstacle cue), the same closed loop over the other grounds and with the person turning back towards the drone; the real camera's timing and the IMU on the bench (hardware items). [[projects/drone/problems/F9-the-follow-fails-under-gps-error|F9]].
