---
title: >-
  F6: The camera's lens, its tilt and the wearer's height are not measured
category: projects
tags: [drone, problem, follow]
node: problem
id: F6
area: follow
status: waiting
lane: bench or field
track: hardware
blocked_by: "H5"
sources:
  - "local: docs/STAGED_PLAN.md (register, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-10T04:41:12Z
summary: >-
  The profile's camera is the published lens and a chosen tilt; the wearer's height is the Gazebo figure's
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# F6: The camera's lens, its tilt and the wearer's height are not measured

**Status:** waiting (waits on the camera; the wearer's height is in the profile as 1.80 m (the owner's 1.75-1.85 m, 2026-12-09) until the exact figure) · **Area:** follow · **Tested first in:** bench or field · **Who:** hardware (needs the owner's hands); waits for H5

## Problem and evidence

The profile's camera is the published lens and a chosen tilt; the wearer's height is the Gazebo figure's

## Fix

When the camera is on the frame: measure its lens (focal length, centre, distortion) and its tilt, and put the wearer's own height in the profile; `--sync`, `--check`

## Test and pass mark

The carried-walk log of Stage 3: range from the picture within 10% of a tape at 2, 4 and 9 m

## History

- Entered 2026-12-09 from the roadmap's register (state then: waits on the camera; the wearer's height is in the profile as 1.80 m (the owner's 1.75-1.85 m, 2026-12-09) until the exact figure).

## Links

- Index: [[projects/drone/problems/problems|all problems]] · order of work: [[projects/drone/plan/work-order|the work order]]
