---
title: >-
  Finding 278: The simulated compass read a quarter turn off when the drone tilted
category: projects
tags: [drone, finding, audit]
node: finding
id: 278
number: 278
status: recorded
sources:
  - "conversation"
created: 2026-12-20T18:37:12Z
updated: 2026-12-20T18:37:12Z
summary: >-
  The simulated compass read a quarter turn off when the drone tilted
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-20
---

# Finding 278: The simulated compass read a quarter turn off when the drone tilted

*2026-12-20. Problem [[projects/drone/problems/F12-the-heading-drifts-with-gps-off|F12]].*

## What was found

**1. PX4 v1.18.0 reads Gazebo Harmonic's compass a quarter turn round the vertical off** (`GZBridge::magnetometerCallback`; PX4's own comment there names the odd axes). Level, only the declination is wrong by a steady amount; tilted, nose-up looks like leaning sideways. Measured at ten held attitudes with nothing else running: the readings fit exactly with the quarter turn and not without it. In our flights it bent the compass heading by 21 degrees on average. GPS hides it within some seconds of moving; **without GPS it was most of the heading swing** of findings [[projects/drone/findings/finding-139-with-gps-off-a-heading-swing|139]] and [[projects/drone/findings/finding-140-two-settings-keep-the-heading-from|140]].

**2. A second fault beside it:** PX4 started from the magnetic declination saved for the drone's home, 14 degrees from that of the simulated place.

**3. Put right** by `"compass": "right"` in a case: PX4's own compass simulator (`SENS_EN_MAGSIM`), a model without Gazebo's (`qav250_logs_turn06_nomag`), the autopilot's level turned by `SENS_BOARD_Y_OFF` as on the real drone, the place's own declination. Cases without the key fly as before.

| Set, 2026-12-20, Gazebo | Good | Largest heading error, middle (worst) |
|---|---|---|
| nogps1: no GPS, old compass, the 12 rehearsal walks | 12 of 12 | 21 degrees (32) |
| nogps2: no GPS, compass right, the same 12 | 12 of 12 | 7 degrees (15) |
| nogps2: crouches and walls / turning walks | 4 of 4 / 5 of 8 | |
| compass_real: GPS, the compass 41 degrees off at rest and 61 in the air | 12 of 12 | 11 degrees (16) |

**4. The real compass.** Checked against GPS motion (the accelerometer's push against the change of GPS speed; within 1 degree of the truth on six simulated flights):

| Flight | Compass at rest | In the air | Autopilot at the end |
|---|---|---|---|
| 39, 2026-12-19, dusk | 41 degrees off | 61 | 15 |
| 40, 2026-12-20 | 4 | 1 | 3 |
| 41, 2026-12-20 | 7 | 6 | 1 |

So the 41 degrees belonged to the place of that take-off, not to the mounting. With such an error and GPS the follow still worked in the simulator.

## Record

`tools/one_button/takeoff_case.py`, `tools/ground_flow/no_gps_check.py`; sets `nogps1`, `nogps2`, `compass_real`.
