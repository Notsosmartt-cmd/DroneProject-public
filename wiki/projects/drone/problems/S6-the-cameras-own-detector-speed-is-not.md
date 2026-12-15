---
title: >-
  S6: The camera's own detector speed is not measured
category: projects
tags: [drone, problem, simulator]
node: problem
id: S6
area: simulator
status: waiting
lane: bench or field, then Gazebo
track: software
blocked_by: "H5"
sources:
  - "local: docs/STAGED_PLAN.md (register, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-10T04:41:12Z
summary: >-
  The camera's detector runs on the PC at full precision and the PC's speed; on the camera it runs in 8 bits at a rate not yet measured
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# S6: The camera's own detector speed is not measured

**Status:** waiting (waits on the camera) · **Area:** simulator · **Tested first in:** bench or field, then Gazebo · **Who:** software (an agent can close it); waits for H5

## Problem and evidence

The camera's detector runs on the PC at full precision and the PC's speed; on the camera it runs in 8 bits at a rate not yet measured

## Fix

Measure boxes per second and delay on the camera; run the Gazebo sets at that rate (`vision_min_period_s`, `vision_extra_delay_s`) and with the 8-bit model's boxes if they differ

## Test and pass mark

The camera-path sets pass at the measured rate

## History

- Entered 2026-12-09 from the roadmap's register (state then: waits on the camera).
- 2026-12-12 10:40 ([[projects/drone/findings/finding-153-the-camera-chip-gives-14-results|finding 153]]): measured: 14 a second at 14 frames a second, 6.5 at 30. Left: how old a result is when it arrives.

## Links

- Index: [[projects/drone/problems/problems|all problems]] · order of work: [[projects/drone/plan/work-order|the work order]]
