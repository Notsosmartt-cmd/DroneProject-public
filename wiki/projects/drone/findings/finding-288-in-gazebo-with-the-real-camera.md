---
title: >-
  Finding 288: In Gazebo with the real camera angle a 4 m follow holds the wearer, 3.5 m and 2.5 m do not
category: projects
tags: [drone, finding, audit]
node: finding
id: 288
number: 288
status: recorded
sources:
  - "conversation"
created: 2026-12-21T10:04:56Z
updated: 2026-12-21T10:04:56Z
summary: >-
  In Gazebo with the real camera angle a 4 m follow holds the wearer, 3.5 m and 2.5 m do not
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-21
---

# Finding 288: In Gazebo with the real camera angle a 4 m follow holds the wearer, 3.5 m and 2.5 m do not

## What was found

The owner, 2026-12-21: "lets test farther" ([[projects/drone/findings/finding-286-after-the-angle-fix-the-drone|finding 286]]). 44 Gazebo flights, 04:21 to 04:56: the camera at its real place (`camera_tilt` 9.4), the chip's turned detector (`SIM_DETECTOR_TURNED=1`), the box shift, search 60 s, build `shirt_node_boxshift`, new seeds. judge.py's band does not fit a farther follow, so the marks were written before (`tools/audit/results/2026-12-20/far_marks.txt`) and scored by `data/flight-review-2026-12-20/score_far.py`.

| Set | Safe | Still following | Searches over 10 s | True distance, middle (asked) | Wearer held |
|---|---|---|---|---|---|
| **4.0 m, straight walks** | **8 of 8** | **8 of 8** | **0** | 3.95 (4.0) | 98% |
| **4.0 m, crouches and walls** | **4 of 4** | **4 of 4** | **0** | 3.88 | 99% |
| 4.0 m, walks back towards the drone (walk53) | 8 of 8 | 8 of 8 | 4 | 4.52 | 71% |
| 3.5 m, straight walks | 8 of 8 | 8 of 8 | 0 | 3.47 | 98% |
| 3.5 m, crouches and walls | **3 of 4** (one down to 0.92 m) | 4 of 4 | 2 | 3.31 | 68% |
| 3.5 m, walks back | **7 of 8** (0.33 m over a head) | 8 of 8 | 6 | 4.32 | 69% |
| 2.5 m as on the drone (control) | 3 of 4, **one touch** | 4 of 4 | **4 of 4** | 3.30 | 64% |

**4.0 m meets every mark; 3.5 m does not.** The control repeats flight 43 (a touch, every flight with a long search), so the test is believable; Gazebo's chip loses the wearer by distance much as the drone did: 69 / 25 / 21 / 4 / 0% under 2.5 / 2.5-3 / 3-3.5 / 3.5-4 / 4-5 m, against 80 / 58 / 11 / 4 / 3% in flight 43.

Beside it, the other session's fast simulator fitted to flight 43 ([[projects/drone/findings/finding-287-with-the-real-lens-a-follow|finding 287]]): good straight walks 15 / 57 / 81 / 92% at 2.5 / 3.0 / 3.5 / 4.0 m; every touch in walks where the wearer comes back towards and past the drone or turns well over 90 degrees, none in walks with turns up to 90 degrees.

**Loaded** with the owner's word, about 05:00: `follow_standoff_m=4.0`, nothing else changed (save state 5 `follow-4m-2026-12-21`, `data/known-good-2026-12-21f`; back to 2.5 m: state 4). The field cards say 4 m. **Still risky with a level lens:** walking back towards the drone (rule on the card), and long searches in those walks.

## Record

Sets `farnow`, `far35_*`, `far40_*` in `tools/one_button/cases/`; flights `sim/flights/takeoff/far*` (not in git); `make_standoff_cases.py`, `standoff_test.sh`, `standoff_recount.py`, `gazebo_view_by_distance.py`, `score_far.py` in `data/flight-review-2026-12-20/`.

## Leads to

[[projects/drone/problems/F27-the-program-takes-the-camera-to-look|F27]], [[projects/drone/problems/F23-at-a-brisk-walk-the-drone-stays|F23]]. The next real flight is the test.
- 2026-12-21, flown: held 76% and 68%, nearest 2.6 m; the losses came from other causes ([[projects/drone/findings/finding-289-at-4-m-the-drone-held|finding 289]]).
