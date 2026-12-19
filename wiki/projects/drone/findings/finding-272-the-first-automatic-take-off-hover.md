---
title: >-
  Finding 272: The first automatic take-off, hover and landing of the real drone
category: projects
tags: [drone, finding, audit]
node: finding
id: 272
number: 272
status: recorded
sources:
  - "conversation"
created: 2026-12-19T23:11:40Z
updated: 2026-12-19T23:11:40Z
summary: >-
  The first automatic take-off, hover and landing of the real drone
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# Finding 272: The first automatic take-off, hover and landing of the real drone

## What was found

2026-12-19, 18:04, in the dark, the owner's fourth outing with the take-off package: one press, and the drone took off, hovered and landed by itself. Follow was off. No stick moved.

| | Measured | Mark or simulator |
|---|---|---|
| Off the ground | nose first, level by 2.5 s, climbing from 3 s | as in the simulator |
| Height, by the Pixhawk | 1.4 to 1.8 m from 6 s on | asked 1.5 |
| Place, last 30 s of the hover | 0.16 m from its middle typically, 0.34 m at most | 1.0 m |
| Farthest from the start | 0.95 m, at 5 s | 1.0 m |
| Lean in the hover | 3.5 degrees typically, 6.3 at most | 25 |
| Turn | 15 degrees to the left in the climb, then held | |
| Landing | about 5.7 s from the order, 0.07 m sideways, motors off by themselves 2 s later | 6 to 8 s |
| Motor orders in the hover | 0.50, 0.51, 0.51, 0.56 | 0.52 to 0.57 |
| Battery | 12.2 V before, 11.1 V at the end, about 13 A | |
| GPS | speed accuracy 0.13 to 0.36 m/s, 23 satellites | |

- The height is the Pixhawk's own; its barometer read 1.5 m too low after the landing, so the true height is not known better than that. No film from outside was measured.
- **Why it flew now:** the front left propeller, seated and tightened again by the owner, pulls: about 21 A at full order by the fit, 1 A an hour earlier; all four between 15 and 23 ([[projects/drone/problems/H18-the-rear-left-propeller-slipped-on-its|H18]]).

**The camera in that flight** (the Pi looking only, in the dark, 4 to 6 m): the wearer held in 553 of 560 pictures, never lost to somebody else. A second person stood beside them: 390 answers "not the shirt", 9 unsure, 10 "shirt", at most 2 pictures running.

**The try just before it, 18:03, did not leave the ground:** the throttle stood 18% up at the press and was let down to the bottom within half a second. PX4 took that movement, 2.2 a second against a limit of 2.0, for the pilot taking over, went to Position mode and switched the motors off after 10 s. Nobody meant to take over (the owner). The radio's older rule would have refused the press ([[projects/drone/problems/H15-a-bump-of-the-throttle-while-reaching|H15]]).

## Record

`sim/flights/real/field_2026-12-19_flew/` (not in git): `log_38.ulg` the try, `log_39.ulg` the flight, videos 005 and 006, the Pi's files. Scripts in `data/flight-review-2026-12-19/`: `sticks.py`, `amps_flew.py`, `lift.py`.

## Leads to

Flight 2, the follow, in daylight. [[projects/drone/problems/H12-the-take-off-settings-and-the-radios|H12]], [[projects/drone/problems/H16-the-press-met-a-moment-without-gps|H16]], [[projects/drone/problems/H17-the-first-automatic-take-off-tipped-onto|H17]], [[projects/drone/problems/H18-the-rear-left-propeller-slipped-on-its|H18]].
