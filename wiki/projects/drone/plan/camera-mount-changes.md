---
title: >-
  What the camera's mount changes
category: projects
tags: [drone, plan, camera, mount]
sources:
  - "wiki: references/drone-camera-mount-as-built, findings 135 and 136, problems F10, D11, H5, F6"
  - "local: sim/flight_profile.json, node/src/control/target_geometry.cpp, node/src/main.cpp"
created: 2026-12-12T02:10:00Z
updated: 2026-12-12T02:10:00Z
summary: >-
  The camera is rolled 90 degrees left, level and turned a little left, and cannot be moved. What that does to the simulator, the detector and the flight, and the changes it needs, in order.
provenance:
  extracted: 0.6
  inferred: 0.35
  ambiguous: 0.05
base_confidence: 0.6
lifecycle: draft
lifecycle_changed: 2026-12-12
---

# What the camera's mount changes

**Status:** written 2026-12-11. How it sits: [[references/drone-camera-mount-as-built]] (the record; not repeated here). The owner cannot move it, so the software and the simulator have to match it.

**Do not fly a follow on the built drone until 1 to 4 below are done.** As the node is now it would steer on the wrong axis and misread the distance.

> **Changed 2026-12-12:** the camera is no longer level. The owner tilted it on the evening of 2026-12-11 and measured it with a card and string: about 22 degrees down, give or take 2 ([[projects/drone/findings/finding-148-a-card-and-string-measurement-puts|finding 148]]). The roll and the turn are as below. What this page says about the cut-off feet and where to fly was worked out and flown **level**; the new view is being flown (rounds `tilt22*` in `tools/audit/results/follow_places/`). What to do when it changes again: `docs/CAMERA_TILT_CHANGE.md`.

## What it affects

| | Assumed until now | On the drone | Effect |
|---|---|---|---|
| Roll | upright | 90 degrees left | the node would steer on the wearer's height in the picture ([[projects/drone/problems/F10-the-node-cannot-read-a-camera-rolled|F10]]); the camera's own detector sees people lying down, found in 58% of frames against 100% ([[projects/drone/problems/D11-the-cameras-own-detector-sees-people-sideways|D11]]) |
| Tilt | 25 degrees down | level | at 2.5 m behind and 2 m up the feet are out of the picture, and the distance is read from the feet ([[projects/drone/problems/F13-the-level-camera-cuts-off-the-feet|F13]]) |
| Turn | straight ahead | a little left, not measured | the drone drifts to one side as it follows ([[projects/drone/problems/F14-the-camera-looks-a-little-left-of|F14]]) |
| View | 66 degrees across, 52 up and down | 52 across, 66 up and down | the wearer leaves the picture sooner when they step sideways (1.22 m to each side at 2.5 m, was 1.63 m) |
| Simulator | - | - | every follow so far was flown with the assumed camera ([[projects/drone/problems/S15-the-simulated-camera-is-not-the-one|S15]]) |

## What to change, in order

Software (an agent can do all of it without the drone):

1. **Put the as-built camera in the simulator and fly the follow with it** ([[projects/drone/problems/S15-the-simulated-camera-is-not-the-one|S15]]). First, because it shows how much the rest matters.
2. **A distance that works without the feet, and never approach a cut-off person who may be near** ([[projects/drone/problems/F13-the-level-camera-cuts-off-the-feet|F13]]). The safety item.
3. **The roll in the node** ([[projects/drone/problems/F10-the-node-cannot-read-a-camera-rolled|F10]]): turn the boxes, the crops and the shrunken picture, not the whole picture.
4. **Detect on the Pi, not on the camera** ([[projects/drone/problems/D11-the-cameras-own-detector-sees-people-sideways|D11]], option 2), with the picture turned. The cost is the Pi's time: its own detector pipeline took 282 ms a frame and 2.9 of the 4 cores were in use in an earlier measurement, and the ground-flow velocity wants about 1.2 cores more (40 ms a frame at 30 a second), so the two together may not fit. To be measured on the Pi.
5. **The turn to the left** ([[projects/drone/problems/F14-the-camera-looks-a-little-left-of|F14]]): a setting, then its measured value.
6. **Redo what depended on the view:** the picture's height correction ([[projects/drone/problems/F4-at-2-m-up-the-height-rests|F4]]) and the ground-flow velocity ([[projects/drone/problems/F9-the-follow-fails-under-gps-error|F9]]), which both lose the nearest ground; the follow baseline; the Pi's copy of the node.

Hardware (the owner's hands; none of it moves the camera):

7. **Focus the lens** at about 2.5 m ([[projects/drone/problems/H5-the-camera-is-not-here-and-its|H5]]; the steps are on the mount page). The picture is blurred now, and no detector result on it counts until then.
8. **Measure** ([[projects/drone/problems/F6-the-cameras-lens-its-tilt-and-the|F6]]): the tilt, the turn to the left, and how far the lens is above and ahead of the Pixhawk. The node still uses the simulated drone's 0.242 m above. The steps: `docs/CAMERA_ANGLE_GUIDE.md`.
9. **Check that the bottom plate is not in the picture.** In the photo its front edge reaches past the lens, just below it. In the turned picture it would show at the bottom, over the nearest ground.
10. **Hold it firmly.** It is on tape; if the angle shifts, every measured value is wrong.
11. **Look at the brightness outdoors:** about half the picture is above the horizon now, so a bright sky may make the camera darken the wearer. The node sets no exposure. Not tested.

## Where to fly: what the simulator says

**Flown 2026-12-11 ([[projects/drone/findings/finding-143-with-the-camera-as-mounted-the|finding 143]]): 1.8 m up and 3.0 m behind is the closest place that held in every flight** (3 of 3, nearest 1.11 m). 1.8 m up and 3.5 m behind also held (3 of 3, nearest 1.36 m) and is the calmer one for a first real flight. 1.6 m up at 3.0 m, the estimate's pick below, held in 2 of 3. The present goal, 2.0 m up at 2.5 m, failed all three and came within 0.15 m. The choice is the owner's; the profile is unchanged.

## Where to fly: an estimate (2026-12-11)

The owner asked for the best height and distance that stays close, detects well and keeps the other measurements accurate. Worked out from the published lens and the node's equations with `tools/follow_geometry.py` (the as-mounted camera, a 1.8 m wearer); not flown yet.

**Best estimate: the lens 1.6 m up, 3.0 m behind.**

| Lens up | Behind | Feet to the picture's edge, drone level | Wearer in the picture | Distance error from a 5 cm height error | Ground-flow speed error |
|---|---|---|---|---|---|
| 2.0 m (the goal now) | 2.5 m | **cut off by 7 degrees** | 706 px | 0.06 m | 0.04 m/s |
| **1.6 m** | **3.0 m** | **3.8 degrees to spare** | 588 px | 0.09 m | 0.03 m/s |
| 1.8 m | 3.5 m | 4.9 degrees to spare | 504 px | 0.10 m | 0.04 m/s |
| 2.0 m | 4.0 m | 5.7 degrees to spare | 441 px | 0.10 m | 0.04 m/s |

- **The feet decide it.** Detection, the ground-flow speed and the height error hardly change over this range: the wearer stays two to three times taller than the 200 px the torso classifier asks for, and stock YOLO11n found every wearer at 2.5 to 6 m in the simulated clips (finding 135, upright picture).
- **It leaves more room.** At 2.5 m the flown follow came to about 1.0 m when the wearer stopped dead, 1.5 m less than the set distance; 3.0 m would leave about 1.5 m.
- **The cost: the propellers are at shoulder to face height,** not above the head. Guards (F7) and the extra room matter more. 1.8 m up and 3.5 m behind puts them level with the top of the head.
- **It does not replace item 2.** Braking hard lifts the nose by up to 11 degrees (2 m/s2), which cuts the feet off at any of these places.

The goal stays 2.5 m behind at 2 m up until the owner changes it.

## Not affected

The lock's rules, the crash fixes and the shirt classifiers' training pictures: they work on upright crops, which the node gets once the roll is in. A retrained detector for the camera itself (D11, option 3) would need sideways pictures and waits for the owner's yes.
