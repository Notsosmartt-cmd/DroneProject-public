---
title: >-
  H5: The camera is not here and its mounts are not made
category: projects
tags: [drone, problem, bench]
node: problem
id: H5
area: bench
status: open
lane: bench or field
track: hardware
blocked_by: ""
sources:
  - "local: docs/STAGED_PLAN.md (register, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-12T00:39:17Z
summary: >-
  The camera is not here; no mount with a tilt, no plate for the Pi, no GPS mount
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# H5: The camera is not here and its mounts are not made

**Status:** open (the camera arrived; the mount is temporary and wrong, below) · **Area:** bench · **Tested first in:** bench or field · **Who:** hardware (needs the owner's hands)

## Problem and evidence

**Updated 2026-12-11: the camera is here and taped on, but not as the profile assumes.** It is rolled 90 degrees to the left, has no downward tilt and is turned a little left (the owner's report and the camera's own frames; full record in [[references/drone-camera-mount-as-built]]). The camera's on-sensor detector cannot be given a turned picture, and the node has no roll setting. There is still no plate for the Pi's final place and no GPS mount.

**The owner's answer (2026-12-11): the camera cannot be moved at all.** So the roll and the missing tilt stay, and the software, the profile and the simulator camera have to match them ([[projects/drone/problems/F10-the-node-cannot-read-a-camera-rolled|F10]], [[projects/drone/problems/D11-the-cameras-own-detector-sees-people-sideways|D11]]; options on the mount page). Nothing is changed in `sim/flight_profile.json` yet: the profile's roll, picture size, lens angles and tilt are to be set from the as-built values when F10 is worked, then `--sync`, `--check` and a new baseline.

## Fix

On arrival: focus, the on-camera detector, a mount at the profile's tilt (F6)

**The mount's geometry (added 2026-12-10):**
- The lens points 25 degrees below level when the drone hovers level (`tilt_down_deg` in `sim/flight_profile.json`).
- With the camera's 52 degree vertical view, the picture spans about 1 to 51 degrees below level. At 2 m up the ground shows from 1.6 m ahead, and a 1.8 m person 2.5 m ahead is in frame head to feet.
- **This is the opposite of a racing-quad camera mount,** which tilts the camera up.
- The quad pitches nose-down a few degrees when it flies forward, which adds to the tilt in flight.
- The mount should be firm at the angle, and soft-mounted against vibration.
- The angle is an estimate until it is measured on the frame (F6).

## Test and pass mark

The camera's picture shows a person 2 m away at 2 m up from head to feet

## Options from research

[[references/drone-ai-camera-focus-and-rotation-research]] (2026-12-11): focus is manual and mechanical only, no software control, and the lens is best focused at about 2.5 m (sharp from about 1.3 m outwards, computed). The way to do it, with a printable chart and a live sharpness meter, is under "Focusing" on [[references/drone-camera-mount-as-built]]. A 90 degree turn cannot be done by the camera or its ISP; software does it.

## History

- Entered 2026-12-09 from the roadmap's register (state then: waits on delivery).
- 2026-12-11: the camera arrived and the owner taped it on, rolled 90 degrees left, level, turned a little left; set open, no longer waiting for delivery. Photos in the build tracker; mount record [[references/drone-camera-mount-as-built]].
- 2026-12-11: the mount's effects and the order of the changes are on [[projects/drone/plan/camera-mount-changes|what the mount changes]].
- 2026-12-11 23:00: the guide for measuring the camera's angle: `docs/CAMERA_ANGLE_GUIDE.md`.
- 2026-12-11 (tilt): the best downward tilt for this rolled camera is about 25 degrees (22 to 28 fine), worked out from the lens and the follow band; at 25 degrees the feet are in the picture from 1.2 m ahead and there is room for 10 degrees of drone pitch. A diagram of the angle, the wedge and the check is `docs/qav250-reference/camera-tilt-diagram.png`; the reasoning is under "Tilt" on [[references/drone-camera-mount-as-built]]. Not measured on the drone.
- 2026-12-12 05:50: **the Pi no longer sees the camera.** It worked at 01:39, failed some time before 03:09 during the overnight test (the sensor answered with nothing but ones, the stream would not start), and after two clean restarts of the Pi it is not found at all. Nothing was knocked that is known of; no under-voltage. To try, in order: shut the Pi down and take its power off for 10 seconds; then reseat the ribbon cable at both ends (the mount was re-taped the evening before). If it fails again later, it is the cable or the camera: a fault that would end a follow in flight.
- 2026-12-12 10:07: **the cause was the ribbon cable, come loose overnight (the owner); reseated, the camera works:** 30 frames a second, none late. It came loose with nothing moving. In flight that ends the follow, and vibration is worse: the cable wants holding down at both ends (latch closed, a strip of tape across it) and a check before each flight. What the node does when the camera stops mid-flight is not tested.

## Links

- Index: [[projects/drone/problems/problems|all problems]] · order of work: [[projects/drone/plan/work-order|the work order]]
