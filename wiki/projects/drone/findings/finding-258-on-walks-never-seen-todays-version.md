---
title: >-
  Finding 258: On walks never seen today's version is good in 39 of 100, and no settings mend it
category: projects
tags: [drone, finding, audit]
node: finding
id: 258
number: 258
status: recorded
sources:
  - "conversation"
created: 2026-12-19T12:13:57Z
updated: 2026-12-19T12:13:57Z
summary: >-
  CORRECTED: the 39% came from a fault in the fast simulator's scoring; on the same walks it is 55%, Gazebo 7 of 12. 40 random turning walks no search had seen: 15.6% pass under 1 m over the head. The twelve walks of every set so far: 59%. 174 combinations of 14 settings: passes nearly halved at best, good flights no more than 42%.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# Finding 258: On walks never seen today's version is good in 39 of 100, and no settings mend it

## Correction, 07:50: the good flights are counted wrong below

The fast simulator counted the time too far from 15 s after Follow came on, Gazebo's judge from 15 s after the wearer was first found. Every slow first find stood as falling behind. It showed when Gazebo flew twelve of the same walks (07:15 to 07:43, 36 flights, none disturbed):

| | Gazebo | Fast, wrong | Fast, mended |
|---|---|---|---|
| `walk43`, unseen walks as it is | 7 of 12, 2 passes under 1 m | 39% | 55% |
| `walk44`, the same with the fourth's settings | 9 of 12, 1 pass | 36% | 59% |
| `line20`, straight line with them | 12 of 12 | 94% | 91% |

- The passes over the head were counted right. **The good flights and the ranking of the 174 settings below were not**; the search is being repeated.
- What stands: turning walks are not ready (7 of 12 and 9 of 12 for a mark of 10), and all sets before were the same twelve walks.
- The whole exam repeated with the mended count, 240 or 360 fast flights a set: crouches and walls 79 of 88 in Gazebo for 77 expected (give or take 6), straight line 60 of 60 for 57 (4), turning walks 60 of 84 for 53 (9).

## What was found, as first written

Every set of turning walks from `walk34` to `walk42`, in Gazebo and on the fast simulator, was the same twelve walks. On 2026-12-19, 07:02 to 07:13, 80 random ones were made (to and fro, away and back, corners, rounds, wandering with and without stops, 0.7 to 1.4 m/s): `walkg1` to search on, `walkg2` for the final check only. first45, new torso classifier, both wall rules on, on the fast simulator ([[projects/drone/problems/S36-every-idea-waits-for-flights-in-real|S36]]).

**As it is:**

| Walks | Flights | Good | Under 1 m over the head | Under 0.5 m |
|---|---|---|---|---|
| the twelve flown so far (`walk41`) | 96 | 59% | 13.5% | 9.4% |
| `walkg2`, never seen | 320 | **39%** | **15.6%** | 11.9% |

So the 9 to 10 of 12 in Gazebo said little about turning walks in general.

**Fourteen settings searched together:** 174 combinations on `walkg1` and the straight line, the best 14 again with other seeds, the best four on what no search had seen:

| | `walkg2` good | Under 1 m | Straight line good | Walls, crouches |
|---|---|---|---|---|
| as it is | 39% | 15.6% | 90% | 100%, 96% |
| best by the second round | 36% | 11.2% | 93% | 100%, 100% |
| second | 40% | 9.1% | 71% | 100%, 100% |
| third | 42% | 9.1% | 88% | 100%, 100% |
| fourth | 41% | 8.4% | 94% | 100%, 100% |

- The fourth is better than today's at everything, a little: the braking rule, catching up with more room, a softer gain, the turn told by the shoulders, the climb a little earlier (its values: `walk44.json`). About 3 points give or take for the passes.
- None comes near the mark. Settings will not mend the turning walks; the drone has to do something else once they have turned ([[projects/drone/problems/F22-in-turning-walks-the-drone-passes-less|F22]]).
- The winners of the first round fell back in the second (50% good to 41%): 64 flights a setting are few, and the best of 174 is partly the luckiest.

Being checked in Gazebo: the first twelve of `walkg2` as it is (`walk43`) and with the fourth's settings (`walk44`), and the straight line with them (`line20`).

## Record

- `tools/fast_sim/search.py`, `tools/one_button/cases/walkg1.json`, `walkg2.json`.

## Leads to

[[projects/drone/problems/F22-in-turning-walks-the-drone-passes-less|F22]], [[projects/drone/findings/finding-253-a-passed-set-of-8-or|finding 253]]
