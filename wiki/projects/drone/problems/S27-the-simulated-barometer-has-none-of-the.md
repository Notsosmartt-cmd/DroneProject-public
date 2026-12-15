---
title: >-
  S27: The simulated barometer has none of the thrust and ground error measured on the drone
category: projects
tags: [drone, problem, simulator]
node: problem
id: S27
area: simulator
status: found
track: software
found_in: the flight review of 2026-12-15
sources:
  - "data/flight-review-2026-12-15/crossflight.txt"
  - "data/flight-review-2026-12-15/video_height34.csv"
created: 2026-12-15T15:46:26Z
updated: 2026-12-15T15:46:26Z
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

## History

- Found 2026-12-15 while the flight logs and videos were read again (findings 190 to 194). Not weighed against the list yet.
- 2026-12-15, later: the error measured in nine flights and the ten-second lapse added (findings 201 and 202).
