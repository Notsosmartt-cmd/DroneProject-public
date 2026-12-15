---
title: >-
  Finding 149: With everything running the Pi sees the wearer about twice a second
category: projects
tags: [drone, finding, audit]
node: finding
id: 149
number: 149
status: recorded
sources:
  - "conversation"
created: 2026-12-12T06:41:31Z
updated: 2026-12-12T06:41:31Z
summary: >-
  With everything running the Pi sees the wearer about twice a second
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-12
---

# Finding 149: With everything running the Pi sees the wearer about twice a second

*2026-12-12 01:29-01:36, one quick round on the Pi 4 on the drone (`tools/pi_overnight/`), about 50 s a part; the overnight run repeats it. Problems D11 and F9.*

## What was found

The node's own pipeline on a simulated close-follow clip played at 30 frames a second, the real camera running beside it:

| Running on the Pi | people pictures a second | delay, median / 95% | ground speed a second | cores busy of 4 |
|---|---|---|---|---|
| detector and both shirt classifiers | 3.4 | 0.30 / 0.39 s | - | 2.1 |
| the same and the ground speed (detector on 4 cores) | 1.8 | 0.54 / 0.82 s | 18 | 3.5 |
| detector on 3 cores | 1.4 | 0.77 / 1.00 s | 19 | 3.6 |
| detector on 2 cores | 2.3 | 0.42 / 0.64 s | 16 | 3.5 |
| the camera's own detector, nothing else | 6.5 | 0.01 s after it arrives | - | 0.7 |

- **The flights called "at the Pi's speed" are too kind:** they give the node a picture every 0.13 s and add 0.2 s of delay ([[projects/drone/findings/finding-117-with-the-nodes-own-pipeline-the|finding 117]]: 6.6 a second, on a clip read as fast as it could be, with neither the camera nor the ground speed running).
- **The ground speed gets 16 to 19 estimates a second beside the detector, not 30.** With GPS off PX4 needed it fast and fresh ([[projects/drone/findings/finding-124-px4-flies-the-follow-on-a|finding 124]]).
- Temperature 54 degrees at the most, never throttled.
- Limits: one short round; reading the clip (motion JPEG) costs the Pi time that a camera would not; a dark room, so the live part had nobody in it.

## The night's longer run (2026-12-12, 01:40-05:40, 30 runs a part; the camera had stopped, so without it running beside)

| Part | people pictures a second | delay, median / 95% | ground speed a second |
|---|---|---|---|
| detector and classifiers | 4.0 | 0.26 / 0.34 s | - |
| and the ground speed, detector on 4 cores | 2.1 | 0.46 / 0.69 s | 20 |
| detector on 2 cores | 2.8 | 0.35 / 0.57 s | 18 |
| 2 cores, ground speed on a quarter-size picture | **3.2** | **0.31 / 0.46 s** | 24 |
| 2 cores, classifiers on 1, 120 ground points | 3.0 | 0.34 / 0.48 s | **26** |

An hour at full load: 54 degrees at the most, never throttled, no slowing. **Fewer cores for the detector is faster when the ground speed runs beside it.** The flights at 2 pictures a second and 0.5 s (round `tilt22_fullload`) all failed, 8 of 8: the node drops its forward speed when its last sighting is older than 0.6 s (`follow_max_age_s`, a setting since today), and at that rate it always is.

## The ground speed was turning every frame into colour and back (2026-12-12 10:30)

The camera delivers brightness on its own; the node made a colour picture of every frame, because the detector and the shirt checks need one, and the ground speed then made it gray again. It now takes the brightness as it comes (`latest_gray`). On the live camera, beside the Pi's detector: **from 11 to 29 ground speeds a second, from 83 to 29 ms a frame.** The figures above for recorded clips do not change by this (a clip arrives in colour).

## Record

- `tools/audit/results/pi_overnight/try_0129/` (summary.md); the overnight run beside it.

## Leads to

[[projects/drone/problems/D11-the-cameras-own-detector-sees-people-sideways|D11]]: detecting on the Pi costs more than was planned for. [[projects/drone/problems/F9-the-follow-fails-under-gps-error|F9]]. Follows at this speed: round `tilt22_fullload`.
