---
title: >-
  L1: The lock drains on the target's plain back
category: projects
tags: [drone, problem, lock]
node: problem
id: L1
area: lock
status: done
lane: replay, then Gazebo
relationships:
  - target: "[[projects/drone/findings/finding-079-in-closed-loop-with-the-people]]"
    type: derived_from
track: software
sources:
  - "local: docs/STAGED_PLAN.md (register, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-10T09:52:04Z
summary: >-
  The lock drains on the target's plain back: a "can't tell" answer still counts its "not target" share at full strength, because "target" is near zero. Finding 79: all 11 drops under the per-second rule came in full view, 1.2-1.7 a second; under the per-frame rule the lock dropped
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# L1: The lock drains on the target's plain back

**Status:** done (the crop, R008; the rule, R011) · **Area:** lock · **Tested first in:** replay, then Gazebo · **Who:** software (an agent can close it)

## Problem and evidence

The lock drains on the target's plain back: a "can't tell" answer still counts its "not target" share at full strength, because "target" is near zero. Finding 79: all 11 drops under the per-second rule came in full view, 1.2-1.7 a second; under the per-frame rule the lock dropped within 0.5 s of the turn

**2026-12-10 ([[projects/drone/rounds/R008-the-node-cuts-the-classifiers-crop-as|R008]], [[projects/drone/rounds/R009-the-matched-crop-under-the-per-second|R009]], [[projects/drone/findings/finding-088-with-the-matched-crop-the-per|finding 88]]):** the "not target" share on the back came from the node's crop. With the crop matched the back reads "can't tell" 98% / "not target" 0%; under the per-second rule the lock held 95% of back-view time and no lock was dropped on a back view (9 of 11 back views held; the two lost were broken tracks, L10).

## Fix

An answer counts only when "can't tell" is not its top label, and "not target" only at 0.6 or more (a config key, default off until it passes)

## Test and pass mark

Replays of the saved Gazebo recordings and the video test first. Then the Gazebo sets: long back views held 90% or more, no wrong follow over 1 s in the look-alike and crossing sets, the video test's five marks over five seeds

## History

- Entered 2026-12-09 from the roadmap's register (state then: not built).
- 2026-12-10: the cause found and removed in round R008 (the crop), measured under the per-second rule in round R009. The fix written here (ignore "can't tell" answers' not-target share) is not built and may not be needed; decide after the follow sets and the video test replays.
- 2026-12-10: round R011: back views held 20 of 20 (hover) and 98% of the 2.5 m follow under the default rule; the fix written here is not needed.

## Links

- Index: [[projects/drone/problems/problems|all problems]] · order of work: [[projects/drone/plan/work-order|the work order]]
- Evidence: [[projects/drone/findings/finding-079-in-closed-loop-with-the-people|finding 79]]
