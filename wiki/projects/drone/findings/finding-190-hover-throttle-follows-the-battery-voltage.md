---
title: >-
  Finding 190: Hover throttle follows the battery voltage, from 50 percent at 12.4 V to 61 percent at 10.2 V
category: projects
tags: [drone, finding, audit]
node: finding
id: 190
number: 190
status: recorded
sources:
  - "data/flight-review-2026-12-15/crossflight.txt"
created: 2026-12-15T15:46:21Z
updated: 2026-12-15T15:46:21Z
summary: >-
  Hover throttle follows the battery voltage, from 50 percent at 12.4 V to 61 percent at 10.2 V
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-15
---

# Finding 190: Hover throttle follows the battery voltage, from 50 percent at 12.4 V to 61 percent at 10.2 V

*Measured 2026-12-15, 10:55-12:10 EST, from the saved logs of flights 13, 23, 27, 28, 29, 30, 32 and 34. No flight and no connection to the drone.*

## What was found

While the drone is in the air, the push of its motors per kilogram follows one law across eight flights and two states of the battery:

**f = 0.255 x (u x V)^2** in m/s2, where u is the motor command (0 to 1, the rms of the four) and V the pack voltage.

| Pack voltage | Command that holds the drone up |
|---|---|
| 12.4 V | 0.50 |
| 12.0 V | 0.52 |
| 11.5 V | 0.54 |
| 11.0 V | 0.56 |
| 10.5 V | 0.59 |
| 10.2 V | 0.61 |

- 73 half-second blocks. Predicting each flight from the other seven is off by 0.89 m/s2 rms (9% of the weight). With the voltage's power left free it comes out at 2.98 and the error is 0.46 m/s2; with no voltage in the law it is 2.65 m/s2.
- PX4's own hover estimate, where it was valid, shows the same step: 0.504 in flight 30 (11.4 V) and 0.590 in flight 34 (10.2 V), a ratio of 1.17 against 1.16 here. It sits about 5% lower; it estimates the thrust request, not the motor command. ^[inferred]
- The push points 10.5 degrees forward of the body's up axis (sd 0.9; 9.5 to 10.8 per flight). That agrees with the 10 degrees set in PX4 on 2026-12-13 ([[projects/drone/findings/finding-197-the-motor-axes-were-set-to|finding 197]]).
- The battery: 57 to 70 milliohm in seven flights (88 in flight 13, which had 1.3 s in the air) and 12 to 14 A in the air, so about 0.8 V of sag. Unloaded it stood at 12.3 to 12.4 V in the fifth session and 11.2 V in the sixth.

## What this means for the simulated drone

- The model fitted to flight 13 ([[projects/drone/findings/finding-185-cross-flight-gazebo-model-and-altitude|finding 185]]) holds itself up at a command of 0.476 at any voltage. That matches flight 13 alone (0.468 at 11.6 V, two blocks during a throttle cut). At 10.2 V the real drone needs 0.61 to 0.62.
- This is the gap [[projects/drone/findings/finding-189-altitude-mode-flights-18-through-34|finding 189]] left open (0.476 simulated against 0.62 real). The voltage explains it; a different mass is not needed.
- The low-battery case in [[projects/drone/findings/finding-189-altitude-mode-flights-18-through-34|finding 189]] lowered only the motors' top speed, which a hover never reaches, so its hover command stayed at 0.47.

## What this does not show

- The mass. The law is per kilogram; neither the thrust nor the weight is known alone.
- Anything above a command of 0.67. At full command and 11.1 V the law gives 3.2 times the weight, which is an extrapolation.
- Motor speed (not logged) and voltages under 10.0 V.

## Record

`data/flight-review-2026-12-15/crossflight.py`, sections 2 and 3; its output is `crossflight.txt` beside it. The windows in the air are listed at the top of the script; each ends at least 0.3 s before the kill. Accelerations are from `sensor_combined` (160 a second), commands from `actuator_motors` (10 a second), volts and amps from `battery_status` (5 a second).

## Leads to

[[projects/drone/problems/S7-the-qav250-model-is-built-from-estimates|S7]]: refit the simulated QAV250 to this law, with the battery in it. [[projects/drone/plan/one-button-takeoff|the one-button take-off plan]].
