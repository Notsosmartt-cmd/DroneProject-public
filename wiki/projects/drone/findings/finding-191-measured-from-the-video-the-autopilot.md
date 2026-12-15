---
title: >-
  Finding 191: Measured from the video, the autopilot missed a 2 m climb in flight 34
category: projects
tags: [drone, finding, audit]
node: finding
id: 191
number: 191
status: recorded
sources:
  - "data/flight-review-2026-12-15/video_height34.csv"
created: 2026-12-15T15:46:22Z
updated: 2026-12-15T15:46:22Z
summary: >-
  Measured from the video, the autopilot missed a 2 m climb in flight 34
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-15
---

# Finding 191: Measured from the video, the autopilot missed a 2 m climb in flight 34

*Measured 2026-12-15, 11:20-12:05 EST, from `SixthManualFlight.MOV` (flight 34) and `FifthManualFlight.MOV` (flight 30) and their logs. No flight.*

## What was found

The phone stood still on the floor in both videos, so the drone can be followed in the picture, and its own width gives the scale. That is a height from outside the autopilot, which the earlier reviews did not have.

**Flight 34, Altitude mode.** Everything is counted from where the drone flew at video 110.5 s, low beside the sofa.

| Video time | Rise in the picture | Autopilot's height | Barometer |
|---|---|---|---|
| 113 s | 0.2 m | -0.05 m | -0.42 m |
| 116 s | 0.6 to 0.8 m | -0.44 m | -0.70 m |
| 118 s | 1.1 to 1.7 m | -0.48 m | -0.46 m |
| 120 s | 1.6 to 2.5 m | -0.37 m | +0.16 m |
| 122 s | 2.2 to 3.3 m | +0.02 m | +0.69 m |

- The drone climbed at 0.2 to 0.3 m/s from 113 to 120 s and left the top of the picture at 122.8 s. The stick was below the middle for that time ([[projects/drone/findings/finding-189-altitude-mode-flights-18-through-34|finding 189]]).
- The barometer fell 0.84 m between 110 and 116 s while the drone rose. After 116 s it rose at about the true rate, 1.5 to 2.5 m behind.
- In Altitude mode the autopilot holds its own height. Its height followed the barometer down, so it added thrust to stop a fall that was not there. This accounts for the climb that [[projects/drone/findings/finding-189-altitude-mode-flights-18-through-34|finding 189]] could not explain. ^[inferred]

**Flight 30, Altitude mode.** Heights above the floor; the barometer is counted from before the motors started.

| Video time | Height in the picture | Autopilot's height | Barometer |
|---|---|---|---|
| 232.5 s, on the floor, command 0.43 | 0 | 0.10 m | -3.12 m |
| 234.0 s | 0.3 to 0.5 m | 0.64 m | -0.30 m |
| 236.0 s | 1.1 to 1.6 m | 1.85 m | +0.10 m |
| 238.0 s | 1.5 to 2.2 m | 2.58 m | +0.27 m |
| 239.0 s, the kill | 1.8 to 2.7 m | 3.07 m | +0.82 m |

- Here the autopilot's height ran ahead of the barometer and ended 0.3 to 1.3 m above the picture's.
- So over a few seconds the autopilot's height on this drone can be wrong by 1 to 2 m in either direction. An automatic take-off to 1.5 or 2.5 m rests on that height.

## What this does not show

- Why the barometer moves ([[projects/drone/findings/finding-192-the-barometer-reads-1-to-3|finding 192]] has what it does on the ground).
- Heights to better than about a quarter: the drone's width in the picture stands for 0.25 m (motor to motor) to 0.38 m (with the blurred props), and both figures are given. In flight 30 a phone tilted by 3 degrees adds about 0.3 m.
- Flights 23, 27, 28, 29 and 32: not measured this way yet.

## Record

- `data/flight-review-2026-12-15/video_height34.py` and `video_height30.py`; tables `video_height34.csv` and `video_height30.csv`; the cut-outs used for checking, `video_height34.png` and `video_height30.png` (every sample shows the drone from 110.5 to 122.5 s and from 226 to 240 s).
- Method: each frame against a picture of the empty room, the largest changed patch, four samples a second. Height = real width x rows moved / width in pixels, so the lens does not enter.
- Video and log times are joined by the offsets in `data/flight-review-2026-12-14/sync.txt` (sound against motor commands), good to a few tenths of a second.

## Leads to

[[projects/drone/problems/S27-the-simulated-barometer-has-none-of-the|S27]]: put this error into the simulated barometer. [[projects/drone/problems/H9-the-autopilots-height-settings-are-not-set|H9]]: the autopilot's height settings. [[projects/drone/plan/one-button-takeoff|the one-button take-off plan]].

All nine Altitude-mode flights measured the same way: [[projects/drone/findings/finding-201-against-the-videos-the-autopilots-height|finding 201]]. Why flight 34 climbed: [[projects/drone/findings/finding-202-flight-34-climbed-when-px4s-ten|finding 202]].
