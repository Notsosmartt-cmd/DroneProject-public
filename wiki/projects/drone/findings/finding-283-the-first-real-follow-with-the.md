---
title: >-
  Finding 283: The first real follow with the lens-angle fix: above the head all the time, the distance read right, still trailing
category: projects
tags: [drone, finding, audit]
node: finding
id: 283
number: 283
status: recorded
sources:
  - "conversation"
created: 2026-12-20T20:53:00Z
updated: 2026-12-20T20:53:00Z
summary: >-
  The first real follow with the lens-angle fix: above the head all the time, the distance read right, still trailing
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-20
---

# Finding 283: The first real follow with the lens-angle fix: above the head all the time, the distance read right, still trailing

## What was found

2026-12-20, 15:44:05 (`log_42`), late afternoon sun, nobody else close by: one press, take-off, 15 s of hover, **19 s of follow** across the lawn, landed by the owner's switch. The first flight with [[projects/drone/problems/F27-the-program-takes-the-camera-to-look|F27]]'s lens angle (0.98) and [[projects/drone/problems/D20-the-turned-detector-on-the-chip-puts|D20]]'s box shift on the drone, both loaded at about 15:20 at the owner's choice without a Gazebo set; speeds and follow settings unchanged. Nothing was hit.

| | Flight 40 | Flight 41 | **Flight 42, with the fix** |
|---|---|---|---|
| True height over the feet, middle (10% to 90%) | 1.8 (1.4 to 2.3) | 1.6 (1.5 to 1.8) | **2.5 (2.2 to 3.3)** |
| Lens under the top of the head | 43% | 88% | **0%** |
| Height the program believed | 2.0 | 2.3 | 2.3 |
| The program's distance against the video, same pictures | about 0.8 | about 0.85 | **0.99** |
| Distance it held, by the program | 3.6 | 4.1 | 4.2 |
| Boxes against the PC's, after the program's shift | 40 to 70 px high | 38 to 72 | **about 0** |

**What the fix did:** the program now knows where the wearer is. Its distance agrees with the video's in the middle (0.99; from the feet row 1.00, from the body's height 1.02). The drone stayed over the head all the time, about 0.5 m higher than asked, with the program believing 2.3 against 2.5: the lens may be a little nearer level than +1.0, or the wearer shorter than 1.80. Erring high is the safe side.

**What it did not change:**
- **It still trails**, at 4.2 m typically against 2.5 asked ([[projects/drone/problems/F23-at-a-brisk-walk-the-drone-stays|F23]]). That is now the follow itself, not the measurement.
- **The distance from the wearer's width reads a third short** (0.68 in the same pictures), when they are side-on or turning. 11% of the distance came from it. At 34.3 s (video 0:24) it took 6.2 m for 3.6 in a second, as at the feeder pole ([[projects/drone/findings/finding-280-the-second-real-follow-a-feeder|finding 280]]), and the drone climbed 1.3 m out of the wearer's way for 2.5 s ([[projects/drone/problems/F24-seen-at-an-angle-behind-a-wall|F24]]).
- After the landing it engaged on the ground again ([[projects/drone/problems/F26-after-an-automatic-landing-the-program-starts|F26]]); the motors were off.

**Also:** the battery setting ([[projects/drone/problems/H19-the-battery-warnings-come-far-too-early|H19]]): **no warning** in the flight, 100% before the start, 70% at the least under load, 78% after; 12.45 V at rest before, 11.98 after. The search ([[projects/drone/problems/F28-the-drone-gives-up-looking-after-6|F28]]) was not needed. 14 pictures a second, 51 ms to the answer. The shirt was answered on the wearer 69%, "not the shirt" 22% (mostly from behind), unsure 10%.

## In detail

**The flight, second by second** (video seconds; the whole table is `timeline_flight42.md`):

| Video s | What happened |
|---|---|
| 0 to 9 | hovering after the take-off, the wearer 6 m off and seen ("shirt"); the program reads 2.2 to 2.4 m up, the video 2.4 to 2.9 |
| 9.2 | Follow taken (Pi 20.2 s): "seen after 0 degrees of looking round", the picture says the autopilot's height is 0.56 m too high and the drone goes to 2.0 |
| 11 to 19 | the wearer walks away to 9 to 10 m; the drone sets off at up to 2.2 m/s and closes to 4 m by 19 s; the program's distance against the video 0.9 to 1.1 all along |
| 19.7 to 21 | the wearer close and partly cut by the picture's edge; distance carried and from the shoulders; lost for 0.2 s |
| 23 to 24.5 | the wearer side-on near the building; the distance from the width reads 4.9 against 7.4 true; **"the wearer is coming at the drone: up"** (Pi 34.25 s): the drone climbs to about 3.5 m for 2.5 s and comes down again |
| 25 to 28 | following on at 4 to 6 m; lost for 0.9 s at 27.7 |
| 28.7 | the owner's Land switch; on the ground at 34.2, motors off at 36.2 |
| 36.2 | the Pixhawk names its mode "Offboard" again and the program engages on the ground ([[projects/drone/problems/F26-after-an-automatic-landing-the-program-starts|F26]]) |

**Where the distance came from, and how right it was** (the same pictures, whole body in view):

| Source | Share of the follow | Program against the video, middle |
|---|---|---|
| feet row (ground) | 42% | 1.00 |
| shoulders | 28% | 1.08 |
| carried on from the last good reading | 18% | not measurable (the feet are out of the picture then) |
| the wearer's width | 11% | **0.68** |
| the body's height (a second reading, not used alone) | | 1.02 |

**How it flew:** speed 0.98 m/s in the middle, 2.11 at the most; behind the speed asked by 0.58 m/s in the middle; nose -8.6 to 11.1 degrees (10% to 90%), lean 5.7 in the middle and 18.4 at the most; turn 7.0 deg/s in the middle; climb 2.39 m/s at the most (the false "coming at the drone"). Motors 0.5, 0.51, 0.52, 0.56 in the middle, full order 1.1% of the time (the climb). GPS 23 satellites, speed error 0.22 m/s. Vibration figure 0.5, nothing clipped.

**The camera:** 14.1 pictures a second, at most 0.07 s between two; 51 ms from picture to answer in the middle (65 for 90%). The wearer in view 92% of the follow, cut by the bottom edge in 32% of the pictures (the feet out of view near by, as the real lens angle means). One person in view in 247 pictures, two in 3, none in 16. One lock all through (track 1), no doubt of who it was.

**Against the simulator:** the fast simulator's arm with the angle put right and the lens at its real place gave 2.08 m in the middle; the real flight 2.47. Higher than simulated, and a check that the simulator's real-lens copy is not kind on the height. Its distances (3.2 m in the middle there, 4.2 here) differ in that the simulated wearer walks at a set pace and the real one stopped and started.

## Record

`data/flight-review-2026-12-20/`: `true_place_42.py`, `distance_42.py`, `metrics_flight42.json`, `timeline_flight42.md`. Private: `sim/flights/real/field_2026-12-20_fix/`, videos `2026-12-20_15-44-05_third-follow-first-with-angle-fix`; second copy made. Pi time = log time - 0.66 s = video time + 10.45 s. The Pi lost power when it was moved to the battery before the flight: the bench session's log ends in zero bytes (83), nothing of the flight was lost.

## Leads to

[[projects/drone/problems/F23-at-a-brisk-walk-the-drone-stays|F23]] (trailing), [[projects/drone/problems/F24-seen-at-an-angle-behind-a-wall|F24]] (the width), [[projects/drone/problems/F26-after-an-automatic-landing-the-program-starts|F26]]. The fix stays on the drone; save state `before-angle-fix-2026-12-20` is not needed for now.
