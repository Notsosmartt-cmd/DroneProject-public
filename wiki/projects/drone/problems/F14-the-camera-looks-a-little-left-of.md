---
title: >-
  F14: The camera looks a little left of the nose
category: projects
tags: [drone, problem, follow]
node: problem
id: F14
area: follow
status: done
track: software
found_in: 2026-12-11
sources:
  - "conversation"
created: 2026-12-12T02:01:29Z
updated: 2026-12-18T09:25:44Z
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

**Status:** done 2026-12-18: it costs the follow nothing, up to 10 degrees.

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
- 2026-12-18, 04:22: **measured in the simulator: the turn costs the follow nothing.** `turn1`, four of line3's straight-line flights each flown four ways (`tools/one_button/cases/turn1.json`): the camera straight 3 of 4 good and 81% of the time in range; turned 10 degrees left and the node not told, 4 of 4 and 90%; turned 10 and told (`camera_yaw_deg`), 4 of 4 and 88%; turned 5 and told, 4 of 4 and 89%. The one miss is a straight-camera flight (too far for 17 s), so the differences are the spread between runs. The setting is in the node (build first26, unit tests), 0 by default, and the angle need not be measured for the follow. Not flown: the turned camera with GPS off, where the ground speed from the picture would be turned with it.
- 2026-12-18, 06:11: 6 of `turn1`'s 16 flights were disturbed by other work on the PC (pictures stalled up to 1.65 s; `steady.py`): all four of line_01, 07_c10on and 10_d5on. Of the ten clean ones the turned camera was good in 7 of 7 (three of them 10 degrees off and the node not told), the straight one in 2 of 3. The answer stands.
- 2026-12-20: **measured from two real flights: the lens looks about 5 degrees to the LEFT of the nose** (give or take some 3). The speed read from the ground is turned to the right of GPS's: for every m/s ahead 0.085 and 0.083 m/s to the right in flights 40 and 41, 4.8 degrees each; flying backwards 5.3. The autopilot's own heading error (up to 3 degrees in flight 40) is in it. With GPS the turn cost the follow nothing (`turn1`, 2026-12-18); **without GPS it matters** (F9, same day). `camera_yaw_deg` about -5 is the value to try; it is 0 on the drone. Script of the session, on branch `ground-speed`'s replay.
- 2026-12-20, 15:54: Gazebo without GPS, the simulated lens turned 5 degrees left: 16 of 16 good told or not; told, the believed place stays within 0.3 to 0.5 m, not told 1.7 to 1.8 m ([[projects/drone/findings/finding-282-with-the-turn-corrected-the-follow|finding 282]]). To measure on the bench, then `camera_yaw_deg` into the package.
