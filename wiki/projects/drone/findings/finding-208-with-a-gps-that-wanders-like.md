---
title: >-
  Finding 208: With a GPS that wanders like the real one the simulated take-off cannot hold its height on GPS
category: projects
tags: [drone, finding, audit]
node: finding
id: 208
number: 208
status: recorded
sources:
  - "tools/one_button/cases/settings1.json"
  - "tools/one_button/cases/gps1.json"
created: 2026-12-16T02:11:28Z
updated: 2026-12-16T02:11:28Z
summary: >-
  With a GPS that wanders like the real one the simulated take-off cannot hold its height on GPS
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-16
---

# Finding 208: With a GPS that wanders like the real one the simulated take-off cannot hold its height on GPS

*Measured 2026-12-15, 19:18-21:10 EST: 34 simulated take-offs to 1.5 m on the drone of [[projects/drone/findings/finding-206-the-simulated-drone-fitted-to-eight|finding 206]], the barometer's error on; and the GPS records of the saved flight logs. No flight.*

## What was found

**With the simulator's near-perfect GPS** (three seeds each; worst height error once settled, farthest sideways):

| Settings | Height off | Sideways | All marks met |
|---|---|---|---|
| As saved on the Pixhawk | 0.36-0.55 m | 2.11-2.22 m | 0 of 3 |
| GPS as height reference | 0.08-0.10 m | 2.13-2.18 m | 0 of 3 |
| Rotor positions corrected (0.088 m, saved as 1 m) | 0.29-0.68 m | 1.17-1.23 m | 0 of 3 |
| Both | 0.04-0.08 m | 1.17-1.26 m | 0 of 3 |
| Both, slower climb (`MPC_TKO_SPEED` 0.7) | 0.11-0.12 m | 0.94-1.11 m | 1 of 3 |
| Both, quick ramp | 0.04-0.16 m | 1.12-1.18 m | 0 of 3 |
| Both, slower climb and quick ramp | 0.08-0.11 m | 1.10-1.16 m | 0 of 3 |
| Both, from a 10 degree nose-up stand | 0.09-0.16 m | 2.09-2.23 m | 0 of 3 |

- The saved rotor positions double the slide at lift-off.
- A nose-up stand makes it worse: PX4 pushes the nose level during the whole ramp and overshoots when the drone comes free.

**With a GPS that wanders** (the "open sky" preset of the second PX4 build, height 2.85 m one sigma over 60 s), both corrections on, ten take-offs: **none met the marks.** Four rose to 3.8 to 4.5 m; five came down to the floor in the hover or climb (one of the four among them); one armed but never left the ground; the best was 0.8 m off. The autopilot followed the GPS height and reported 1.5 m all the while.

- Raising PX4's GPS drift limits (0.1 and 0.2 to 0.3 and 0.5 m/s) let every take-off arm at the second press, but did not help the height.

**The preset is an estimate, and the logs do not call it too harsh.** In the real logs, indoors, the GPS height changed by 1 to 5 m within 5 to 20 s in most flights (flight 34: 5.2 m in the middle of its 19 s spans). The quietest (flights 14 and 15) changed by 0.3 m.

## What this does not show

- The receiver under open sky: no outdoor log exists.
- The "near-perfect GPS" results above, and the two in [[projects/drone/findings/finding-207-with-the-barometer-as-height-reference|finding 207]], are no argument for GPS as the height reference.

## Record

`tools/one_button/takeoff_case.py`, `cases/settings1.json`, `cases/gps1.json`; flights in `sim/flights/takeoff/` (local).

## Leads to

[[projects/drone/problems/S28-the-one-button-take-off-has-only|S28]]: the barometer alone for height is flown next (`cases/height1.json`), and the autopilot's level turned to the hover attitude against the slide (`cases/slide1.json`). [[projects/drone/problems/S31-px4-drops-gps-just-after-arming-and|S31]].
