---
title: >-
  S27: The simulated barometer has none of the thrust and ground error measured on the drone
category: projects
tags: [drone, problem, simulator]
node: problem
id: S27
area: simulator
status: done
track: software
found_in: the flight review of 2026-12-15
sources:
  - "data/flight-review-2026-12-15/crossflight.txt"
  - "data/flight-review-2026-12-15/video_height34.csv"
created: 2026-12-15T15:46:26Z
updated: 2026-12-16T00:13:46Z
summary: >-
  The simulated barometer has none of the thrust and ground error measured on the drone
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-15
---

# S27: The simulated barometer has none of the thrust and ground error measured on the drone

## Problem and evidence

The simulated drone's barometer gives the true height with 3 Pa of noise (about 0.25 m). The real one does not:

- on the ground it reads 0.4 to 1.4 m low as the motors spin up, and 3.1 m low just before lift-off in flight 30 ([[projects/drone/findings/finding-192-the-barometer-reads-1-to-3|finding 192]]);
- in the air the autopilot's height missed a 2 m climb in flight 34 and ran 0.3 to 1.3 m high in flight 30 ([[projects/drone/findings/finding-191-measured-from-the-video-the-autopilot|finding 191]]).

Every simulated take-off so far, on the stock drone and on the QAV250 models, was flown without this error, so none of them says how the take-off and the hover behave with it.

From nine flights ([[projects/drone/findings/finding-201-against-the-videos-the-autopilots-height|finding 201]]), reading minus true height with the motors running: about -2 m on the ground, -1.4 m up to 0.3 m, -0.7 to -1.2 m above that, with jumps of 0.2 to 0.5 m between samples. Flight 34 climbed when PX4's ground-effect protection ended ten seconds after take-off ([[projects/drone/findings/finding-202-flight-34-climbed-when-px4s-ten|finding 202]]).

## Fix

A first idea, not started: put the error between Gazebo's pressure sensor and PX4. Give the sensor its own topic name in the model, and let a small relay add the error and pass the reading on under the name PX4 listens to. The error has two parts taken from the logs: one that follows the thrust near the ground, and a slow drift of up to 1.5 m in 6 s in the air. The PX4 tree stays unchanged.

## Test and pass mark

1. With the error on and the drone on the ground, the simulated log shows the dip of finding 192: 0.4 to 1.4 m at 41 to 56% of the weight.
2. Flight 34's sticks replayed with the error on, flown past the ten seconds: the simulated drone climbs as the real one did (more than 1 m while the stick asks for a descent).
3. The one-button take-off flown with the error on and off, the same seeds: the difference in height and in sideways travel is written down, with the settings (`EKF2_HGT_REF`, `EKF2_GND_EFF_DZ`, `EKF2_GND_MAX_HGT`) that keep it smallest.

## Plan

**Needs:** [[projects/drone/problems/S7-the-qav250-model-is-built-from-estimates|S7]] (steps 1 to 3 are enough to start). **Unblocks:** S28.

**Change:** `sim/gazebo/baro_relay.py` (new), `sim/gazebo/baro_error.json` (new: the table below), the model of S7 (one line), `sim/gazebo/run_sim.sh` (start the relay when `BARO_ERROR` is set).
**Leave alone:** the PX4 tree. Worlds and models without the relay must behave as before.

**How it fits in.** PX4 listens to one Gazebo topic for pressure: `/world/WORLD/model/qav250_0/link/base_link/sensor/air_pressure_sensor/air_pressure`. Give the model's pressure sensor `<topic>baro_true</topic>`; the relay reads that, adds the error and publishes on the name PX4 expects. Gazebo's Python bindings are installed in WSL (checked 2026-12-15) and the sensor gives 50 readings a second, which Python can carry. One metre is 12 Pa; a reading that is too low means a pressure that is too high.

**The error** (finding 201; metres, reading minus true height)

| Where | Middle | Scatter between readings a fifth of a second apart |
|---|---|---|
| On the ground | -3.6 for each 1.0 of the weight in thrust, no lower than -2.2 | 0.5 |
| Up to 0.3 m | -1.4 | 0.5 |
| 0.3 to 1.2 m | -0.7 | 0.4 falling to 0.2 |
| Over 1.2 m | -0.8 | 0.2 |
| Slow drift on top, in the air | up to 1.5 either way over about 6 s, drawn from the run's seed | |

Thrust comes from the motor topic and S7's law; true height from Gazebo's pose topic.

**Steps**

1. **The error as a plain function** of height, thrust, time and seed, with its own test and no Gazebo. *Check:* each row's middle within 0.1 m over 10,000 draws.
2. **Pass-through first:** the relay with zero error, started before PX4 (PX4 will not arm without a barometer). *Check:* a 30 s hover within 5 cm of one flown without the relay.
3. **Spin up on the ground** with the error on. *Check:* test 1.
4. **Flight 34 again.** A second mode plays back the error measured in that flight (barometer minus video height, `video_height_34.csv`, made by `data/flight-review-2026-12-15/video_height_all.py 34`). Its sticks through the existing replay (`data/flight-review-2026-12-14/replay34_prepare.py`, then `run.sh` in its own network namespace), in Altitude mode, past the ten seconds. *Check:* test 2; the log's `cs_gnd_effect` drops about 13 s after the take-off ramp starts; the same replay without the error does not climb.
5. **The table's error on one automatic take-off**, five seeds, on and off. That is the start of test 3, finished in S28.

**If it fails:** no climb in step 4: compare the simulated and real logs around the moment the protection ends, barometer first, then the height estimate. If the estimate follows the barometer and the drone still holds, finding 202's explanation is wrong; write that down and stop before S28.

## History

- Found 2026-12-15 while the flight logs and videos were read again (findings 190 to 194). Not weighed against the list yet.
- 2026-12-15, later: the error measured in nine flights and the ten-second lapse added (findings 201 and 202).
- 2026-12-15: weighed at the owner's direction (the automatic take-off is to be tested here before it is flown): moved to the Ready list, after S7 and before [[projects/drone/problems/S28-the-one-button-take-off-has-only|S28]].
- 2026-12-15: build plan written at the owner's request, from the code as it stood that day. Nothing built yet.
- 2026-12-15, evening: built ([[projects/drone/findings/finding-207-with-the-barometer-as-height-reference|finding 207]]). Test 1 met in the middle (0.8 m; single readings spread wider). Test 2 met only with a stick movement of our own: flight 34's own sticks do not lift the simulated drone. Test 3: five seeds on and off flown; the settings that keep the error smallest are compared in S28.
