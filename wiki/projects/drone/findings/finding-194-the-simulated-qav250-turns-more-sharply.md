---
title: >-
  Finding 194: The simulated QAV250 turns more sharply than the logs suggest, and the logs are coarse
category: projects
tags: [drone, finding, audit]
node: finding
id: 194
number: 194
status: recorded
sources:
  - "data/flight-review-2026-12-15/crossflight.txt"
created: 2026-12-15T15:46:25Z
updated: 2026-12-15T15:46:25Z
summary: >-
  The simulated QAV250 turns more sharply than the logs suggest, and the logs are coarse
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-15
---

# Finding 194: The simulated QAV250 turns more sharply than the logs suggest, and the logs are coarse

*Measured 2026-12-15 from the saved logs of flights 23, 27, 30, 32 and 34 and two simulated flights of 2026-12-14. No flight.*

## What was found

| | Real, in the air | Simulated |
|---|---|---|
| Wobble: turning rate above 1 Hz, roll / pitch | 4.7 to 19 / 5.7 to 22 deg/s rms | 0.2 / 0.2 in the automatic hover; 5.5 / 15 when flight 34's sticks are replayed |
| Angular acceleration per unit of torque command | 18 to 64 rad/s2 | 79 to 158 rad/s2 |
| How well a straight line fits it (r2) | 0.13 to 0.57 | 0.52 to 0.93 |

- The simulated drone answers a torque command two to four times more strongly than the real one appears to, and hovers almost without wobble. Both models flown so far carry the same guessed inertia and the motor lag of a larger drone ([[projects/drone/findings/finding-185-cross-flight-gazebo-model-and-altitude|finding 185]]).
- The real figure is a weak fit, because of what the logs hold:

| Logged | Samples a second |
|---|---|
| Accelerometer and gyro for the estimator (`sensor_combined`) | 161 |
| Turning rate and torque command | 50 |
| Attitude | 20 |
| Motor commands, position and height | 10 |
| Barometer, battery, sticks | 5 |
| Motor speed, distance to the ground | not logged |

## What this does not show

- The real drone's inertia or motor lag: at 50 samples a second, with the pilot's hand in the loop, they cannot be separated. Treat "two to four times" as a lead.
- That the rate gains on the Pixhawk are wrong.

## Record

`data/flight-review-2026-12-15/crossflight.py`, sections 6 and 7, output `crossflight.txt`. The simulated logs are `data/flight-review-2026-12-14/test1.5/auto15.ulg` and `replay34_baseline/baseline34.ulg`.

## Leads to

[[projects/drone/problems/S7-the-qav250-model-is-built-from-estimates|S7]]: in the take-off tests the torque response is varied from 0.3 to 1.0 of the present model's, since the logs cannot fix it. For the next real flight, faster logging (`SDLOG_PROFILE`) would settle it; that is a setting on the Pixhawk and the owner's step.
