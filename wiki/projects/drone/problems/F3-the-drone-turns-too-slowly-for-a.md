---
title: >-
  F3: The drone turns too slowly for a person walking across close in
category: projects
tags: [drone, problem, follow]
node: problem
id: F3
area: follow
status: open
lane: Gazebo
track: software
sources:
  - "local: docs/STAGED_PLAN.md (register, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-10T05:01:49Z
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

**Status:** open (not built) · **Area:** follow · **Tested first in:** Gazebo · **Who:** software (an agent can close it)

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

## Links

- Index: [[projects/drone/problems/problems|all problems]] · order of work: [[projects/drone/plan/work-order|the work order]]
