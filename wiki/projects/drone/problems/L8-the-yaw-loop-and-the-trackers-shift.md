---
title: >-
  L8: The yaw loop and the tracker's shift assume a level lens
category: projects
tags: [drone, problem, lock]
node: problem
id: L8
area: lock
status: open
lane: replay, then Gazebo
track: software
sources:
  - "local: docs/STAGED_PLAN.md (register, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-10T04:41:11Z
summary: >-
  The yaw loop's bearing and the tracker's shift for the camera's own turn assume a level lens: about 10% off at the profile's 25 degrees of tilt (worked out, not measured)
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# L8: The yaw loop and the tracker's shift assume a level lens

**Status:** open (not built) · **Area:** lock · **Tested first in:** replay, then Gazebo · **Who:** software (an agent can close it)

## Problem and evidence

The yaw loop's bearing and the tracker's shift for the camera's own turn assume a level lens: about 10% off at the profile's 25 degrees of tilt (worked out, not measured)

## Fix

Put the tilt into `bearing_deg` and the tracker's shift, with unit tests

## Test and pass mark

Worst offset in the hover sets no larger than with the level lens

## History

- Entered 2026-12-09 from the roadmap's register (state then: not built).

## Links

- Index: [[projects/drone/problems/problems|all problems]] · order of work: [[projects/drone/plan/work-order|the work order]]
