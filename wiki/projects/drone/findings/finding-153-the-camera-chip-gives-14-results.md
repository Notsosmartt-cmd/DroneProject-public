---
title: >-
  Finding 153: The camera chip gives 14 results a second when the camera runs at 14 frames a second
category: projects
tags: [drone, finding, audit]
node: finding
id: 153
number: 153
status: recorded
sources:
  - "conversation"
created: 2026-12-12T15:32:38Z
updated: 2026-12-12T15:32:38Z
summary: >-
  The camera chip gives 14 results a second when the camera runs at 14 frames a second
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-12
---

# Finding 153: The camera chip gives 14 results a second when the camera runs at 14 frames a second

*2026-12-12 10:20-10:35, the AI Camera on the Pi, `tools/pi_overnight/chip_speed.py` (the chip's own figures for each result, 15-20 s a row; no picture kept). Problems D11 and S6.*

## What was found

The chip works on one picture for about 68 ms: 34.6 ms for the network and 33.2 ms for what follows it (the step that thins out double boxes). It starts only on a new frame, so a frame that comes while it is busy is lost and it waits for the next:

| Camera, frames a second | Results a second |
|---|---|
| **30 (what the node asked for)** | **6.5** (one every 4 or 5 frames) |
| 20 | 10.0 |
| 16 (the rate in the model makers' example) | 8.0 |
| 15 | 7.4 |
| **14.5 / 14** | **14.5 / 14.0** (every frame) |
| 13 / 12 / 10 | 13 / 12 / 10 |

- YOLO11n at 640, 8 bits. Two smaller models on the chip, at 30 frames a second: NanoDet+ 416 (18.6 + 17.8 ms) and SSD MobileNetV2 320 (13.6 + 12.4 ms), 15 a second each.
- **The advertised 58.8 ms (about 17 a second) is about right for the chip's own work** (67.8 ms measured here); the rate that reaches the Pi depends on the camera's frame rate. The makers' page (read 2026-12-12) says its figure was not measured again, not how it was timed.
- 14.5 is the edge (68.9 ms a frame): 14 leaves room.
- **The node at 14 frames a second:** 14.0 results a second with about 10% of the Pi busy; 29% with the ground speed beside it. Nobody was in view, so the shirt checks are not in that.
- Not measured: how old a result is when it arrives. And the chip still sees people sideways.

## Record

- The output is in the session; the Pi's longer run is `tools/audit/results/pi_overnight/` (parts `chip`, `chip14`, `chip14_gf`).

## Leads to

[[projects/drone/problems/D11-the-cameras-own-detector-sees-people-sideways|D11]]: worth retraining for the sideways view. [[projects/drone/problems/S6-the-cameras-own-detector-speed-is-not|S6]].
