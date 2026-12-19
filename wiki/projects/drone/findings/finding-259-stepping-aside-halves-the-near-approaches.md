---
title: >-
  Finding 259: Stepping aside halves the near approaches but the turning walks stay at half good; one setting mends the brisk walk
category: projects
tags: [drone, finding, audit]
node: finding
id: 259
number: 259
status: recorded
sources:
  - "conversation"
created: 2026-12-19T13:20:06Z
updated: 2026-12-19T13:20:06Z
summary: >-
  Fast simulator, scoring mended. 40 unseen turning walks: 54% good as it is; stepping aside brings passes under 1 m from 17% to 11 and near approaches from 34 to 17%, good flights 44 to 52%. follow_brake_react_s 0.4 for 0.5: straight line 92 to 99%.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# Finding 259: Stepping aside halves the near approaches but the turning walks stay at half good; one setting mends the brisk walk

## What was found

**Turning walks.** 194 combinations of 17 settings, stepping aside among them ([[projects/drone/problems/F22-in-turning-walks-the-drone-passes-less|F22]]), searched on `walkg3` and the straight line with the mended count ([[projects/drone/findings/finding-258-on-walks-never-seen-todays-version|finding 258]]); the best on `walkg4`, 40 random walks no search had seen, 400 fast flights each, 2026-12-19, 07:56 to 08:16:

| | Good | Under 1 m over the head | Nearer than 1 m | Far over 10 s | Straight line |
|---|---|---|---|---|---|
| as it is | 54% | 16.8% | 34% | 24% | 90% |
| aside at 2 m/s | 45% | 11.2% | 19% | 41% | 90% |
| aside at 1.5, back at 1 m/s | 52% | 11.5% | 17% | 36% | 90% |
| the best by score | 50% | 10.5% | 20% | 38% | 95% |
| another, 17 settings | 44% | 12.5% | 24% | 40% | **100%** |

A third fewer close passes, half the near approaches, and more falling behind. Not enough to switch on; turning walks stay off real flights.

**The straight line** (what flies first). The last row's 100% comes from one setting. `follow_brake_react_s` is the time the braking rule allows for the drone to answer; 300 fast flights of `line17`, 160 of `walkg3`, 64 of crouches and walls:

| Seconds | Line good | At 1.4 m/s | Too far there | Nearest in any | Crouches, walls |
|---|---|---|---|---|---|
| 0.5 (today) | 92% | 64% | 8.7 s | 1.53 m | 100% |
| **0.4** | **99%** | **100%** | 5.5 s | 1.42 m | 100% |
| 0.3 | 100% | 100% | 5.2 s | 1.32 m | 98% |

0.4 is taken to Gazebo (`line21`, `low30`) and the real Pi (`low_pi4`), for [[projects/drone/problems/F23-at-a-brisk-walk-the-drone-stays|F23]]. In the turning walks it may cost a little (passes 11 to 16%, within chance).

## Record

- `tools/fast_sim/search.py` with seeds 1000, 2000 and 3000 on; program of first47 (commit cc70d4d).
- One of the runs ended with a memory fault in Python itself (about 08:18); repeated, it ran. No hardware error in either log.
