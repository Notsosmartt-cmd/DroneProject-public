---
title: >-
  L9: The tracker swaps two people's track numbers at a close crossing
category: projects
tags: [drone, problem, lock]
node: problem
id: L9
area: lock
status: open
lane: replay, then Gazebo
relationships:
  - target: "[[projects/drone/findings/finding-081-one-profile-for-the-camera-the]]"
    type: derived_from
track: software
sources:
  - "local: docs/STAGED_PLAN.md (register, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-10T06:06:33Z
summary: >-
  At a close crossing the tracker swaps the two people's track numbers: the lock's track moves onto the crosser and is dropped, and the target's track carries the crosser's evidence (-8), which a back view cannot lift within the 3 s limit. Finding 81: it ended a 4 m follow run at t
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# L9: The tracker swaps two people's track numbers at a close crossing

**Status:** open (the check exists, off by default) · **Area:** lock · **Tested first in:** replay, then Gazebo · **Who:** software (an agent can close it)

## Problem and evidence

At a close crossing the tracker swaps the two people's track numbers: the lock's track moves onto the crosser and is dropped, and the target's track carries the crosser's evidence (-8), which a back view cannot lift within the 3 s limit. Finding 81: it ended a 4 m follow run at the same place in both tries (the crosser passing 4.7-6 m from the camera, between the drone and the target)

**2026-12-10 ([[projects/drone/rounds/R009-the-matched-crop-under-the-per-second|R009]], [[projects/drone/findings/finding-088-with-the-matched-crop-the-per|finding 88]]):** hover and turn under the per-second rule: a swap at a close crossing 7 s into a run put the lock's track on the second person; the rule took 3.5 s to drop it and the drone turned after them: a wrong follow of 4.0 s, and the target left the picture.

## Fix

The crossing check that exists (`crossing_doubt`: both tracks back to the doubt level when the boxes part) with L2 and L3; then the tracker itself: keep each person's colours through an overlap and use them in the match

## Test and pass mark

The follow course's crossing at every rung, 5 runs each: no run ended by the crossing; no wrong follow over 1 s

## History

- [[projects/drone/rounds/R004-close-follow-at-2-5-m-behind-and|R004]]: it ended one more run, at 2.5 m behind (23 s in, at the crossing).
- Entered 2026-12-09 from the roadmap's register (state then: the check exists, off by default).
- 2026-12-10: seen again in round R009, where it gave the one wrong follow over 1 s.

## Links

- Index: [[projects/drone/problems/problems|all problems]] · order of work: [[projects/drone/plan/work-order|the work order]]
- Evidence: [[projects/drone/findings/finding-081-one-profile-for-the-camera-the|finding 81]]
