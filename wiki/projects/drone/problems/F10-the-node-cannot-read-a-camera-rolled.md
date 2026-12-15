---
title: >-
  F10: The node cannot read a camera rolled 90 degrees
category: projects
tags: [drone, problem, follow]
node: problem
id: F10
area: follow
status: done
track: software
sources:
  - "conversation"
created: 2026-12-12T00:42:05Z
updated: 2026-12-12T20:50:09Z
summary: >-
  The node cannot read a camera rolled 90 degrees
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-12
---

# F10: The node cannot read a camera rolled 90 degrees

**Status:** found (2026-12-11, while checking the camera's mount; not yet weighed against the list) · **Area:** follow · **Who:** software. **The owner cannot move the camera (2026-12-11), so the roll stays and this is needed** (options 2 and 3 on [[references/drone-camera-mount-as-built]]).

## Problem and evidence

The AI Camera is taped on rolled 90 degrees to the left ([[references/drone-camera-mount-as-built]]), so the picture's x axis is the world's vertical. The node assumes an upright picture and has no roll setting: `image_width` and `image_height` are 1280 and 960 in `node/config/sim.conf` and `bench.conf`; the lens angles and the tilt (`camera_pitch_deg`) are read in `node/src/control/target_geometry.cpp`; a search of `node/src` for a rotate, transpose or roll of the picture finds none in `camera_source.cpp` or `imx500_decode.cpp`. Fed this camera as it is, the yaw loop would steer on the wearer's height in the picture and the range from the box's height would read the box's width.

## Fix

Add `camera_roll_deg` (0, 90, 180 or 270; default 0, so no earlier run changes):
- **do not turn the full picture** (2.2 to 11 ms a frame on the Pi, [[projects/drone/findings/finding-136-turning-the-whole-camera-picture-costs|finding 136]]). Keep frames as the sensor delivers them and turn only what needs it: boxes into the upright picture's coordinates (a formula, about 2 ns each); the crops the shirt checks read (0.05 to 0.3 ms); the shrunken 320 by 240 picture for the Pi's own detector (`ncnn::kanna_rotate_c3` type 8, 0.12 ms); the ground-flow tracker keeps working in the sensor's picture and its vectors are turned. Set the node's `image_width` and `image_height` to the turned size (960 by 1280) for everything downstream, and keep recording raw (the PC turns it for the overlay);
- turn the on-camera detector's boxes the same way in `imx500_decode` (its inference window stays the whole sensor);
- swap the lens's horizontal and vertical angles for a turned picture, and give `sim/flight_profile.json` a roll entry that `--sync` writes into the config files and the Gazebo camera (so a closed-loop run is rolled the same way);
- let `video_path` take the same setting, so an upright simulated clip turned 90 degrees, or a recorded rolled clip, runs through the node.

## Test and pass mark

1. A unit test: a box turned through the setting lands where the upright box lands, for all four rolls.
2. `vision_replay` on a simulated clip, once upright and once turned 90 degrees with `camera_roll_deg=90`: the same tracks and lock events, boxes within one pixel after turning back.
3. A closed-loop Gazebo follow with the camera rolled and `camera_roll_deg=90` scores inside the upright baseline's band.

This does not help the camera's own detector, which sees the sideways picture first: [[projects/drone/problems/D11-the-cameras-own-detector-sees-people-sideways|D11]].

## Options from research

[[references/drone-ai-camera-focus-and-rotation-research]] (2026-12-11): `rpicam-hello --rotation 90` is refused by rpicam-apps' own check, and libcamera lets only the sensor flip (a transpose is dropped), so no camera or ISP setting turns the picture; the usual answer online is to turn it in software or only for display. That is why this problem is solved in the node, not in the camera's settings.

## History

- 2026-12-11: found while checking the camera's mount after the owner's photos; logged from the state of round R030.
- 2026-12-11: the mount's effects and the order of the changes are on [[projects/drone/plan/camera-mount-changes|what the mount changes]].
- 2026-12-12 12:00 ([[projects/drone/findings/finding-157-the-node-reads-a-sideways-camera|finding 157]]): built. Tests 1 and 2 pass. The ground speed turns its own shrunken picture rather than its vectors, and the chip's boxes are turned in the pipeline, not in `imx500_decode`. Left: test 3 (the rolled follow, queued), the roll in `sim/flight_profile.json` and the config files, and a person in front of the real camera.
- 2026-12-12 15:55 ([[projects/drone/findings/finding-163-the-follow-flies-as-well-with|finding 163]]): test 3 passes, 6 of 6. The roll is in `sim/flight_profile.json` and the drone's config file. Done; the Pi still has to be synced.
