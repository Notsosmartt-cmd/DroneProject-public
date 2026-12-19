---
title: >-
  S36: Every idea waits for flights in real time: no fast simulator of the follow logic
category: projects
tags: [drone, problem, simulator]
node: problem
id: S36
area: simulator
status: done
track: software
found_in: R043
sources:
  - "conversation"
created: 2026-12-19T07:03:35Z
updated: 2026-12-19T09:09:24Z
summary: >-
  A fast simulator that runs the node's own code on a clock of its own, with a simple drone and a camera that answers from geometry and recorded errors. The owner's go 2026-12-19. Gazebo then confirms.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# S36: Every idea waits for flights in real time: no fast simulator of the follow logic

## Problem and evidence

Gazebo flies in real time: 49 flights an hour with four at once ([[projects/drone/findings/finding-252-how-fast-the-simulator-testing-went|finding 252]]), and a set of 8 or 12 says little about how often a program is good ([[projects/drone/findings/finding-253-a-passed-set-of-8-or|finding 253]]). Replays are quick, but the recorded drone does not react to the new program. Gazebo itself cannot simply be sped up: the node runs on the real clock and needs every picture drawn.

## Fix

The owner's go, 2026-12-19: build it. The node's own `main.cpp`, pipeline, tracker, lock and control code, not a line changed, with three things put in their place when it is built:
- **the clock:** one of its own, one thread at a time, so the same case gives the same flight every time;
- **PX4:** a simple drone behind the same calls, its answer to a command fitted to the Gazebo flights' logs;
- **the camera and the models:** the person's box, shirt answers and shoulders worked out from where everybody stands, plus errors drawn from recorded flights in the same situation (feet cut off, behind a wall, crouching, side on).

It does not replace Gazebo: it finds the cases that go wrong and compares programs on many flights; Gazebo confirms. It knows only the errors that were recorded, so a new model, figure or kind of scene still needs Gazebo first.

## Test and pass mark

Before it is believed: programs whose Gazebo results are known are flown on it with the same cases, and it must put them in the same order and show the same kind of faults. Flights used for that are not among those its errors were taken from.

**The exam, 2026-12-19, 03:20: passed.** Each set with the version that flew it in Gazebo; 48 fast flights for a set of 8, 72 for one of 12:

| Set | Version | Fast, good | Gazebo, good |
|---|---|---|---|
| `low11` | first34 | 79% | 7 of 8 |
| `low12` | first35 | 81% | 6 of 8 |
| `low13` | first36 | 77% | 5 of 8 |
| `low14`, `low15` | first37 | 94%, 98% | 8 of 8, 8 of 8 |
| `low16`, `low17` | first39 | 90%, 98% | 8 of 8, 7 of 8 |
| `low18`, `low19` | first40 | 94%, 98% | 8 of 8, 8 of 8 |
| `line14`, `line16`, `line17` | first37, 39, 40 | 96%, 97%, 97% | 12 of 12 each |
| `walk38` (shoulders) | first37 | 60% | 7 of 12 |
| `walk39` (without) | first37, without shoulders as first38 | 62% | 10 of 12 |
| `walk40`, `walk41` | first39, first40 | 56%, 57% | 9 of 12, 9 of 12 |
| `low20`, walls never flown before | first40 | 85% | 6 of 8 |

- Over the 14 sets known when it was worked out: 109 good of 140 expected, give or take 8; Gazebo had 115. No set is further off than chance allows (the oddest: 0.16).
- `low20`, `line17` and `walk41` are the stricter part: none of their flights is in the library. In `low20` it names flights 1, 3 and 5 as the weak ones; Gazebo missed 3 and 5. The other sets' flights are in the library, which can flatter the agreement.
- It looks somewhat too strict on turning walks: 56 to 62% against 35 of 48 (73%).
- The node's distance error: 5 to 95% from -0.20 to +0.17 m here, -0.16 to +0.17 m in Gazebo (`line16`).

**Its own faults found on the way**, each by comparing with Gazebo: recorded errors joined with jumps (the drone rocked by 1 m); looks for the shoulders taken from the wrong picture, so that one in four counted as none; the drone moved by the autopilot's error of place, most of which is only its map being corrected.

How-to: `tools/fast_sim/README.md`.

## History

- 2026-12-19: found while looking at why testing is slow; prior work in [[references/drone-faster-simulation-testing-research]].
- 2026-12-19, 03:20: built, examined and used the same hour on the walls (L19).
- 2026-12-19, 05:50: a gap found: a person has never more than one box in it. In Gazebo the detector gives them twice now and then, above all in the picture in which a wall comes in; two wall flights were lost to that and it showed neither.
- 2026-12-19, 07:00: on the PC, when nothing flies there, **106,000 flights an hour** with 20 threads (`tools/fast_sim/on_pc.sh`), the same shares as on the Pi (60% and 94%). With that many settings can be searched together: `tools/fast_sim/search.py`, on 40 random walks (`walkg1`), judged on 40 others that no search sees (`walkg2`). Until then every set of turning walks, in Gazebo too, was the same twelve.
- 2026-12-19, 07:50: **its count of the time too far was wrong** for walkers who are found late: from 15 s after Follow, not after the first sight. Mended, and the exam repeated: all 23 sets agree with Gazebo within chance ([[projects/drone/findings/finding-258-on-walks-never-seen-todays-version|finding 258]]). The turning-walk shares of the first exam, above, are too low by it.
- 2026-12-19, 10:54: **beside Gazebo flights** (the owner's wish): `BESIDE=1` with `heavy_guard.py run --kind background`, a few threads of its own in Linux's idle class, not counted against flights. Tried with 8 threads beside four flights: six landed at 14.4 to 14.9 pictures a second (14.6 to 15.0 before), none disturbed, 71,000 to 148,000 fast flights an hour, more than 20 threads gave without it. Now 4 threads: 68,000 an hour; whether flights notice that is measured on one landing only (14.7).
- 2026-12-19, 10:54: it can answer for the shirt as the real photos do ([[projects/drone/findings/finding-266-with-the-shirt-answered-as-on|finding 266]]).
- 2026-12-19, 11:00: what the isolation leaves, by tens of seconds inside the flights: 14.74 pictures a second with nothing beside (202 of them), 14.58 with 8 threads (33), 14.62 with 4 (11; standard error 0.14). So a hundredth at most that can be told from chance; ten flights landed around it, none set aside. With 4 threads 77,000 to 87,000 fast flights an hour.
- 2026-12-19, 11:42: `FAST_REAL=3 FAST_STAY=7 FAST_FLICKER=0.26`: refusals by view and lasting as on the real clips. Judge follow and lock rules with it from now on, besides Gazebo's easy figure. Twice today Python itself crashed (segmentation fault) while the PC was fully loaded.
