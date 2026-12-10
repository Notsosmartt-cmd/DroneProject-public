---
title: >-
  F5: The range check assumed a level lens
category: projects
tags: [drone, problem, follow]
node: problem
id: F5
area: follow
status: done
lane: replay, Gazebo
track: software
sources:
  - "local: docs/STAGED_PLAN.md (register, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-10T04:41:12Z
summary: >-
  The range check assumed a level lens: with 25 degrees of tilt the box height alone read 2.6 m at a true 2.0 m, so near and tilted views had no agreed range
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# F5: The range check assumed a level lens

**Status:** done (done; kept here until the ladder is flown at the Pi's speed) · **Area:** follow · **Tested first in:** replay, Gazebo · **Who:** software (an agent can close it)

## Problem and evidence

The range check assumed a level lens: with 25 degrees of tilt the box height alone read 2.6 m at a true 2.0 m, so near and tilted views had no agreed range

## Fix

Done 2026-12-09: the range from the head and feet rows with the tilt and the drone's pitch (`height_range_m`, `node/src/control/target_geometry.cpp`; unit test `ranges_with_a_tilted_lens`)

## Test and pass mark

First synced follow (4 m rung): range within 0.20 m of the truth (median), an estimate on every frame

## History

- Entered 2026-12-09 from the roadmap's register (state then: done; kept here until the ladder is flown at the Pi's speed).

## Links

- Index: [[projects/drone/problems/problems|all problems]] · order of work: [[projects/drone/plan/work-order|the work order]]
