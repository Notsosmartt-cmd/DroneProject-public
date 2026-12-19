---
title: >-
  Finding 266: With the shirt answered as on real photos from behind the straight follow falls from 93 to 74 percent
category: projects
tags: [drone, finding, audit]
node: finding
id: 266
number: 266
status: recorded
sources:
  - "conversation"
created: 2026-12-19T15:55:15Z
updated: 2026-12-19T15:55:15Z
summary: >-
  Gazebo's figure is called the wearer from behind 99 times in 100, the real photos 47. With the real shares in the fast simulator: straight line 93 to 74% good, 7% let go for good; back to the drone at the start 96 to 62%, 17%. Doubt does no harm, refusals do.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# Finding 266: With the shirt answered as on real photos from behind the straight follow falls from 93 to 74 percent

**Corrected the same day:** the figures below assume that an answer stays about a second and use the back's share of refusals for every view. On the real clips refusals come back for 3 to 10 s, and the follow then does worse: [[projects/drone/findings/finding-268-refusals-counted-a-third-while-nobody|finding 268]], which also has the rule that mends it.

## What was found

Every flight, in Gazebo and on the fast simulator, rests on a figure whose back the torso classifier calls the wearer 99 times in 100. On the real photos ([[projects/drone/findings/finding-262-the-real-crops-by-view-and|finding 262]] and the count of its session) the drone's pair of classifiers answers, for people of 200 px and more:

| | Target | Can't tell | Not target |
|---|---|---|---|
| front | 87% | 0 | 13% |
| side | 76% | 4% | 20% |
| **back** | **47%** | 30% | **24%** |

Put into the fast simulator (`FAST_REAL`: the share of target by view and by size, an answer staying about a second; of the rest 0.44 "not target"), program first49 with the drone's settings, 240 or 360 flights a set:

| | As in Gazebo | Real shares, the rest all "can't tell" | **Real shares as counted** |
|---|---|---|---|
| Straight line | 93% | 93% | **74%**, 7.2% let go for good |
| Back to the drone at the start | 96% | 98% | **62%**, 17.2% |
| Crouches and walls | 100% | 97% | 86 to 88%, 2.5 to 5% |
| Turning walks | 64% | 69% | 41%, 8.3% |

- **"Can't tell" does no harm. The quarter of back views that are refused does.**
- Let go of means that the drone looks round, then holds its place and waits for the pilot. The nearest in any straight flight stays 1.30 m.
- So the straight follow is proven in simulation, and the wearer's real back is its largest open question.

**What this does not show.** The photos are from a phone, single pictures, one wearer, two days; on the real clips the lock is on the wearer 68% of the time. How long a wrong answer lasts is an assumption (a second in the middle). The shares may only be used to stress the follow, never to tune the classifiers or a threshold on them.

## What helps already

Same seeds, real shares as counted; a share's standard error is 1 to 3 points:

| Good (let go for good) | Settings now | Brake 0.4 s | New search (finding 264) |
|---|---|---|---|
| Straight line | 74% (7.2%) | 77% (6.9%) | **83% (3.1%)** |
| Back to the drone at the start | 62% (17.2%) | 69% (15.0%) | **75% (9.2%)** |
| Crouches | 86% (5.0%) | 84% (5.0%) | **95% (2.5%)** |
| High walls | 88% (2.5%) | 89% (2.1%) | **98% (2.1%)** |
| Turning walks | 41% (8.3%) | 34% (8.1%) | **49% (2.5%)** |

The new search helps in every set, the quicker brake alone does not clearly. Nearest in any straight flight: 1.16 m with the new search, 0.94 m with the brake alone, 1.30 m now. Gazebo flies the new search next (walk46, walk45, line22, low31).

## Left to do

Problem [[projects/drone/problems/L20-real-back-views-of-the-wearer-are|L20]].

- The drone knows from the shoulders that it sees a back. A "not target" then says less than one from the front and could count less for the one it follows, as half hidden ([[projects/drone/problems/L19-half-hidden-behind-a-wall-the-wearer|L19]]). What that costs with strangers has to be measured on the real clips.

## Record

- `tools/fast_sim/world.cpp` (`FAST_REAL=0.44`); seeds 61000 on.
