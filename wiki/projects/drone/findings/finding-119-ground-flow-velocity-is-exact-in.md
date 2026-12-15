---
title: >-
  Finding 119: Ground-flow velocity is exact in geometry but needs the turn timed to a millisecond
category: projects
tags: [drone, finding, audit]
node: finding
id: 119
number: 119
status: recorded
sources:
  - "conversation"
created: 2026-12-11T14:21:10Z
updated: 2026-12-11T14:21:10Z
summary: >-
  Ground-flow velocity is exact in geometry but needs the turn timed to a millisecond
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-11
---

# Finding 119: Ground-flow velocity is exact in geometry but needs the turn timed to a millisecond

*2026-12-11, software test 1 of [[projects/drone/plan/ground-flow-velocity-proposal|the ground-flow proposal]] (problem F9): `tools/ground_flow/solver_test.py`, made-up ground points through the flight profile's camera (66.3 degrees, 1280 x 960, 25 degrees down), 2 m up, 300 points 1-25 m ahead, 20 trials a cell.*

## What was found

With no error the solver returns the motion exactly (worst 1e-14 m/s) for hover, forward 0.5 and 1.5 m/s, sideways, climbing and a 60 deg/s turn: the geometry is right. Each error alone, frames 1/15 s apart, velocity error in m/s:

| error | hover | fwd 0.5 | fwd 1.5 | side 1.0 | turning 60 deg/s at 1.0 |
|---|---|---|---|---|---|
| pixel noise 0.5 / 1.5 px | 0.01 / 0.03 | 0.01 / 0.03 | 0.01 / 0.04 | 0.01 / 0.03 | 0.01 / 0.05 |
| height 10% / 25% high | 0 | 0.05 / 0.13 | 0.15 / 0.38 | 0.10 / 0.25 | 0.10 / 0.25 |
| tilt 1 deg off | 0 | 0.03 | 0.09 | 0.09 | 0.07 |
| **leftover turn 0.1 deg** | **0.33** | 0.33 | 0.34 | 0.33 | 0.34 |
| **camera-gyro time offset 20 / 50 ms** | 0 | 0 | 0 | 0 | **3.9 / 9.7** |
| ground sloping 5 / 10 deg | 0 | 0.15 / 0.21 | 0.40 / 0.56 | 0.39 / 0.53 | 0.31 / 0.43 |

1. **Pixel noise hardly matters** (300 points average it out): under 0.05 m/s at 1.5 px.
2. **Height and tilt act as the proposal's arithmetic says:** height error scales the speed one for one; 1 degree of tilt is about 6% at 1.5 m/s (the proposal estimated 3.7%).
3. **The turn is the weak point.** A turn wrong by 0.1 degree between two frames reads as 0.33 m/s (the proposal estimated 0.2), and while turning at 60 deg/s a 20 ms offset between the camera's and the gyro's clocks reads as 3.9 m/s. A longer gap between the two frames shrinks both in proportion: at 0.4 s, 0.05 m/s for the 0.1 degree and 0.59 m/s for the 20 ms (5 ms: 0.15).
4. **A sloping ground biases it** by 20-38% of the speed at 5 degrees, whatever the frame gap; the flat-ground assumption must be checked (a plane fitted to the points) or the slope estimated.

## Record

- `tools/audit/results/2026-12-11/ground_flow_test1.txt`; the frame-gap rows printed in the session (dt 0.067-0.4 s, 10 trials each).

## Leads to

Test 2 (velocity against truth in Gazebo) goes on, built to: compare frames 0.2-0.4 s apart, not neighbours; take the turn from the gyro sampled at each frame's own time and measure the offset; report "no estimate" while turning faster than a set rate; fit the ground plane rather than assume it flat. The camera-gyro timing on the real drone is a hardware item (the proposal's hardware list, item 2, problem H3). [[projects/drone/problems/F9-the-follow-fails-under-gps-error|F9]].
