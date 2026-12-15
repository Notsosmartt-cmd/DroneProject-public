---
title: >-
  Finding 121: Ground-flow velocity holds on four textured grounds and gives no estimate on bare snow
category: projects
tags: [drone, finding, audit]
node: finding
id: 121
number: 121
status: recorded
sources:
  - "conversation"
created: 2026-12-11T15:17:07Z
updated: 2026-12-11T15:17:07Z
summary: >-
  Ground-flow velocity holds on four textured grounds and gives no estimate on bare snow
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-11
---

# Finding 121: Ground-flow velocity holds on four textured grounds and gives no estimate on bare snow

*2026-12-11 09:50-10:40, software test 3 of [[projects/drone/plan/ground-flow-velocity-proposal|the ground-flow proposal]] (problem F9). One recorded 2.5 m follow run (100 s in Offboard, speeds to about 2.4 m/s) over each of four flat grounds in copies of the follow world (`sim/gazebo/worlds/shirt_follow_mpfb_<ground>.sdf`, model `look_flowtest`: the grass copy's flat mesh with the project's Poly Haven textures), scored as in test 2 (`tools/ground_flow/gazebo_test2.py --chain`, 0.3 s spans, people masked).*

## What was found

| ground | pairs with an estimate | error, true speed over 0.6 m/s (mean / p90) | hover (under 0.1 m/s) | points kept |
|---|---|---|---|---|
| grass (test 2) | 99% | 0.006 / 0.008 | 0.000 | 322 |
| forest floor (needles, twigs) | 99% | 0.006 / 0.008 | 0.000 | 346 |
| mud with fallen leaves | 99% | 0.006 / 0.008 | 0.000 | 334 |
| sparse grass on soil | 99% | 0.006 / 0.008 | 0.001 | 285 |
| plain snow (no texture) | **0%** | (none) | (none) | 0 |
| grass, the walker not masked | 99% | 0.037 mean, 0.009 p90 | 0.006 | 269 |

1. **Every textured ground gives the same accuracy** (under 0.01 m/s against the truth).
2. **A ground with nothing to track gives no estimate at all, never a wrong one:** on the untextured snow no corner was found. Real snow has some texture, and Gazebo's plain white is the worst case; the node must hover or hand back when the estimate is missing, as the proposal says.
3. Leaving the walker in the picture adds a few large errors (mean 0.037 m/s); masking people's boxes stays.

Covered elsewhere: a sloping ground (test 1, finding 119: 20-38% of the speed at 5 degrees, so the ground plane must be fitted). Not covered by Gazebo's clean renderer: light and exposure changes, blur, rolling shutter (test 5 with injected faults), and objects standing in view (test 8, the obstacle by-product).

## Record

- `tools/audit/results/2026-12-11/ground_flow_test2/test3_grounds.txt`, `test3_unmasked.txt`; recordings in WSL `~/node_logs/` (`chain_20261210_gf4`, `gf_follow_<ground>.avi`, `gf_follow_<ground>_flight.json`); sets `gf_follow_forest|mud|sparse|snow` in `tools/chain_gazebo_leg.sh`.

## Leads to

Tests 1-3 pass: the proposal goes on. Next, test 4 (the barometer's height against the picture's, the scale error each gives) and test 5 (camera faults injected into the recorded frames), then test 6 (closed loop, the estimate fed to PX4 with GPS off). [[projects/drone/problems/F9-the-follow-fails-under-gps-error|F9]].
