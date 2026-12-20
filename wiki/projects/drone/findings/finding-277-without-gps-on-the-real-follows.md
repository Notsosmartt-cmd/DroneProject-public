---
title: >-
  Finding 277: Without GPS on the real follow's video: the ground speed is 0.17 to 0.19 m/s off once the turn is corrected
category: projects
tags: [drone, finding, audit]
node: finding
id: 277
number: 277
status: recorded
sources:
  - "conversation"
created: 2026-12-20T18:37:12Z
updated: 2026-12-20T18:37:12Z
summary: >-
  Without GPS on the real follow's video: the ground speed is 0.17 to 0.19 m/s off once the turn is corrected
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-20
---

# Finding 277: Without GPS on the real follow's video: the ground speed is 0.17 to 0.19 m/s off once the turn is corrected

*2026-12-20, the clean video of the first real follow ([[projects/drone/findings/finding-276-the-first-real-follow-94-seconds|finding 276]]) and `log_40.ulg`; no flight of its own. This is step 1 of [[projects/drone/findings/finding-273-what-gps-does-in-the-take|finding 273]], "watch only", done afterwards. Problem [[projects/drone/problems/F9-the-follow-fails-under-gps-error|F9]].*

## What was found

**1. The ground speed works on real pictures, worse than in Gazebo.** Against the autopilot's speed with GPS (GPS's own doubt 0.26 m/s), 91 s of follow at 14 pictures a second:

| | Pictures with a reading | Middle error, m/s | 95% | Size against GPS |
|---|---|---|---|---|
| as the program is (lens -11.62, no shift in time) | 98% | 0.46 | 1.31 | 0.64 |
| lens 2 degrees down, pictures 0.08 s later | 84% | 0.28 | 1.16 | 0.96 |
| and the turn corrected, 0.2 s between pictures (first half / second half) | 97% / 93% | 0.17 / 0.19 | 0.46 / 0.58 | 1.00 |
| Gazebo, for comparison | 97% | 0.04 | 0.2 | 1.01 |

Settings were chosen on the first half of the flight and judged on the second.

**Checked on the second follow of that day (flight 41, 33.5 s), everything fixed beforehand on the first:** 0.45 m/s as the program is, **0.27 corrected** (95%: 1.43 and 0.96), size 0.64 and 0.90. The gain holds and is smaller. Two stretches stay poor (0.46), the same ones as before the correction. In the hover after it: 0.06 m/s.

**The time shift is no fault of the drone.** The 0.08 s above belongs to a rough setting of the two clocks. With the clocks set by the nose angle both recorded, the pictures are 0.065 s old on arrival, near the 0.095 s the drone already allows for.

**2. What made the difference:** the program took the autopilot's turn between two pictures as exact. Letting it be up to some 0.3 degrees off, and solving for that from the ground itself, removed most of the error. The points above the ground (houses, trees) did not help. `gf_turn_sd_deg`, off by default, branch `ground-speed`.

**3. The lens: not 11.6 degrees down, but no finer than that.** *Corrected 2026-12-20, the same day: the height used above had been worked out with the bench session's own lens angle, so its agreement with [[projects/drone/problems/F27-the-program-takes-the-camera-to-look|F27]] (0.7 up) proved nothing.* Done again with the height worked out from each angle tried (`lens_angle.py`, the wearer 1.80 m, nothing of the building lines):

| Lens, degrees down | -5 | -2 | 0 | 2 | 4 | 6 | 8 | 11.62 |
|---|---|---|---|---|---|---|---|---|
| Size against GPS | 1.02 | 1.07 | 1.06 | 1.03 | 0.96 | 0.88 | 0.80 | 0.69 |
| Middle error, m/s | 0.19 | 0.18 | 0.18 | 0.20 | 0.22 | 0.25 | 0.27 | 0.32 |

Anything from about 5 up to 4 down fits about as well; by stretches of 13 s the right size falls between 3.6 up and 7.4 down. It speaks against 11.62 and does not choose within that range.

**4. The autopilot's speed without GPS**, worked out with a plain filter on the recorded accelerometer (the attitude had GPS's help, so this is somewhat kind):

| | Middle, m/s | Worst | Place lost in 30 s, middle / worst |
|---|---|---|---|
| program as it is | 0.31 / 0.53 | 1.74 | 4.1 / 9.4 m |
| turn corrected | 0.13 / 0.13 | 0.40 | 1.7 / 3.5 m |
| no ground speed at all | 2.6 / 3.6 | 4.3 | 107 / 118 m |

**5. The follow with these errors**, fast simulator, 672 flights an arm, the shirt refused as often as on the real clips; share of good flights:

| | GPS | program as it is | turn corrected |
|---|---|---|---|
| the rehearsal of the first flight (first2) | 99% | 93% | 99% |
| straight walks with a stranger (line22) | 77% | 67% | 81% |
| turning walks (walk53) | 50% | 32% | 52% |
| crouches and walls (low33) | 98% | 39% | 24% |

**The last row is too dark** (corrected 2026-12-20, 14:08): the fast simulator gave the program a recorded ratio of shoulder width to torso length that did not belong to the moment simulated, so shoulders seen from the side passed for square-on. Mended on branch `ground-speed` (library `torso3`), low33 reads 51% with flight 40's error as it is, 86% with the lens's turn corrected as well, 63% with flight 41's; GPS 99%. The other rows move by a few percent.

Crouches and walls are not solved: there the distance rests on the shoulders, which read too far ([[projects/drone/problems/F24-seen-at-an-angle-behind-a-wall|F24]]), and the speed error sets off swings. Some of those failures come from recordings that began below 1.6 m.

**Why the second follow's error is larger** (2026-12-20, 15:20; `real_video.py` and `rolling_shutter.py` on branch `ground-speed`). No setting changes it: time between pictures 0.2 to 0.4 s, ground cut at 8 to 25 m, margin under the horizon: 0.19 to 0.21 m/s for the autopilot's speed in flight 41 against 0.09 to 0.12 in flight 40. It sits in the turns: one 4 s piece at about 45 degrees a second (the feeder pole, finding 280) is 0.69 m/s off and reads the speed at half its size; the rest 0.16 to 0.26. Across both flights the error goes most with the fit's own misfit (rank 0.37 and 0.56), then the speed and the turning. Taking the picture as read line by line (each point its own moment): +20 ms across the picture's width is best on flight 40 (0.156 to 0.137 m/s, turning 0.174 to 0.139) and almost nothing on flight 41 (0.234 to 0.233, turning 0.384 to 0.366). So it is not the main cause; blur and few points in fast turns are left to be tried.

## Limits

Two flights, one yard, daylight, one wearer. The height in the tables of points 1, 4 and 5 came from the video with the lens at 0.7 degrees up; with height and lens both at 0 the error is the same (0.18) and the size 1.06 instead of 1.00. On the drone the height would carry the wrong angle as well. The wearer was masked with boxes measured on the PC; the chip's own sit too high and leave shins and feet uncovered ([[projects/drone/problems/D20-the-turned-detector-on-the-chip-puts|D20]]). The real camera's delay is not yet in the simulated ground speed.

## Record

Branch `ground-speed`: `tools/ground_flow/real_video.py`, `turn_from_picture.py`, `real_filter.py`, `lens_angle.py`, `video_replay.cpp`, `tools/fast_sim/real_errors.py`.
