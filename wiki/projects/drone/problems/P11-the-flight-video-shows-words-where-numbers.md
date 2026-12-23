---
title: >-
  P11: The flight video shows words where numbers would help
category: projects
tags: [drone, problem, records]
node: problem
id: P11
area: records
status: done
track: software
found_in: R044
sources:
  - "conversation"
created: 2026-12-20T19:21:59Z
updated: 2026-12-20T19:21:59Z
summary: >-
  The flight video shows words where numbers would help
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-20
---

# P11: The flight video shows words where numbers would help

## Problem and evidence

The video with boxes (`detect.ts`, `node/src/vision/flight_recorder.cpp`, its words from `main.cpp`) says "Offboard tracking 0.3 m up / you are in sight 4.1 m away". The owner, 2026-12-20: useful numbers (pictures a second, delay, distance), fewer words, "in sight" to stay.

## Fix

The look stays as it is: box, letters, corner. A first design with strips, a scale and corner marks was **refused as too much**. **Agreed by the owner, 2026-12-20: "Let the mockup ui be the standard for all future videos", with a people count added** (`data/flight-review-2026-12-20/overlay_mock.py`; preview and whole flight in `sim/flights/real/videos/mockup/`, private):

- over the wearer's box: `YOU 95%` (how sure of the shirt); other people a thin red box, no words
- line 1, in colour: `IN SIGHT  4.5 m`, `SEARCHING  12 s` or `NOT IN SIGHT`
- line 2: `FOLLOW  2.3 m up  1.9 m/s  14 fps  59 ms  10.7 V`

All of it is known to the program already except the volts, which the Pixhawk sends and the program does not read yet. The distance and height are the program's own and as wrong as they are ([[projects/drone/problems/F27-the-program-takes-the-camera-to-look|F27]], [[projects/drone/problems/D20-the-turned-detector-on-the-chip-puts|D20]]).

Also on board, not shown: shirt answer of each person, trust in the lock, where the distance comes from, turn and speed orders, lean, barometer height, height correction, people in view, time of each part of the picture work.

## Test and pass mark

On the Pi with both videos running: pictures a second and delay as before within 2%; 14 pictures a second for ten minutes.

## History

- 2026-12-20: asked for by the owner.
- 2026-12-20, about 16:20: **built and on the drone** (the owner's words above). `flight_recorder.cpp`: the wearer's box green with `YOU 95%` (the shirt check's p(target)), others a thin red box without words; line 1 in colour `IN SIGHT  4.5 m` / `SEARCHING  12 s` / `NOT IN SIGHT` and the people in view (`2 people`: the boxes drawn); line 2 `FOLLOW  2.3 m up  1.9 m/s  14 fps  59 ms  10.7 V` (mode, the height the follow uses, speed over the ground, results in the last second, mean time from picture to answer, volts from PX4). `main.cpp` builds the lines; `Px4Link::ground_speed_m_s()`, `battery_v()` (read only; stand-ins in `tools/fast_sim/stand_ins.cpp`). Nothing that steers was changed.
- **The people count in the logs:** a new last column `people` in `run_*_vision.csv`, the same number the video shows, one a picture (14 a second). `n_det` beside it was there already: every box the detector gave, before the tracker; flights before 2026-12-20 16:20 have only `n_det` and the tracks (`tracks`, matched ones have 1 in their sixth field).
- Test, on the Pi, 60 s each, the same room, nothing else running: old 14.00 pictures a second, picture to answer 8 ms (95%: 12); new 14.00, 8 ms (12). Both videos written. 1,504 checks pass. State: `data/known-good-2026-12-20d`; back: save state `angle-fix-flown-2026-12-20` (the program before this change).
- Not seen yet: the count with people in view (the room was empty) and the volts and speed in flight; the next flight shows them.
