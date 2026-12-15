---
title: >-
  Finding 201: Against the videos the autopilot's height was off by 0.35 m or more in eight of nine flights
category: projects
tags: [drone, finding, audit]
node: finding
id: 201
number: 201
status: recorded
sources:
  - "data/flight-review-2026-12-15/baro_error.txt"
created: 2026-12-15T16:15:32Z
updated: 2026-12-15T16:15:32Z
summary: >-
  Against the videos the autopilot's height was off by 0.35 m or more in eight of nine flights
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-15
---

# Finding 201: Against the videos the autopilot's height was off by 0.35 m or more in eight of nine flights

*Measured 2026-12-15, 13:30-15:10 EST, from the videos and logs of flights 23 and 27 to 34 (Altitude mode, 2026-12-14). No flight.*

## What was found

The method of [[projects/drone/findings/finding-191-measured-from-the-video-the-autopilot|finding 191]], made the same for every flight, gives a height from the picture five times a second in all nine flights that left the floor in Altitude mode.

**The autopilot's height at the highest point the video shows**

| Flight | Height in the video (range) | Autopilot's height | Its error |
|---|---|---|---|
| 23 | 1.63 m (1.41-1.85) | 0.88 m | -0.75 m |
| 27 | 1.50 m (1.29-1.72) | 0.48 m | -1.02 m |
| 28 | 0.84 m (0.74-0.94) | 1.19 m | +0.35 m |
| 29 | 0.93 m (0.81-1.05) | 1.00 m | +0.07 m |
| 30 | 2.08 m (1.78-2.38) | 3.09 m | +1.01 m |
| 31 | 0.52 m (0.46-0.59) | -0.32 m | -0.84 m |
| 32 | 1.21 m (1.03-1.38) | 0.53 m | -0.67 m |
| 33 | 0.33 m (0.30-0.37) | -0.03 m | -0.36 m |
| 34 | 2.87 m (2.43-3.31) | 0.24 m | -2.63 m |

- Right to 0.1 m once, 0.35 to 1.0 m off in seven flights, 2.6 m off in flight 34. Too low in six, too high in two.
- Three seconds after lift-off it was already 0.3 to 0.8 m off in seven of the nine.

**The barometer against the video, the nine flights together.** Reading minus video height; the reading is counted from before the motors turn.

| Where the drone is | Middle | Middle half of the samples | Jump from one sample to the next |
|---|---|---|---|
| On the ground, thrust 0.3 to 0.6 of the weight | -1.9 m | -2.1 to -1.5 m | 0.5 m |
| On the ground, thrust over 0.6 | -2.2 m | -2.6 to -1.6 m | 0.6 m |
| In the air, up to 0.3 m | -1.4 m | -2.0 to -0.9 m | 0.5 m |
| In the air, 0.3 to 1.2 m | -0.7 m | -1.1 to -0.2 m | 0.2 to 0.4 m |
| In the air, over 1.2 m | -1.15 m | -2.0 to -0.8 m | 0.2 m |

- With the motors running the barometer always reads low: about 2 m on the ground, 1.4 m just above it, 0.7 to 1.2 m higher up, and it jumps by 0.2 to 0.5 m between samples a fifth of a second apart.
- At rest the same barometer is steady to 0.07 m ([[projects/drone/findings/finding-187-stationary-altitude-and-indoor-gps-live|finding 187]]), so the sensor is sound; the error comes with the airflow.
- Above 0.6 m the error does not follow the thrust (r -0.06) or the sideways speed in the picture (r +0.20). It grows with height (r -0.64), which rests mostly on flights 30 and 34.

## What this does not show

- Heights to better than about a fifth: the drone's width stands for 0.25 m in the air (0.21 to 0.29) and 0.34 m with the props standing (0.30 to 0.38). The phone is taken as level; 3 degrees of tilt is 0.3 m at 6 m.
- The same outdoors or over grass. Flights 8 to 17 (Stabilized mode) are not measured.
- The air's path to the sensor: the Pixhawk's place on the frame was not looked at again.

## Record

- `data/flight-review-2026-12-15/video_height_all.py` writes `video_height_<log>.csv`; `baro_error.py` pools them into `baro_error.txt`. The cut-outs used for checking (`check_<log>.jpg`) stay on this machine.
- Looked through by eye: the cut-outs of flights 23, 27 and 32, and those of 30 and 34 from the two earlier scripts. Samples after video 182.85 s in flight 23 (the drone goes behind a wall edge) and 157.3 s in flight 27 (only part of it is picked out) are left out.
- [[projects/drone/findings/finding-191-measured-from-the-video-the-autopilot|finding 191]] gave flight 30's height at the kill as 1.8 to 2.7 m with a wider guess at the width; here it is 2.08 m (1.78 to 2.38).

## Leads to

[[projects/drone/findings/finding-202-flight-34-climbed-when-px4s-ten|finding 202]]: why flight 34 stands apart. [[projects/drone/problems/S27-the-simulated-barometer-has-none-of-the|S27]]: the error to put into the simulated barometer. [[projects/drone/problems/H9-the-autopilots-height-settings-are-not-set|H9]].
