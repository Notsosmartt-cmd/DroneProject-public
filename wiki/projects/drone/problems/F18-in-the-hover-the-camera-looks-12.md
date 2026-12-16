---
title: >-
  F18: In the hover the camera looks 12 degrees down, not the 22 measured on the bench
category: projects
tags: [drone, problem, follow]
node: problem
id: F18
area: follow
status: found
track: software
found_in: S28
sources:
  - "conversation"
created: 2026-12-16T06:52:24Z
updated: 2026-12-16T06:52:24Z
summary: >-
  In the hover the camera looks 12 degrees down, not the 22 measured on the bench
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-16
---

# F18: In the hover the camera looks 12 degrees down, not the 22 measured on the bench

## Problem and evidence

The camera was measured 22 degrees down with the drone standing level ([[projects/drone/findings/finding-148-a-card-and-string-measurement-puts|finding 148]]). The drone does not hover level: the rotors lean 10.4 degrees forward, so it hovers 10.4 degrees nose-up ([[projects/drone/findings/finding-206-the-simulated-drone-fitted-to-eight|finding 206]]), and the camera then looks about 11.6 degrees down.

- With the Pixhawk's level as it is now, its pitch reading holds the 10.4 degrees and `camera_pitch_deg = -22` in `node/config/bench.conf` stays right: the node adds the two.
- With the level trimmed to the hover attitude (one of the three settings of [[projects/drone/findings/finding-210-three-settings-stop-the-slide-and|finding 210]]) the reading is 0 in the hover, and the node has to be given **-11.6**. Left at -22 it would read every distance and height wrong.
- At 2.5 m and 2 m up the feet are 39 degrees below the horizon; the tall picture then reaches 45 degrees down, so they are still in it, with 6 degrees to spare.

## Fix

`camera_pitch_deg` goes with the level trim: one setting decides both. In the take-off package ([[projects/drone/problems/S28-the-one-button-take-off-has-only|S28]]) the two are written together and checked against each other.

## Test and pass mark

The hand-over flights of S28 with the trimmed drone and -11.6: true distance and height within their marks. On the bench, after the trim is set: the Pixhawk's pitch reads about -10 degrees with the drone standing level.

## History

- Found 2026-12-16 while the hand-over from the take-off to the Pi was built.
- 2026-12-16, 05:16: the sign settled in the simulator on the drone as built (`tools/one_button/cases/sign1.json`). `SENS_BOARD_Y_OFF` **+10.38**: PX4 reads -10.6 degrees standing level and -0.1 in the hover, and the take-off stayed within 0.41 m. With **-10.38** it read +10.2, hovered at a reading of 20.6 and slid 8.8 m. On the real board the value is 9.874 (its own -0.506 added). The flight card's check, pitch about -10 on a level table, tells the two apart.
