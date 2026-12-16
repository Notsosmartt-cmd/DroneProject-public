---
title: >-
  Finding 210: Three settings stop the slide and the sinking; the simulated hover is still half a metre too high
category: projects
tags: [drone, finding, audit]
node: finding
id: 210
number: 210
status: recorded
sources:
  - "tools/one_button/cases/slide1.json"
  - "tools/one_button/cases/height1.json"
  - "tools/one_button/cases/combined1.json"
created: 2026-12-16T03:42:23Z
updated: 2026-12-16T03:42:23Z
summary: >-
  Three settings stop the slide and the sinking; the simulated hover is still half a metre too high
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-16
---

# Finding 210: Three settings stop the slide and the sinking; the simulated hover is still half a metre too high

*Measured 2026-12-15, 21:10-22:40 EST: 34 simulated automatic take-offs on the drone fitted to the flight logs. No flight.*

## What was found

**The slide at lift-off.** The rotors lean 10 degrees forward, so a drone that stands level is pushed forward before it can lean back. With the autopilot's "level" turned to the hover attitude (10.4 degrees nose-up, the rotor axes then pointing straight up), it leans back as it comes free. Six of six met every mark with the near-perfect GPS and no barometer error: 0.42-0.44 m sideways from flat ground, 0.07-0.08 m from a 10 degree nose-up stand.

**All faults of the sensors on** (the "open sky" GPS that wanders, the barometer's measured error), asked for 1.5 m unless noted:

| Settings | Flights | Slide in the first 10 s | Height against the one asked, mean of each hover | Lowest and highest in the hover |
|---|---|---|---|---|
| Both heights used, barometer as reference | 4 of 5 hovered | 1.2-1.8 m | +0.2 to +1.0 m | 1.2-3.1 m |
| Barometer alone | 5 of 5 | 1.2-1.7 m | +0.5 to +0.8 m | 1.4-2.7 m |
| Barometer alone, 2.5 m asked | 3 of 5 | 1.7-1.9 m | +0.2 to +0.9 m | 2.2-4.0 m |
| **Barometer alone, level trimmed, GPS drift limits raised** | 5 of 5 | **0.4-0.6 m** | +0.3 to +0.7 m | 1.3-2.8 m |
| The same, 5 m/s wind with 30% gusts | 5 of 5 | 0.5-1.0 m | +0.4 to +0.8 m | 1.4-2.8 m |
| The same, battery from 11.2 V | 3 of 3 | 0.5-0.9 m | +0.6 to +0.7 m | 1.4-2.8 m |

- With the three settings together all 13 took off at the second press, hovered and landed upright; none sank, none met the failsafe, none tilted more than 20 degrees. The three that did not hover before were lost to GPS at the old drift limits ([[projects/drone/problems/S31-px4-drops-gps-just-after-arming-and|S31]]).
- **None of the 13 met all of S28's proposed marks.** Height: 0.3 m is asked, and the barometer reads about 0.7 m low in the air. Sideways: 1.0 m is asked, and 1.0 to 2.4 m was flown in the hover.
- **The sideways part is the GPS.** Between 12 and 42 s after the press the autopilot's own place was wrong by as much as the drone had moved (2.41 of 2.38 m, 1.09 of 1.04 m and so on). No setting can take that out.

**The settings:** `EKF2_HGT_REF` 0 and `EKF2_GPS_CTRL` 5 (GPS for place and speed, not height); `EKF2_REQ_HDRIFT` 0.3, `EKF2_REQ_VDRIFT` 0.5; rotor positions in metres (0.088); the level trim. The simulator does the trim by turning its sensors. On the Pixhawk it would be `SENS_BOARD_Y_OFF` with the rotor axes set straight up: **not tried, and its sign has to be checked on the bench.** ^[inferred]

## What this does not show

- The wander of the simulated GPS (1.34 m to each side, one sigma over 60 s) is an estimate; there is no outdoor log of the real receiver.
- The barometer's error was measured indoors.

## Leads to

[[projects/drone/problems/S28-the-one-button-take-off-has-only|S28]]: the ways out are flown next (`cases/exits1.json`). Its marks were proposals; what height and place error is good enough is the owner's.
