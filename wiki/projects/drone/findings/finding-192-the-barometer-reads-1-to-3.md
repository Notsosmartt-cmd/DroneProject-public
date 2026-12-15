---
title: >-
  Finding 192: The barometer reads 1 to 3 m low when the motors spin up on the ground
category: projects
tags: [drone, finding, audit]
node: finding
id: 192
number: 192
status: recorded
sources:
  - "data/flight-review-2026-12-15/crossflight.txt"
created: 2026-12-15T15:46:23Z
updated: 2026-12-15T15:46:23Z
summary: >-
  The barometer reads 1 to 3 m low when the motors spin up on the ground
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-15
---

# Finding 192: The barometer reads 1 to 3 m low when the motors spin up on the ground

*Measured 2026-12-15, 11:40-12:10 EST, from the saved logs of flights 18 to 34 and the two videos of [[projects/drone/findings/finding-191-measured-from-the-video-the-autopilot|finding 191]]. No flight.*

## What was found

**On the ground.** From arming until the motor command first passes 0.38 (too little to lift), the barometer's height falls as the thrust rises.

| | |
|---|---|
| Flights where it reads low | 16 of 17 (flight 34: no change) |
| How low, just before a command of 0.38 | 0.4 to 1.4 m, at 41 to 56% of the weight |
| False height per 1.0 of the weight | -3.6 m (middle half of the flights: -4.1 to -3.3) |
| How closely it follows the thrust | correlation -0.81 to -0.95 in 13 of the 17 |
| Flight 30, half a second before lift-off | -3.1 m at a command of 0.43 |

**Leaving the ground.** In flight 30 the reading came back from -3.1 m to -0.3 m within 1.5 s, by the time the video shows the drone 0.3 to 0.5 m up.

**In the air.** At the kill in flight 30 the barometer read 1.0 to 1.9 m under the height in the video. In flight 34 it lost 1.4 to 1.7 m against the video between 110 and 116 s, with the thrust unchanged.

**What PX4 does about it** (version 1.18, the settings in log 34):

- A dead zone for a barometer that reads low near the ground: `EKF2_GND_EFF_DZ` 4.0 m, `EKF2_GND_MAX_HGT` 0.5 m, both at their defaults. It switches off 10 s after it was last set (`GNDEFFECT_TIMEOUT` in the EKF's `common.h`).
- With it, the autopilot's own height moved only -0.46 to +0.28 m before lift-off.
- This firmware has no correction of the barometer for thrust: the sensors module has only `SENS_BARO_QNH` and `SENS_BARO_RATE`.
- `EKF2_HGT_REF` is 0, the barometer, since 2026-12-13 ([[projects/drone/findings/finding-186-voltage-filter-and-barometer-reference-applied|finding 186]]); `EKF2_GPS_CTRL` is 7, so GPS height and speed are also used once GPS is accepted ([[projects/drone/findings/finding-193-gps-position-was-accepted-in-2|finding 193]]).

## What this does not show

- The cause. Air pushed under the frame raises the pressure at the Pixhawk; where the reading goes once the drone is clear of the floor was seen in two flights only. ^[inferred]
- The same over grass or outdoors: every flight was indoors, over carpet or tile.
- Whether GPS height would hold the estimate better: not flown and not simulated.

## Record

`data/flight-review-2026-12-15/crossflight.py`, section 4, output `crossflight.txt`. The thrust is taken from the law of [[projects/drone/findings/finding-190-hover-throttle-follows-the-battery-voltage|finding 190]]. The barometer is `vehicle_air_data` (5 a second), counted from its mean before the motors turn.

## Leads to

[[projects/drone/problems/S27-the-simulated-barometer-has-none-of-the|S27]]. [[projects/drone/problems/H9-the-autopilots-height-settings-are-not-set|H9]]: the two settings named there can now be tried in simulation against this error; putting them on the Pixhawk stays the owner's step.

The error in the air from nine flights, not two: [[projects/drone/findings/finding-201-against-the-videos-the-autopilots-height|finding 201]]. The ten-second limit seen at work: [[projects/drone/findings/finding-202-flight-34-climbed-when-px4s-ten|finding 202]].
