---
title: >-
  L6: From straight behind the classifier cannot confirm the target
category: projects
tags: [drone, problem, lock]
node: problem
id: L6
area: lock
status: waiting
lane: Gazebo
relationships:
  - target: "[[projects/drone/findings/finding-080-the-simulated-drone-camera-is-not]]"
    type: derived_from
track: software
blocked_by: "the owner's go on following from the side"
sources:
  - "local: docs/STAGED_PLAN.md (register, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-10T04:41:12Z
summary: >-
  From straight behind the classifier cannot confirm the target: "target" 9% at 150-180 degrees, 39% at 120-150, 72% at 90-120 (rendered crops, finding 80). A drift of 2-3 m at 9 m changes the view by 13-19 degrees, which is not enough
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# L6: From straight behind the classifier cannot confirm the target

**Status:** waiting (waits on the owner (candidate 8) and on S2) · **Area:** lock · **Tested first in:** Gazebo · **Who:** software (an agent can close it); waits for the owner's go on following from the side

## Problem and evidence

From straight behind the classifier cannot confirm the target: "target" 9% at 150-180 degrees, 39% at 120-150, 72% at 90-120 (rendered crops, finding 80). A drift of 2-3 m at 9 m changes the view by 13-19 degrees, which is not enough

## Fix

Follow from about 45 degrees to one side, or swing to the side when no "target" answer has come for some seconds (candidate 8). Needs the person's walking direction, which the node already fits

## Test and pass mark

After S2. Gazebo follow with a bearing offset: share of time with a "target" answer, lock held, the rung's floor kept

## History

- Entered 2026-12-09 from the roadmap's register (state then: waits on the owner (candidate 8) and on S2).

## Links

- Index: [[projects/drone/problems/problems|all problems]] · order of work: [[projects/drone/plan/work-order|the work order]]
- Evidence: [[projects/drone/findings/finding-080-the-simulated-drone-camera-is-not|finding 80]]
