---
title: >-
  Finding 193: GPS position was accepted in 2 of 27 flight logs, and automatic take-off needs it
category: projects
tags: [drone, finding, audit]
node: finding
id: 193
number: 193
status: recorded
sources:
  - "data/flight-review-2026-12-15/crossflight.txt"
created: 2026-12-15T15:46:24Z
updated: 2026-12-15T15:46:24Z
summary: >-
  GPS position was accepted in 2 of 27 flight logs, and automatic take-off needs it
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-15
---

# Finding 193: GPS position was accepted in 2 of 27 flight logs, and automatic take-off needs it

*Counted 2026-12-15 from the saved logs of flights 8 to 34 and PX4's source at the version on the Pixhawk (935addf1d6). No flight.*

## What was found

| | |
|---|---|
| Logs with a horizontal position the autopilot accepted | 2 of 27: flight 13 (65% of the log) and flight 14 (73%) |
| The check that failed in the other 25 | the receiver's own speed accuracy: 0.55 to 0.76 m/s against a limit of 0.5 (`EKF2_REQ_SACC`); often the drift checks as well |
| Satellites used | 20 to 26, indoors |
| The two that passed | speed accuracy 0.42 and 0.44 m/s |

- PX4 will not enter Takeoff mode on a multicopter without a local position (`src/modules/commander/ModeUtil/mode_requirements.cpp`, lines 172 to 180). `COM_ARM_WO_GPS` 1 lets the drone arm without GPS; it does not change this.
- So a one-button take-off cannot start where these flights were made. It needs open sky, or another position source that PX4 accepts.
- Every flight from 18 on was in Altitude mode, which does not hold a place over the ground.

## What this does not show

- How good the GPS is outdoors on this drone: the Pi, the camera and the wiring are close to the receiver, and no outdoor log exists.

## Record

`data/flight-review-2026-12-15/crossflight.py`, section 1, output `crossflight.txt`. Earlier single looks at the same thing: [[projects/drone/findings/finding-187-stationary-altitude-and-indoor-gps-live|finding 187]], [[projects/drone/findings/finding-189-altitude-mode-flights-18-through-34|finding 189]].

## Leads to

[[projects/drone/plan/one-button-takeoff|the one-button take-off plan]], step 3 of "Before the real drone". In simulation the take-off is flown with GPS of this quality and with GPS arriving late.
