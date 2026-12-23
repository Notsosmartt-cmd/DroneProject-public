---
title: >-
  Finding 290: What the six real follows measure for the simulators and for judging models and data
category: projects
tags: [drone, finding, audit]
node: finding
id: 290
number: 290
status: recorded
sources:
  - "conversation"
created: 2026-12-22T00:12:01Z
updated: 2026-12-22T00:12:01Z
summary: >-
  What the six real follows measure for the simulators and for judging models and data
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-22
---

# Finding 290: What the six real follows measure for the simulators and for judging models and data

## What was found

The same measures over all six real follows (flights 40-45), by `data/flight-review-2026-12-20/real_follow_figures.py`. They are written to `real_follow_figures.json` beside it, a file a simulator or a scoring script can read (no GPS, no pictures). "True" = measured on the clean video on the PC; the method is in [[projects/drone/findings/finding-286-after-the-angle-fix-the-drone|finding 286]].

| Flight | Setup | Held | Losses a minute (under 1 s) | Climbs a minute | True distance, middle | Height over the feet | Others in view |
|---|---|---|---|---|---|---|---|
| 40 | original, wrong angle | 97% | 3.8 (83%) | 0.6 | 4.43 | 1.85 | 2% |
| 41 | original, the pole | 81% | 5.4 (67%) | 3.6 | 4.12 | 1.62 | 24% |
| 42 | angle and box fix, 2.5 m | 93% | 12.6 (100%) | 3.2 | 5.81 | 2.47 | 1% |
| 43 | angle and box fix, 2.5 m | 46% | 8.9 (58%) | 3.0 | 5.07 | 2.47 | 17% |
| 44 | 4 m | 76% | 12.3 (80%) | 1.0 | 5.32 | 2.22 | 34% |
| 45 | 4 m, into a low sun | 68% | 8.0 (82%) | 2.9 | 6.48 | 2.24 | 28% |

**For the simulators**
- **Finding people.** Pooled over all six, the chip missed a person 16% of the time under 150 px tall in the video, 1% at 150-250 px and 0% above. With the whole person in view it missed 0% from 2.5 to 7 m and 2% beyond. It missed 0-12% of people cut by the bottom edge. When the chip saw nobody, the PC found nobody in 62-100% of those pictures: the wearer was really out of view.
- **The wearer's pace.** The drone's ground speed reached 1.8-2.2 m/s in the top tenth, and its 2.0-2.5 m/s at most. The program put the wearer's own speed at 1.9-2.4 m/s in the top tenth (0.6-1.2 in the middle). The simulated walks go 1.0 m/s in the middle and 1.4 at most ([[projects/drone/problems/S41-the-simulated-walks-never-go-faster-than|S41]]).
- **Other people.** Someone else was in view in 1-34% of pictures and walked beside the wearer in 44 and 45. In 84% of the simulated cases a second person stands still 4-10 m away ([[projects/drone/problems/S42-the-simulated-second-person-stands-still-4|S42]]).
- **The Pi's speed.** 14.1 pictures a second with one person or none, 10.3-11.9 with two and 10.4-10.8 with three; the shirt check takes 39-47 ms a person and the detector 3-4 ms. Neither simulator slows with more people ([[projects/drone/problems/S43-neither-simulator-slows-the-picture-rate-with|S43]], [[projects/drone/problems/L22-the-shirt-check-costs-about-40-ms|L22]]).
- **Losses.** 58-100% of losses last under 1 s (middle 0.2-0.6 s); the long ones (top tenth up to 10 s) are the ones that matter.
- **Shirt answers.** The fast simulator's real-error library comes from the clips of 2026-12-03, not these flights ([[projects/drone/problems/S44-the-fast-simulator-knows-the-shirt-check|S44]]).
- **The airframe.** Tilt 8-12 degrees in the top tenth; 12.8-14.0 A while following, about 220 mAh a minute (1800 mAh pack); sag 0.024-0.036 ohm fitted over the whole pack and leads.

**For judging models and data**
- **The wearer's shirt score is under 0.5 in 16-35% of their pictures in every flight**, including the good first one. Following holds only because the lock adds evidence over several pictures.
- **By size, pooled** (one person in view): 13% under 150 px (few pictures), **49% at 150-250 px, 27% at 250-400 px**, 9% over 400 px. The weak band is roughly 4-8 m away, where the 4 m follow now spends its time. This is the real evidence that [[projects/drone/problems/C27-wearer-crops-between-200-and-550-px|C27]] (dropped) said was missing.
- **Backlit by a low sun**, the wearer scored 0.0 ([[projects/drone/problems/L23-facing-into-a-low-sun-the-wearer|L23]], [[projects/drone/problems/C16-targets-in-direct-sun-are-called-not|C16]]).
- **Head and shoulders only**, cut by the bottom edge, the wearer was turned down ([[projects/drone/problems/C19-people-cut-by-the-frame-or-half|C19]]).
- **Other people scored over 0.5** in 0-55% of their pictures (4-14% in the flights with many others). The second person in 44 and 45 wore black, not blue ([[projects/drone/problems/C28-other-people-in-the-stills-wear-blue|C28]]).
- **The six flights are a ready test.** Each picture's record holds the chip's boxes, the tracks, every person's shirt score and the time. With the PC's measurement of the same picture, a new classifier or lock rule can be replayed over the six follows before it flies. The real footage is test only, never training.

## Record

`data/flight-review-2026-12-20/real_follow_figures.py` and `.json`, beside `metrics_flight40-43.json`, `review_44_45.py`, `losses_44_45.py`, `identity_all.py`. Flights in `sim/flights/real/` (private, `data/private_files.json`).

## Leads to

[[projects/drone/problems/S41-the-simulated-walks-never-go-faster-than|S41]], [[projects/drone/problems/S42-the-simulated-second-person-stands-still-4|S42]], [[projects/drone/problems/S43-neither-simulator-slows-the-picture-rate-with|S43]], [[projects/drone/problems/S44-the-fast-simulator-knows-the-shirt-check|S44]] (found, R044); [[projects/drone/problems/C27-wearer-crops-between-200-and-550-px|C27]], [[projects/drone/problems/C19-people-cut-by-the-frame-or-half|C19]], [[projects/drone/problems/C16-targets-in-direct-sun-are-called-not|C16]], [[projects/drone/problems/C28-other-people-in-the-stills-wear-blue|C28]]; [[projects/drone/problems/L21-with-a-second-person-close-by-the|L21]], [[projects/drone/problems/L22-the-shirt-check-costs-about-40-ms|L22]], [[projects/drone/problems/L23-facing-into-a-low-sun-the-wearer|L23]]; [[projects/drone/problems/F23-at-a-brisk-walk-the-drone-stays|F23]]. The first flight's issues: [[projects/drone/findings/finding-276-the-first-real-follow-94-seconds|finding 276]], [[projects/drone/problems/F27-the-program-takes-the-camera-to-look|F27]], [[projects/drone/problems/D20-the-turned-detector-on-the-chip-puts|D20]]. The latest: [[projects/drone/findings/finding-289-at-4-m-the-drone-held|finding 289]].
