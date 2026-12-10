---
title: >-
  S8: GPS and height errors are not in the loop
category: projects
tags: [drone, problem, simulator]
node: problem
id: S8
area: simulator
status: open
lane: Gazebo
track: software
sources:
  - "local: docs/STAGED_PLAN.md (register, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-10T04:41:12Z
summary: >-
  The simulated GPS is near perfect unless the error presets are on, and they live in a separate PX4 copy; height error is not modelled
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# S8: GPS and height errors are not in the loop

**Status:** open (presets built, not in the chain) · **Area:** simulator · **Tested first in:** Gazebo · **Who:** software (an agent can close it)

## Problem and evidence

The simulated GPS is near perfect unless the error presets are on, and they live in a separate PX4 copy; height error is not modelled

## Fix

One follow set per round with the open-sky preset; a height error with it

## Test and pass mark

The follow rungs pass with the presets on

## Options from research

From [[references/drone-gps-for-boundary-only]] (PX4 v1.18.0 source read 2026-12-10), none tried yet:

1. **Raw-GPS fence with camera position for control:** `GF_SOURCE` 1, `EKF2_GPS_CTRL` 0, `EKF2_EV_CTRL` on, the global origin set by command so Hold and Return still run. Flown in the simulator with the simulator's true odometry (plus noise, delay and drift) as the vision input and the under-trees GPS preset as the boundary GPS. No document or flight report shows the combination.
2. **Checks that belong with it:** the fence does nothing until a global position has been published once (v1.18.0); the origin command works through MAVSDK; Hold and Return stay available with GPS fusion off; the node's follow still works.
3. The camera-position estimate itself is a separate, larger piece: [[references/drone-camera-position-vio-on-pi4-for-px4]].

## History

- 2026-12-10: options from research added ([[references/drone-gps-for-boundary-only]]).
- Entered 2026-12-09 from the roadmap's register (state then: presets built, not in the chain).

## Links

- Index: [[projects/drone/problems/problems|all problems]] · order of work: [[projects/drone/plan/work-order|the work order]]
