---
title: >-
  Finding 202: Flight 34 climbed when PX4's ten-second ground-effect protection ran out with the barometer still reading low
category: projects
tags: [drone, finding, audit]
node: finding
id: 202
number: 202
status: recorded
sources:
  - "data/flight-review-2026-12-14/Sixth/log_34.ulg"
created: 2026-12-15T16:15:33Z
updated: 2026-12-15T16:15:33Z
summary: >-
  Flight 34 climbed when PX4's ten-second ground-effect protection ran out with the barometer still reading low
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-15
---

# Finding 202: Flight 34 climbed when PX4's ten-second ground-effect protection ran out with the barometer still reading low

*Read 2026-12-15, 15:00-15:25 EST, from the logs of flights 23 and 27 to 34, the video heights of [[projects/drone/findings/finding-201-against-the-videos-the-autopilots-height|finding 201]], and PX4's source at the version on the Pixhawk (935addf1d6). No flight.*

## What was found

| Video time, flight 34 | What happened |
|---|---|
| 101.1 to 104.1 s | the take-off ramp; the land detector reports "in ground effect" |
| 102.1 s | the estimator switches its ground-effect protection on: a barometer that reads low is left out |
| 104.0 s | the drone leaves the floor (video) |
| 104 to 113 s | it flies 0.2 to 0.7 m up; the barometer reads 0.2 to 2 m low; the autopilot's height holds at 0.2 to 0.35 m |
| 114.2 s | the protection switches off, 10 s after the land detector last asked for it |
| 113 to 117 s | the barometer reads 1.0 to 1.9 m low; the autopilot's height falls from 0.22 to -0.24 m, toward it |
| 114 to 122 s | the drone climbs from 0.85 to 2.87 m (video) with the stick below the middle |

- Once the protection was gone the estimator took the low barometer for a real descent, and in Altitude mode the autopilot answered with thrust. ^[inferred]
- Flight 34 is the only one that flew past the ten seconds. In the other eight the protection was still on at the kill.
- In those eight the errors of [[projects/drone/findings/finding-201-against-the-videos-the-autopilots-height|finding 201]] built up with the protection on. The height then rests on the accelerometer, and on the barometer only when it reads high.

## Where this is in PX4 1.18

- The land detector reports "in ground effect" during the take-off ramp, below `EKF2_GND_MAX_HGT` when a distance sensor is fitted, or in a straight descent (`MulticopterLandDetector::_get_ground_effect_state`).
- The estimator keeps the protection for 10 s after the last such report (`GNDEFFECT_TIMEOUT` in `src/modules/ekf2/EKF/common.h`; fixed in the source, not a setting). While it is on, a barometer reading low by less than `EKF2_GND_EFF_DZ` (4 m) is left out (`baro_height_control.cpp`).
- There is no correction of the barometer for thrust. `EKF2_PCOEF_*` corrects for air speed only. PX4's page on static pressure (`docs/en/advanced_config/static_pressure_buildup.md` in the checkout) speaks of foam-filled vent holes in a closed hull, against pressure from flying speed; it does not speak of foam over the sensor or of thrust. (Corrected 2026-12-16: this page first said that PX4 puts foam over the openings first.)

## What could be changed

None of these is tried.

| Option | What it is | Note |
|---|---|---|
| GPS height and vertical speed in the estimate | already set (`EKF2_GPS_CTRL` 7) | works only once GPS is accepted, so outdoors ([[projects/drone/findings/finding-193-gps-position-was-accepted-in-2|finding 193]]) |
| GPS as the height reference (`EKF2_HGT_REF` 1) | a setting | the barometer's offset is then estimated against GPS. PX4's guide advises against dropping the barometer altogether |
| Foam over the Pixhawk's barometer openings | a piece of dark open-cell foam | ArduPilot: the case should hold foam over the barometer. No measured gain found (search of 2026-12-16; forum reports go both ways). It slows gusts and keeps light off; a steady pressure rise under the frame passes through it ^[inferred] |
| A thrust correction for the barometer | a change to PX4's source and our own firmware build | on the ground the error follows the thrust closely ([[projects/drone/findings/finding-192-the-barometer-reads-1-to-3|finding 192]]); in the air it scatters by 0.5 m |
| A distance sensor | a part | keeps the protection on for as long as the drone is low; no sensors are to be added |
| Trusting the barometer less (`EKF2_BARO_NOISE`, now 3.5 m) | a setting | already wide |

## What this does not show

- That any option cures it, or how the estimate behaves outdoors with GPS: not flown, not simulated.
- Why the barometer still read low at 0.5 m up.

## Record

`estimator_status_flags.cs_gnd_effect`, `vehicle_land_detected.in_ground_effect` and `takeoff_status` in the nine logs under `data/flight-review-2026-12-14/`; video times by the offsets in `sync.txt` there. Estimator flag on and off (video s): 23: 174.5-189.2, kill 183.6; 27: 152.3-163.6, kill 158.0; 28: 179.0-192.9, kill 183.1; 29: 208.2-218.9, kill 213.3; 30: 232.1-244.1, kill 239.0; 31: 18.6-29.8, kill 24.2; 32: 45.7-57.8, kill 53.7; 33: 77.2-87.9, kill 82.3; 34: 102.1-114.2 and 120.8-139.5, kill 132.2.

## Leads to

[[projects/drone/problems/S27-the-simulated-barometer-has-none-of-the|S27]]: the lapse after ten seconds is a test of its own. [[projects/drone/problems/H9-the-autopilots-height-settings-are-not-set|H9]]: the settings to try. [[projects/drone/plan/one-button-takeoff|The one-button take-off plan]].
