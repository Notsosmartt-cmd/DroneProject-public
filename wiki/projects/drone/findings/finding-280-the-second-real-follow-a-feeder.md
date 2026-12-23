---
title: >-
  Finding 280: The second real follow: a feeder pole, a climb that was not for the pole, and a wearer not found again
category: projects
tags: [drone, finding, audit]
node: finding
id: 280
number: 280
status: recorded
sources:
  - "conversation"
created: 2026-12-20T18:47:12Z
updated: 2026-12-20T18:47:12Z
summary: >-
  The second real follow: a feeder pole, a climb that was not for the pole, and a wearer not found again
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-20
---

# Finding 280: The second real follow: a feeder pole, a climb that was not for the pole, and a wearer not found again

## What was found

2026-12-20, 13:21:34 to 13:23:24 (`log_41`), daylight, three other people and a dog about: one press, take-off, 15 s of hover, **27 s of follow**, then the wearer lost beside a feeder pole, 6 s of looking, 48 s of hover, landing by the owner's switch. Nothing was hit. The owner: it almost hit a pole, seemed to dodge it, went up and would not follow again.

**No obstacle detection exists**, on the drone or in the program (the Pixhawk's is off, `CP_DIST` -1, and has no sensor). The drone did not see the pole. It is planned as checkpoints 4 and 5 of `docs/STAGED_PLAN.md`.

**At the pole** (times on the Pi's clock; second in the video = this less 80.1):

| Time | Video | What happened |
|---|---|---|
| 121.1 to 121.7 s | 0:41 | The wearer walks past behind the pole. Half hidden they look narrow, and narrow is read as far: 4.5, 6.7, 7.8 m, while the body's height in the picture says 3.4 all along. The drone speeds up to 1.8 m/s, towards the wearer and the pole |
| 121.7 to 121.9 | 0:42 | They step clear of the pole: 7.8 m becomes 3.8 in a quarter of a second, which looks like somebody rushing at the drone |
| 121.94 | 0:42 | "The wearer is coming at the drone: up": the rule against flying over the wearer's head climbs 1.7 m; the brake for the wearer stops it. The pole was then about 1.8 m ahead |
| 122.45 | 0:42 | The climb takes the wearer out at the bottom of the picture |
| 122.5 to 128.5 | 0:43 | Looks for 6 s, mostly towards the building, gives up, asks for Hold |
| 142 to 175 | 1:02 to 1:35 | The camera sees the wearer again and says "shirt 100%", but in Hold the program waits for the pilot: Follow off and on again. The Follow switch stayed on throughout (channel 8 unchanged from 20.5 to 102.5 s of the log) |

The wearer came back into view about 13 s after the loss: a search of 30 s would still have been on then, though turning, so whether it had seen them is not known.

No sign of a touch: no blow over 35 m/s2 in the log, and full motor order only in the climb (read by the session of problem F9).

So the climb and the stop were for the wearer, and the pole itself helped to set them off. It came to a stand something like half a metre to a metre from the pole (from the pole's place in nine pictures; rough). Going straight on at that speed it would have passed within about 0.4 m of its middle: luck, not a dodge.

**Why it gave up so early:** [[projects/drone/problems/F28-the-drone-gives-up-looking-after-6|F28]]. The simulator looks for 30 s, the drone for 6: two settings never reached it.

**Height and distance by the video** ([[projects/drone/problems/F27-the-program-takes-the-camera-to-look|F27]]'s method, 98 to 122 s): **1.6 m up, the lens under 1.8 m in 91% of the pictures**, where 2.0 was asked and 2.2 believed; 4.3 m away in the middle, 6% in 1.8 to 3.2 m. The wearer was cut by the picture's bottom edge in a third of the pictures (113 of 345).

**The lens angle again:** +1.4 degrees against the Pixhawk's level from this flight's house lines (44 pictures, half 1.2 to 2.1), +0.9 in the first. **The boxes again:** 38 and 72 pixels too high ([[projects/drone/problems/D20-the-turned-detector-on-the-chip-puts|D20]]).

**The battery again** ([[projects/drone/problems/H19-the-battery-warnings-come-far-too-early|H19]]): called low from 41 s, emergency at 88 s, 1% at the least; 12.33 V at rest before, 11.51 V just after, 386 mAh counted.

## Record

All figures of both flights, the second-by-second timelines and how to review them: [[journal/drone-session-2026-12-20-first-follow-flights|the session page]].

`data/flight-review-2026-12-20/`: `clock.py`, `pole.py`, `pole_place.py`, `horizon_41.py`, `true_place_41.py`. Private: `sim/flights/real/field_2026-12-20_pole/`, videos `2026-12-20_13-21-34_second-follow-feeder-pole`; second copy made. **Clock:** Pi time = log time + 74.08 s, from the nose angle both recorded. The mode change, used first, was 0.95 s off here and 0.14 s in flight 40 ([[projects/drone/findings/finding-276-the-first-real-follow-94-seconds|finding 276]]: 42.49, not 42.63; its figures stay).

## Leads to

[[projects/drone/problems/F28-the-drone-gives-up-looking-after-6|F28]], [[projects/drone/problems/F27-the-program-takes-the-camera-to-look|F27]], [[projects/drone/problems/D20-the-turned-detector-on-the-chip-puts|D20]], [[projects/drone/problems/H19-the-battery-warnings-come-far-too-early|H19]]. Nothing on the drone was changed.
