---
title: >-
  Finding 207: With the barometer as height reference the simulated take-off hovers up to 1 m too high
category: projects
tags: [drone, finding, audit]
node: finding
id: 207
number: 207
status: recorded
sources:
  - "sim/gazebo/baro_error.json"
  - "data/flight-review-2026-12-15/baro_error.txt"
created: 2026-12-16T00:13:10Z
updated: 2026-12-16T00:13:10Z
summary: >-
  With the barometer as height reference the simulated take-off hovers up to 1 m too high
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-16
---

# Finding 207: With the barometer as height reference the simulated take-off hovers up to 1 m too high

*Measured 2026-12-15, 18:10-19:10 EST, on the simulated drone of [[projects/drone/findings/finding-206-the-simulated-drone-fitted-to-eight|finding 206]] with the Pixhawk's saved settings. No flight.*

## What was found

The barometer error measured in nine real flights ([[projects/drone/findings/finding-201-against-the-videos-the-autopilots-height|finding 201]]) now reaches the simulated autopilot. Automatic take-off to 1.5 m, the same five seeds with and without it, height reference `EKF2_HGT_REF` 0 (the barometer, the drone's setting since 2026-12-13):

| Seed | True height with the error | Without |
|---|---|---|
| 1 | 2.12 m (2.05-2.19) | 1.57 m |
| 2 | 1.94 m (1.64-2.17) | 1.54 m |
| 3 | 2.31 m (2.17-2.44) | 1.48 m |
| 4 | 2.53 m (2.44-2.64) | 1.52 m |
| 5 | 1.77 m (1.57-1.88) | 1.52 m |

- The drone hovers 0.3 to 1.0 m too high, and the autopilot reports 1.5 m all the while. The reading drops as the motors spin up; the autopilot takes that as its starting height.
- **With GPS as the height reference** (`EKF2_HGT_REF` 1) two take-offs with the same error hovered at 1.53 and 1.56 m. Those two flew the simulator's other settings; the like-for-like comparison is part of [[projects/drone/problems/S28-the-one-button-take-off-has-only|S28]].
- All ten slid 2.0 to 2.6 m sideways before they settled, the error on or off. That is another fault; see S28.

**The climb of flight 34.** Its measured error, played back while the stick asks for a slow descent: the drone rose from 1.8 to 3.5 m (twice), and began when the ground-effect protection ended, 14 to 15 s after arming. Without the error it sank from 1.6 to 1.0 m (twice). This supports [[projects/drone/findings/finding-202-flight-34-climbed-when-px4s-ten|finding 202]].

**On the ground** the simulated reading drops by 0.8 m in the middle (single readings 0.1 to 1.8) at 41 to 56% of the weight; the logs say 0.4 to 1.4.

## What this does not show

- **Flight 34 itself was not repeated.** The plan was to fly its recorded stick movements. With them the simulated drone slid along the floor and never lifted, four tries, the error on or off, also with the sticks moved 1 s to line up with the arming. The climb above used a simple stick movement of our own: up for 5.5 s, then slightly down. A likely reason is the extra lift near the floor, which the model does not have. ^[inferred]
- The error was measured indoors, over carpet and tile. Over grass, outdoors, it may be smaller or larger.
- The simulated GPS height is good. A real receiver's height wanders by metres over minutes.

## Record

`sim/gazebo/baro_relay.py` (`--test`: every row within 0.1 m of its middle over 10,000 draws), `sim/gazebo/baro_error.json`; flights in `sim/flights/flight_model/s27/`, `s27b/`, `s27c/` (local). The relay with no error hovers at 1.52 m against 1.49 m without the relay. The first two flights with the error (`s27/table1`, `table2`) had the dip on the ground twice too deep; corrected before the ten above.

## Leads to

[[projects/drone/problems/S27-the-simulated-barometer-has-none-of-the|S27]], [[projects/drone/problems/S28-the-one-button-take-off-has-only|S28]], [[projects/drone/problems/H9-the-autopilots-height-settings-are-not-set|H9]].
