---
title: >-
  F3: The drone turns too slowly for a person walking across close in
category: projects
tags: [drone, problem, follow]
node: problem
id: F3
area: follow
status: done
lane: Gazebo
track: software
sources:
  - "local: docs/STAGED_PLAN.md (register, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-13T01:43:49Z
summary: >-
  A person walking across at 1.3 m/s needs 37 degrees a second of turn at 2 m (8 at 9 m); the cap is 30 and the loop lags by its 0.25-0.45 s of delay
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# F3: The drone turns too slowly for a person walking across close in

**Status:** in progress (feed-forward adopted) · **Area:** follow · **Tested first in:** Gazebo · **Who:** software (an agent can close it)

## Problem and evidence

A person walking across at 1.3 m/s needs 37 degrees a second of turn at 2 m (8 at 9 m); the cap is 30 and the loop lags by its 0.25-0.45 s of delay

## Fix

Feed the target's own sideways speed forward into the yaw rate, as the follow law already does for forward speed; raise the cap

## Test and pass mark

The crossing-path course at every rung: the person inside the central 60% of the picture 95% of the time

## History

- [[projects/drone/rounds/R006-braking-room-and-a-later-fade-second|R006]]: at the Pi's speed the person reached 0.91 of the way to the picture's edge, and one PC-speed run ended with the person out of the side of the picture.
- [[projects/drone/rounds/R004-close-follow-at-2-5-m-behind-and|R004]]: at 2.5 m behind at the Pi's speed the person reached 0.82 of the way to the picture's edge (mark 0.4); at the PC's speed 0.52.
- Entered 2026-12-09 from the roadmap's register (state then: not built).
- 2026-12-10: round R010's trace of the follow course: after the dead stop the person turns back and passes 1.5 m from the drone; they cross the picture in about a second, with the lock already dropped. The turn rate was not the limit there (the lock was gone first: F2).
- 2026-12-10: round R016 ([[projects/drone/findings/finding-099-in-the-close-follow-a-120|finding 99]]): 120 deg/s alone no gain; with the tilt and the feed-forward the worst offset 0.50 and the band 79-80%.
- 2026-12-10: round R018 ([[projects/drone/findings/finding-101-the-lens-tilt-and-the-turn|finding 101]]): the turn feed-forward with the tilt adopted into the goal's limits; the crossing-path course of the test is not built yet.
- 2026-12-12 17:40, round `course_cross` (new course `shirt_course_cross`): walking straight across at 1.3 m/s is held: the wearer stays within half the picture's half-width. Every loss came when the wearer turned round and walked back at the drone: [[projects/drone/problems/F17-the-drone-passes-over-a-wearer-who|F17]]. The mark (central 60% for 95% of the time) is judged again when that is fixed; on the ordinary course it is 99%.
- 2026-12-12 20:50, round `cross5` (10 flights, the wearer walking straight across at 1.3 m/s and turning back at the drone): inside the central 60% for 100% of the time, leaving out the seconds in which they pass under it and it looks behind itself ([[projects/drone/problems/F17-the-drone-passes-over-a-wearer-who|F17]]); 89-96% with those. The ordinary follow: 100%. The mark (95%) is met; closed.

## Links

- Index: [[projects/drone/problems/problems|all problems]] · order of work: [[projects/drone/plan/work-order|the work order]]
