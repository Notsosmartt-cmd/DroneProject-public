---
title: >-
  S15: The simulated camera is not the one on the drone
category: projects
tags: [drone, problem, simulator]
node: problem
id: S15
area: simulator
status: done
track: software
found_in: 2026-12-11
sources:
  - "conversation"
created: 2026-12-12T02:01:29Z
updated: 2026-12-18T10:26:59Z
summary: >-
  The simulated camera is not the one on the drone
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-12
---

# S15: The simulated camera is not the one on the drone

## Problem and evidence

Gazebo, the node's settings, the truth tools and the score tools all take the camera from `sim/flight_profile.json`: upright, 1280 by 960, 25 degrees down, 0.242 m above and 0.12 m ahead of the body's centre (the simulated drone's own mount). The one on the drone is rolled 90 degrees left, level, turned a little left and at another place ([[references/drone-camera-mount-as-built]]). So no follow flown so far, the 2.5 m baseline included, shows what the built drone would do; results that do not depend on where the camera looks (the lock's rules, the crash fixes) stand.

The rendered sets are upright pictures too. For the Pi's own detector that is right once the picture is turned; for the camera's own detector it is not (D11). The two video test sets have the wide shape and the wearer centred whole in the picture, so they do not test a tall, narrow picture with the feet cut off.

## Fix

A second camera entry in the profile, "as built", beside the present one: roll, tilt 0, turn, place. Because a rolled camera turned back upright is the same picture as an upright 960 by 1280 camera, the first flights need no roll in the node: a level 960 by 1280 camera in Gazebo with 52.2 degrees across. The rolled picture itself is needed only to test F10. `--sync` and `--check` then cover both; the truth and score tools read the size from the profile.

## Test and pass mark

`flight_profile.py --check` passes for both cameras; a hover in Gazebo puts the wearer where the geometry says (feet visible from 3.06 m at 2 m up); then the follow baseline flown on the as-built camera and recorded as the new one.

## History

- 2026-12-11: found while checking what the camera's mount changes ([[projects/drone/plan/camera-mount-changes]]).
- 2026-12-11 22:35 ([[projects/drone/findings/finding-143-with-the-camera-as-mounted-the|finding 143]]): the as-built camera is in the profile (`camera_as_built`), in Gazebo (`run_sim.sh --camera asbuilt`) and in the tools (`DRONE_CAM=asbuilt`), and has flown 12 engaged follows. Left: the turn to the left (F14), the rolled picture itself (for F10) and the new baseline once the owner has chosen the follow place.
- 2026-12-12 01:00: the as-built camera in the profile is now tilted 16 degrees down ([[projects/drone/findings/finding-146-the-cameras-tilt-read-from-the|finding 146]]); `ASBUILT_TILT` or `tools/follow_places.py --tilt` sets another for a test.
- 2026-12-12 ([[projects/drone/findings/finding-148-a-card-and-string-measurement-puts|finding 148]]): the as-built camera's tilt is now about 22 degrees down (owner's card-and-string reading), not level; the simulator's camera needs roll 90 degrees left and about 22 degrees down, the profile's 25 is within 3 degrees of it.
- 2026-12-12 (recommendation, [[projects/drone/findings/finding-148-a-card-and-string-measurement-puts|finding 148]]): set the as-built camera's `tilt_down_deg` in `sim/flight_profile.json` to 22.0 (it holds 16, a weaker picture-based estimate), source the owner's card-and-string reading, then `--sync` and `--check`; not done while a Gazebo chain was running (the Gazebo camera file would change under it). Also run the as-built follow at `ASBUILT_TILT` 18 and 26 to show the follow does not depend on the exact tilt.
- 2026-12-12 01:25: the as-built camera is at 22 degrees ([[projects/drone/findings/finding-148-a-card-and-string-measurement-puts|finding 148]]). What to do when the tilt changes: `docs/CAMERA_TILT_CHANGE.md`.
- 2026-12-12 — [[projects/drone/rounds/R035-compare-the-as-built-camera-with-the|R035]] recorded the matched five-seed normal and crossing baseline for the 22-degree upright portrait profile. The visibility suite uses that profile. Yaw and tighter physical tilt calibration remain measured-hardware questions.
- 2026-12-18: **closed.** `flight_profile.py --check` passes for both cameras; the follow baseline on the as-built camera is round R035; where the feet leave the picture was read off 82,000 pictures of it ([[projects/drone/findings/finding-222-the-camera-looks-too-high-for|finding 222]]); every take-off and follow set since `walk8` flies it. The turn to the left costs the follow nothing up to 10 degrees ([[projects/drone/problems/F14-the-camera-looks-a-little-left-of|F14]]). Left to measuring, not to the simulator: the lens itself ([[projects/drone/problems/F6-the-cameras-lens-its-tilt-and-the|F6]]).
