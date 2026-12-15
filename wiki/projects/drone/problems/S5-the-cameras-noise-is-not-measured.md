---
title: >-
  S5: The camera's noise is not measured
category: projects
tags: [drone, problem, simulator]
node: problem
id: S5
area: simulator
status: in-progress
lane: bench or field, then Gazebo
track: software
blocked_by: ""
sources:
  - "local: docs/STAGED_PLAN.md (register, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-15T17:08:10Z
summary: >-
  Camera noise: Gazebo's own did not take; the node adds an estimated amount (sim_noise_sd)
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# S5: The camera's noise is not measured

**Status:** waiting (waits on the camera (candidate 12)) · **Area:** simulator · **Tested first in:** bench or field, then Gazebo · **Who:** software (an agent can close it); waits for H5

## Problem and evidence

Camera noise: Gazebo's own did not take; the node adds an estimated amount (`sim_noise_sd`)

## Fix

Measure the AI Camera's noise on the bench (dark and flat frames at the gains it uses) and put the figure in the profile

## Test and pass mark

The node's noise at mid-grey within 20% of the measured figure

## History

- Entered 2026-12-09 from the roadmap's register (state then: waits on the camera (candidate 12)).
- 2026-12-12 11:40 ([[projects/drone/findings/finding-156-the-real-cameras-look-measured-and|finding 156]]): measured: 0.6 to 2.2 levels of 255 at mid-grey, gain 1 to 16. Left: use it in the simulator (`sim_noise_sd`, about 1 by day, 2 in dim light).
- 2026-12-15: no longer waits for H5; the camera has been here since 2026-12-11 and its noise is measured. What is left is software and is on the Ready list. Training and the video tests: [[projects/drone/problems/D13-the-measured-camera-look-is-not-in|D13]].

## Links

- Index: [[projects/drone/problems/problems|all problems]] · order of work: [[projects/drone/plan/work-order|the work order]]
