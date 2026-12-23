---
title: >-
  Finding 291: In Gazebo flight 1's geometry at 3.2 m is no better than 4 m, and Gazebo does not reproduce flight 1 either
category: projects
tags: [drone, finding, audit]
node: finding
id: 291
number: 291
status: recorded
sources:
  - "conversation"
created: 2026-12-22T01:57:21Z
updated: 2026-12-22T01:57:21Z
summary: >-
  In Gazebo flight 1's geometry at 3.2 m is no better than 4 m, and Gazebo does not reproduce flight 1 either
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-22
---

# Finding 291: In Gazebo flight 1's geometry at 3.2 m is no better than 4 m, and Gazebo does not reproduce flight 1 either

## What was found

The owner's go of 2026-12-21: test flight 1's real geometry on the corrected code ([[projects/drone/findings/finding-290-what-the-six-real-follows-measure|finding 290]]). 78 Gazebo flights, 19:23 to 20:56. Settings:
- camera at its real place, the chip's turned detector, new seeds (+70000)
- speeds unchanged in every arm
- marks written before flying (`tools/audit/results/2026-12-20/f1_geometry_marks.txt`)
- scored by `data/flight-review-2026-12-20/score_far.py`

| Arm | Straight walks: safe / following / true distance / height | 1.5x pace (1.2-2.1 m/s) | Crouches and walls | Turning walks (back past the drone) |
|---|---|---|---|---|
| **gf1**: flight 1 as it flew (wrong angle, no box shift, no long search) | 5 of 8 safe (nearest 1.36 m) / 8 / **2.58 m** / 1.71 m | 7 of 8 / 8 / 2.63 / 2.17 | 4 / 3 of 4 / 2.76 / 1.71 | 4 safe, 4 following, 4 long searches, nearest 0.84 |
| **g32**: 3.2 m at 1.8 m up, corrected | 8 / 8 / 3.23 / 1.86, held 100% | 8 / 8 / 3.19 / 1.85, held 99% | 4 / 4 / 3.20 / 1.94 | **1 touch**, 3 of 6 safe, 6 long searches, held 75% |
| **g40**: 4.0 m at 2.0 m up (the drone now) | 8 / 8 / 4.00 / 2.08, held 98% | 8 / 7 of 8 (one run without data) / 3.97 / 2.03, held 99% | 4 / 4 / 3.83 / 2.13 | no touch, 5 of 6 safe, 5 long searches, held 76% |

**By the marks**
1. **Gazebo does not reproduce flight 1.** gf1 kept 2.6 m true, as asked, and its distance reading was right. On the drone the same settings read 3.6 m while truly 4.4 m back ([[projects/drone/findings/finding-276-the-first-real-follow-94-seconds|finding 276]]). The extra distance and the misreading of flight 40 are not in Gazebo, as they were not in the fast simulator ([[projects/drone/problems/S45-the-fast-simulator-does-not-reproduce-flight|S45]]). The comparison below therefore rests on simulators that do not reproduce flight 1; [[projects/drone/problems/S46-rebuild-the-six-real-follows-as-simulated|S46]] is the work that must close that gap.
2. **Safety.** g32 and g40 both pass in straight, fast and low walks (nearest 1.63 and 2.72 m). In the turning walks, which the field card forbids, g32 touched once (0.18 m) and g40 did not.
3. **Following.** Both pass.
4. **g32 is not preferred.** It holds as well, but in the fast walks its distance (3.19 m) is not nearer flight 1's 4.4 m than g40's (3.97 m), and it had more long searches in turning walks (6 against 5). **The drone keeps 4 m.** The fast simulator agreed (touches 16% against 9% of flights, all in turning walks).

**Also seen.** At 1.5 times the pace the simulated drone kept 3.97 m against 4.0 asked: it did not trail as the real drone did (5.3-6.5 m, [[projects/drone/problems/F23-at-a-brisk-walk-the-drone-stays|F23]]). So the real trailing is not explained by the walker's pace alone. [[projects/drone/problems/S46-rebuild-the-six-real-follows-as-simulated|S46]]'s timed real walks are where to look next.

## Record

Sets `gf1_*`, `g32_*`, `g40_*` (`tools/one_button/cases/`, made by `data/flight-review-2026-12-20/make_f1_geometry_cases.py`). Flights in `sim/flights/takeoff/` (not in git). Fast-simulator figures: the simulation session (F23 history, 19:25).

## Leads to

[[projects/drone/problems/S46-rebuild-the-six-real-follows-as-simulated|S46]], [[projects/drone/problems/S45-the-fast-simulator-does-not-reproduce-flight|S45]], [[projects/drone/problems/F23-at-a-brisk-walk-the-drone-stays|F23]], [[projects/drone/problems/S41-the-simulated-walks-never-go-faster-than|S41]].
