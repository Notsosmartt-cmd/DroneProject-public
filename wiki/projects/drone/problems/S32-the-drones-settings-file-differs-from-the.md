---
title: >-
  S32: The drone's settings file differs from the settings the take-offs and hand-overs were tested with
category: projects
tags: [drone, problem, simulator]
node: problem
id: S32
area: simulator
status: in-progress
track: software
found_in: finding-214
sources:
  - "conversation"
created: 2026-12-16T17:42:52Z
updated: 2026-12-16T17:43:10Z
summary: >-
  The drone's settings file differs from the settings the take-offs and hand-overs were tested with
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-16
---

# S32: The drone's settings file differs from the settings the take-offs and hand-overs were tested with

## Problem and evidence

Found 2026-12-16, 12:40, while the Pi was put into the loop. The simulated take-offs and hand-overs start the Pi's program from `node/config/sim.conf` and settings on its command line; the drone would start it from `node/config/bench.conf`. Compared line by line, beside the differences that must be there (cable, camera, places of the models):

| Setting | Tested | The drone's file | What it would have done |
|---|---|---|---|
| `camera_above_body_m` | 0.045 | 0.242, the simulator's stock drone | by the arithmetic the Pi holds the drone 0.2 m too high |
| `camera_ahead_of_body_m` | 0.08 | not set (0) | every distance 8 cm short |
| `camera_pitch_deg` | -11.62, with the level setting | -22 | right without the level setting only |
| `forward_enabled` | true | false | turns toward the wearer, never follows |
| `source` | vision | sweep, a scripted stand-in | ignores the camera |
| `camera_delay_s` | 0 in the simulator | 0, now 0.095 | [[projects/drone/findings/finding-216-the-camera-chips-answer-is-95|finding 216]] |
| `takeover_seen_only`, `takeover_min_empty_s` | on from `walk1` | not set | [[projects/drone/problems/L17-the-lock-flips-many-times-a-second|L17]] |

## Fix

Done: the camera's place in `bench.conf`; the rest, which belongs to a follow flight with the level setting, in the package (`tools/one_button/package/pi-follow.txt`). `takeoff_case.py` reads that very file when a case flies with `"pi": true`: the Pi's program on the real Pi, from its own file, the PC playing the AI Camera.

## Test and pass mark

`tools/one_button/cases/pi1.json`: three hand-overs and three with a walking wearer, the marks of `hand4` and `walk1`; the Pi works on 13 or more pictures a second and is never throttled.

## History

- 2026-12-16, 12:50: files changed, six flights queued.
- **The owner's to measure, not a wait for the simulator:** the lens above and ahead of the Pixhawk's middle (0.045 and 0.08 m are estimates from the model), and the wearer's exact height (1.80 m stands for the owner's 1.75 to 1.85 m). 5 cm on either moves the held height by about as much.
- 2026-12-16, 12:50: the owner: use 1.80 m for the wearer's height for now. It is what the profile and `bench.conf` already hold. Left to measure: the lens's place.
