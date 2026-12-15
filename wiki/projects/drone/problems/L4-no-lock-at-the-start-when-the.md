---
title: >-
  L4: No lock at the start when the person's back is turned
category: projects
tags: [drone, problem, lock]
node: problem
id: L4
area: lock
status: done
lane: Gazebo
relationships:
  - target: "[[projects/drone/findings/finding-079-in-closed-loop-with-the-people]]"
    type: derived_from
track: software
sources:
  - "local: docs/STAGED_PLAN.md (register, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-12T22:44:47Z
summary: >-
  No lock at the start when the person has their back to the drone (follow sets, finding 79)
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# L4: No lock at the start when the person's back is turned

**Status:** open (not built (the course starts back-on)) · **Area:** lock · **Tested first in:** Gazebo · **Who:** software (an agent can close it)

## Problem and evidence

No lock at the start when the person has their back to the drone (follow sets, finding 79)

## Fix

Procedure first: Offboard is switched on with the wearer facing the drone. Later L6

## Test and pass mark

The follow course started with the target facing the drone: locked within 3 s in every run

## History

- Entered 2026-12-09 from the roadmap's register (state then: not built (the course starts back-on)).
- 2026-12-11: video test set 2 shows the case at the goal distance: starting 2.5 m behind, the flying classifier made no lock in five of seven clips, answering "can't tell" on 92-100% of the target's frames (finding 116; scored with the older lock rule and no torso classifier, D10).
- 2026-12-11: with the node's own pipeline the lock is made from 2.5 m behind in every clip of video test set 2 (finding 117); the torso classifier is what makes it.
- 2026-12-12 17:40, round `course_face` (new course `shirt_course_face`: 4 m ahead, facing the drone): 6 of 6 locked during the climb, about 1 s before the whole person was in the picture; held to the end. The mark is met; closed.

## Links

- Index: [[projects/drone/problems/problems|all problems]] · order of work: [[projects/drone/plan/work-order|the work order]]
- Evidence: [[projects/drone/findings/finding-079-in-closed-loop-with-the-people|finding 79]]
