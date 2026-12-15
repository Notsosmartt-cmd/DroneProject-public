---
title: >-
  F8: The follow engages on a person 35 m away and loses them
category: projects
tags: [drone, problem, follow]
node: problem
id: F8
area: follow
status: done
lane: Gazebo
track: software
sources:
  - "local: tools/audit/results/2026-12-09/chain_r006/"
created: 2026-12-10T05:01:20Z
updated: 2026-12-12T22:44:47Z
summary: >-
  The follow test engages as soon as a lock exists, even with the person 35-38 m away; the range jumps at that distance and the run stops within 10 s.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# F8: The follow engages on a person 35 m away and loses them

**Status:** in progress (engage distance set) · **Who:** software (an agent can close it) · **Area:** follow · **Tested first in:** Gazebo

## Problem and evidence

The follow test engages as soon as the lock exists. When the person is 35-38 m away at that moment, the range estimate jumps from frame to frame (range source `jump` on 18-38% of frames), the lock is doubted and the run stops within 7-10 s. It ended 1 run of 2 in three sets ([[projects/drone/rounds/R006-braking-room-and-a-later-fade-second|R006]] at both speeds; R004 and R005 at the Pi's speed).

## Fix

Engage the follow only when the person is inside a set distance (for example 10 m); before that, turn to keep them in the picture without moving forward. In the test, a course that starts with the person near.

## Test and pass mark

The follow course, 10 starts: none lost in the first 15 s.

## History

- Opened from [[projects/drone/rounds/R006-braking-room-and-a-later-fade-second|R006]].
- 2026-12-10: round R018: `follow_engage_max_m = 10` in the goal's limits. Not exercised: the follow course starts near the person; a far-start course is the test still owed.
- 2026-12-12 17:40, round `course_far` (new course `shirt_course_far`: the wearer walks in from 35 m): 10 of 10 starts held past 15 s and to the end, GPS on and off, nearest 1.32 m over the ground. The mark is met; closed.

## Links

- Index: [[projects/drone/problems/problems|all problems]] · [[projects/drone/plan/work-order-software|the software work order]]
