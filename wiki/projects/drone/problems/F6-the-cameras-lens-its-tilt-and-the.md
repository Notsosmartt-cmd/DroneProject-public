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
- 2026-12-11: the mount's effects and the order of the changes are on [[projects/drone/plan/camera-mount-changes|what the mount changes]].
- 2026-12-11 23:00: the same picture gives the tilt and the lens's width: `docs/CAMERA_ANGLE_GUIDE.md`.
- 2026-12-11 (tilt): the best downward tilt for this rolled camera is about 25 degrees (22 to 28 fine), worked out from the lens and the follow band; at 25 degrees the feet are in the picture from 1.2 m ahead and there is room for 10 degrees of drone pitch. A diagram of the angle, the wedge and the check is `docs/qav250-reference/camera-tilt-diagram.png`; the reasoning is under "Tilt" on [[references/drone-camera-mount-as-built]]. Not measured on the drone.
- 2026-12-11 23:45 ([[projects/drone/findings/finding-146-the-cameras-tilt-read-from-the|finding 146]]): after the owner angled the camera down, the tilt read from a room photo is about 16 degrees (likely 11 to 20); the toy photos allow 15 to 30. Not a measurement with a tool on the frame.
- 2026-12-12 ([[projects/drone/findings/finding-148-a-card-and-string-measurement-puts|finding 148]]): a card-and-string reading by the owner (gap about 33 mm on an 88.9 mm card) gives about 22 degrees down, give or take 2; it replaces the picture-based 16 as the best estimate. Still not a measurement with a tool on the frame; the card's orientation (long side vertical) was confirmed by the owner.
- 2026-12-12 01:25: 22 degrees is in the profile's as-built camera. What to do when it changes again: `docs/CAMERA_TILT_CHANGE.md`.
- 2026-12-12 06:00 ([[projects/drone/findings/finding-151-a-drone-told-the-wrong-tilt|finding 151]]): the tilt is needed to about one degree; two degrees out stopped the follow from starting, or started it too early.
- 2026-12-12 08:00 ([[projects/drone/findings/finding-151-a-drone-told-the-wrong-tilt|finding 151]]): a tilt set 2-4 degrees too large is dangerous (0.49 and 0.20 m); too small is safe (the follow does not start). Until it is measured to a degree, set the smaller figure. An idea to try: the node checking its own tilt from a whole person standing at two distances (head row, feet row and known height).

## Links

- Index: [[projects/drone/problems/problems|all problems]] · order of work: [[projects/drone/plan/work-order|the work order]]
