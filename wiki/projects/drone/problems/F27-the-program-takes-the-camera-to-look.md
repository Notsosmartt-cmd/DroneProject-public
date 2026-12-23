---
title: >-
  F27: The program takes the camera to look 12 degrees further down than it does
category: projects
tags: [drone, problem, follow]
node: problem
id: F27
area: follow
status: found
track: software
found_in: R044
sources:
  - "conversation"
created: 2026-12-20T18:01:27Z
updated: 2026-12-20T18:01:27Z
summary: >-
  The program takes the camera to look 12 degrees further down than it does
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-20
---

# F27: The program takes the camera to look 12 degrees further down than it does

## Problem and evidence

`camera_pitch_deg` is -11.62 in `pi-follow.txt`: 22 degrees down on the bench (the card and string of 2026-12-12, [[projects/drone/findings/finding-148-a-card-and-string-measurement-puts|finding 148]]) less the Pixhawk's level setting of 10.4. In the first real follow ([[projects/drone/findings/finding-276-the-first-real-follow-94-seconds|finding 276]]) the level lines of the buildings (siding, eaves) meet at the true horizon, and that puts the lens **0.7 degrees above** the Pixhawk's level (half of 193 pictures within 0.2 to 1.3; four stretches of the flight +0.5 to +2.9). So the lens looks about 10 degrees down on the bench, not 22.

Two checks without the building lines agree: the barometer's 1.6 m of descent in the landing, and the place of the people next door' houses in the picture (the assumed horizon lies along their roof tops).

What it does: the program believes itself about 0.5 to 1.4 m higher than it is, more the farther the wearer, and the wearer about half a metre nearer. It flew 1.7 m up instead of 2.0 in the first half, with the lens, and so the propellers, at the height of the owner's head, and stood too far back.

**A second way, and when it came about** (`data/flight-review-2026-12-20/verticals.py`: upright door and window frames instead of level lines):

| When | Lens down, on the bench | Against the Pixhawk's level |
|---|---|---|
| Card and string, 2026-12-12 (what the program uses) | 22 | -11.6 |
| Room photo, 2026-12-11 23:14, the same edges method | 15.6 | |
| Indoor video, 2026-12-19 14:42, before the failed take-offs (Pixhawk reading -10.2) | **11.1** | -0.9 |
| The follow, 2026-12-20, upright edges (50 pictures, half -1.1 to 2.1) | about 10 | +0.4 |
| The follow, level lines (193 pictures) | about 10 | +0.7 |
| The follow, level lines again on the corrected clock | about 9 to 10 | +0.9 |
| The second follow the same day, level lines ([[projects/drone/findings/finding-280-the-second-real-follow-a-feeder|finding 280]]) | about 9 | +1.4 |
| Size of the ground speed against GPS, another session ([[projects/drone/findings/finding-277-without-gps-on-the-real-follows|finding 277]]) | not counted as a confirmation | speaks against -11.6 (31% too slow there), cannot choose between about +5 and -4; its first answer, 0 to -1, had used this page's height and was withdrawn |

**The owner cannot move the camera (2026-12-20)**, so way 2 below is the one left. In the second follow the lens was under the top of the wearer's head in 91% of the pictures.

So the best estimate is **10 to 11 degrees down on the bench, give or take 2; about 0 against the Pixhawk's level**. The failed take-offs of 2026-12-19 did not move it. The lens is the maker's figure and its distortion is not corrected.

**Not known:** which came before. The card reading may have been off (the picture method of [[projects/drone/findings/finding-146-the-cameras-tilt-read-from-the|finding 146]] gave 11 to 20), or the taped camera moved between 2026-12-12 and 2026-12-19 14:42 (the flights and crashes by hand fall in that time).

## Fix

Not chosen; nothing changed. Two ways, both with [[projects/drone/problems/D20-the-turned-detector-on-the-chip-puts|D20]] in the same change:

1. **Tilt the camera back to 22 degrees on the bench**, the angle everything was tuned and flown for in the simulator. Then the number stays as it is.
2. **Leave the camera and correct the number** to about +0.5. Tried on the recorded boxes of the follow (`corrected.py`; the shift learned on one half of the flight, judged on the other):

| | Distance off, middle (90% within) | Height off, middle (90% within) | Lens before the landing (barometer 1.7) |
|---|---|---|---|
| as flown | -0.47 m (0.92) | +0.56 m (1.16) | 2.10 m |
| boxes only | -0.62 (1.12) | +0.81 (1.42) | 2.28 |
| angle only | +0.01 (0.30) | **-0.29** (0.40) | 1.54 |
| **both** | **-0.02 (0.29)** | **+0.01 (0.10)** | **1.75** |

The video's own figures use the same angle, so only the landing column is independent.

**But the number alone does not bring back the view.** With the lens where it is, the feet leave the picture nearer than about 3.1 m at 2 m up (2.0 m at the planned angle). At the follow's 2.5 m the drone would fly on its carried distance and the shoulders nearly all the time ([[projects/drone/findings/finding-222-the-camera-looks-too-high-for|finding 222]] shows what that costs). Way 2 therefore needs the simulated camera put at the true angle and the follow flown again; way 1 does not.

**The fast simulator shows the fault** (2026-12-20, `angle_in_fast_sim.sh`, program `build51`, 144 flights an arm, the same seeds; only the number given to the program differs, by 12.1 degrees):

| | Good by the marks: straight walks | walks with turns | True height, middle | True distance, middle |
|---|---|---|---|---|
| right number, lens as planned | 72 of 72 | 47 of 72 | 2.03 m | 2.78 m |
| number 12 degrees wrong | **0 of 72** | **0 of 72** | **1.39 m** | 2.97 m |

It flew lower there than the real drone, which had D20's shift and F25's stop working against the wrong number. So way 1 and the logic of way 2 can be judged there; the lens at its true place (`MOUNT` in `geometry.hpp`) and cut-off feet rest on errors recorded at the planned angle, so way 2 also needs a Gazebo set.

**Tried on the second flight, which had no part in working them out** (`corrected_41.py`): with boxes and angle corrected the hover before the landing reads 3.6 m; the barometer came down 3.4 from there, so about 3.5; as flown 4.4. In the follow: height off by +0.01 m (90% within 0.09), distance by +0.03 (0.25).

**Way 2 in the fast simulator, the lens at its real place** (`lens_in_fast_sim.sh`, `lens_why.sh`; program `build51`, 320 flights an arm, the same seeds; no box shift there):

| | Straight walks | Walks with turns | Crouches, walls | True height, middle | Lens under 1.8 m |
|---|---|---|---|---|---|
| lens as planned | 119 of 120 | 81 of 120 | 76 of 80 | 2.04 | 0% |
| as the drone is now | 0 | 1 | 0 | 1.38 | 87% |
| number right | 87 | 30 | 72 | 2.05 | 1% |
| number right, search as on the drone (F28) | 69 | 28 | 62 | 2.02 | 0% |

So the number puts the height right and saves most straight walks, and does not bring back what the planned view gave: in the walks with turns the drone passes 0.4 m over the head in the middle (1.1 as planned). The follow has to be tuned for the real view before walks with turns. The errors were recorded at the planned angle, so a Gazebo set decides.

## Test and pass mark

1. The angle measured twice by two ways that agree within 2 degrees.
2. This flight replayed with the corrected figures: height within 0.2 m of the barometer's 1.7 before the landing.
3. In the simulator, the angle wrong by 12 degrees on purpose gives this flight's error, and the corrected one the standard sets' results.
4. On the drone: standing wearer, lens 1.8 to 2.2 m up and 2.2 to 2.8 m away by the video.

## History

- 2026-12-20: found when the owner asked whether the log had been checked against the video.
- 2026-12-20, about 15:20: **loaded for a real test, the owner's choice** (the Gazebo set fix1 was stopped before any flight finished; the owner chose a real test instead). `camera_pitch_deg=0.98` (9.4 down on the bench) and `camera_box_shift` on (D20), program built from git 537dbd5 (the box shift is the only change to node/ since the first follows), 1,504 checks pass on the Pi. Nothing of speeds or follow settings changed. State: `data/known-good-2026-12-20c`. **Save state to go back to: `before-angle-fix-2026-12-20`** (`data/save-states/`, on the Pi in `~/save_states/`, on B: in `DroneProject-SaveStates`): `bash ~/save_states/before-angle-fix-2026-12-20/rollback.sh` on the Pi.
- What to expect, from the fast simulator and the replays: about 2.0 m up instead of 1.6 to 1.7, and it comes nearer than before (the distance it holds was read about half a metre short). Not shown in Gazebo. Walks with turns touched somebody in about 6% of simulated flights; straight walks and crouches none.
- 2026-12-20, 15:17 (fast simulator, `tune_view.sh`: the lens at its real place, search 60 s, the shirt refused as on the real clips, another person about; 320 flights an arm): **how exact the number must be.** Height in the middle 1.88 m with the number 3 degrees too far down, 2.08 right, 2.36 three degrees too far up; none of these touched anybody in straight walks. So an error of the measured angle of 1 to 2 degrees is no danger. Against the view the follow was tuned for (`planned`, the same conditions): good 37.5% against 61%, touches in walks with turns 5.8% against 1.7%. A farther or higher follow (3.0 m and 2.2 m, 2.5 m and 2.4 m) touched less but was good less often; not adopted, the owner's follow goal stays.
- 2026-12-20, 15:44, the first real flight with the fix ([[projects/drone/findings/finding-283-the-first-real-follow-with-the|finding 283]]): over the head all the time (true 2.5 m, 0% under the head; before 43% and 88%), the program's distance 0.99 of the video's. Works; it stays on the drone. Left: the trailing (F23) and the width (F24).
- 2026-12-21 ([[projects/drone/findings/finding-286-after-the-angle-fix-the-drone|finding 286]]): **the fix made the follow worse.** Put right, the drone comes to 2.5 m at 2.0 to 2.5 m up, where a level lens loses the wearer under the picture: nobody detected 58 to 80% under 3 m, 4% and less from 3.5 m. The measurement is right; the follow was tuned for the lens at 22 degrees down. Ways out on the finding's page.
- 2026-12-21: the follow moved to 4.0 m behind to match the level lens ([[projects/drone/findings/finding-288-in-gazebo-with-the-real-camera|finding 288]]); loaded, not flown yet.
- 2026-12-21: flown at 4 m: under 3 m the wearer is lost in 25-27% of pictures (80% and 58% in flight 43), the climbs fell, held 76% and 68% ([[projects/drone/findings/finding-289-at-4-m-the-drone-held|finding 289]]).
