---
title: >-
  F14: The camera looks a little left of the nose
category: projects
tags: [drone, problem, follow]
node: problem
id: F14
area: follow
status: found
track: software
found_in: 2026-12-11
sources:
  - "conversation"
created: 2026-12-12T02:01:29Z
updated: 2026-12-12T02:01:29Z
summary: >-
  The camera looks a little left of the nose
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-12
---

# F14: The camera looks a little left of the nose

## Problem and evidence

The camera is turned slightly left; the angle is not measured ([[references/drone-camera-mount-as-built]]). The node has a setting for the camera's pitch, height and distance ahead, none for a turn. It centres the wearer in the picture, so the nose would point to the right of them and "forward" would carry the drone to one side: at 5 degrees, 0.22 m off at 2.5 m and 0.09 m/s sideways for each 1 m/s forward; at 10 degrees twice that. The ground-flow velocity would be turned by the same angle.

The view is also narrow now: 26 degrees to each side instead of 33. Turned 5 degrees left, 21 degrees are left on the drone's right side.

## Fix

`camera_yaw_deg` in the node (bearing, range position and ground-flow) and in `sim/flight_profile.json`, default 0. The value comes from the hardware list (F6): the angle between the nose and the lens.

## Test and pass mark

A unit test of the turned bearing, and a Gazebo follow with the camera turned 5 and 10 degrees and the setting matching: in band as often as with 0.

## History

- 2026-12-11: found while checking what the camera's mount changes ([[projects/drone/plan/camera-mount-changes]]).
- 2026-12-11 23:00: how to measure it without a protractor: `docs/CAMERA_ANGLE_GUIDE.md` (five marks on a wall, a string along the nose, one picture; `tools/pi_camera_view/mount_angle.py`).
