---
title: >-
  Finding 216: The camera chip's answer is 95 ms old when it reaches the Pi and belongs to the picture it comes with
category: projects
tags: [drone, finding, audit]
node: finding
id: 216
number: 216
status: recorded
sources:
  - "conversation"
created: 2026-12-16T14:36:42Z
updated: 2026-12-16T14:36:42Z
summary: >-
  The camera chip's answer is 95 ms old when it reaches the Pi and belongs to the picture it comes with
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-16
---

# Finding 216: The camera chip's answer is 95 ms old when it reaches the Pi and belongs to the picture it comes with

*2026-12-16, 09:30-09:37 EST, the AI Camera on the Pi 4, the turned detector (YOLO11n 640, 8 bits) at 14 pictures a second. Asked by the owner: the page of finding 214 said the detector's speed on the real camera was not measured. The speed was ([[projects/drone/findings/finding-153-the-camera-chip-gives-14-results|finding 153]]: 14 results a second); the age of a result was the part missing.*

## What was found

| | Measured |
|---|---|
| Age of a picture when it reaches the Pi (from the sensor's own time stamp) | 95 ms median, 94 to 97 ms (5 to 95%), 920 pictures |
| Pictures without an answer | 0 of 920 |
| Which picture the answer belongs to | the one it comes with, 39 of 39 |
| Shirt check on the Pi, one person in view | 14 ms median, 27 ms at 95% |
| Shirt check, two people | 40 ms median, 41 ms at 95% |

- **All together about 0.11 to 0.14 s** from the light to a checked answer. The follow flights used 0.15 s, so they stand, a little on the strict side.
- **The hand-over flights up to `hand4` and `package2` used no delay at all.** Fixed in `tools/one_button/takeoff_case.py` from `hand5` on: 0.15 s, the same as the follow flights.
- **The drone's own settings had the age at zero.** `camera_delay_s` in `node/config/bench.conf` is what the node takes off the arrival time to look up where the drone was pointing. With 0 it would have used the attitude of 95 ms later: in a turn of 60 degrees a second the wearer is put 6 degrees off. Now 0.095. No flight has been made with the wrong value.

## How the answer's picture was found

The exposure was switched 40 times between 30 ms and 0.06 ms. The picture's brightness (148 against 16) tells the first picture of the new kind; the chip's raw answer changed with that same picture each time. Nobody needed to be in view and no picture was kept.

## What this does not show

- Read through the camera's Python library; the node's own reader uses the same stamps but its arrival time was not compared.
- The stamp is the start of the frame; long exposures in dim light make the picture itself up to half an exposure older or newer.
- The shirt check was timed on a simulated clip with the Pi's own detector on one core beside it, not behind the chip with people in front of the camera.

## Record

`tools/pi_overnight/chip_age.py` (run it on the Pi: the network file, 14, 40). The shirt check: `vision_replay` on `~/bench/p6_check.avi`, log in `~/node_logs/owed_1216/clip/` on the Pi.

## Leads to

[[projects/drone/findings/finding-214-the-take-off-only-has-to|Finding 214]], [[projects/drone/problems/D11-the-cameras-own-detector-sees-people-sideways|D11]], [[projects/drone/problems/H11-tests-still-owed-on-the-physical-pi|H11]]
