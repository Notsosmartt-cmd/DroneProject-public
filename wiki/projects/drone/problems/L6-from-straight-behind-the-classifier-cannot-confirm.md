---
title: >-
  L6: From straight behind the classifier cannot confirm the target
category: projects
tags: [drone, problem, lock]
node: problem
id: L6
area: lock
status: dropped
lane: Gazebo
relationships:
  - target: "[[projects/drone/findings/finding-080-the-simulated-drone-camera-is-not]]"
    type: derived_from
track: software
blocked_by: ""
sources:
  - "local: docs/STAGED_PLAN.md (register, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-15T21:49:44Z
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

**Status:** dropped (the owner, 2026-12-15) · **Area:** lock · **Tested first in:** Gazebo · **Who:** software (an agent can close it)

## Problem and evidence

From straight behind the classifier cannot confirm the target: "target" 9% at 150-180 degrees, 39% at 120-150, 72% at 90-120 (rendered crops, finding 80). A drift of 2-3 m at 9 m changes the view by 13-19 degrees, which is not enough

## Fix

Follow from about 45 degrees to one side, or swing to the side when no "target" answer has come for some seconds (candidate 8). Needs the person's walking direction, which the node already fits

## Test and pass mark

After S2. Gazebo follow with a bearing offset: share of time with a "target" answer, lock held, the rung's floor kept

## History

- Entered 2026-12-09 from the roadmap's register (state then: waits on the owner (candidate 8) and on S2).
- 2026-12-15: the reason for this has weakened. The per-second lock rule keeps the lock from behind on "can't tell" answers ([[projects/drone/findings/finding-110-the-lock-needs-no-target-answer|finding 110]]), and with the torso classifier the node locks on the wearer in 86-98% of frames at 2.5 m behind, the back-hold clip included ([[projects/drone/findings/finding-117-with-the-nodes-own-pipeline-the|finding 117]]). The fixed camera does not rule it out, since the whole drone can turn its nose to the wearer. Recommended to the owner: drop it with [[projects/drone/problems/C8-viewpoints-from-a-confirm-manoeuvre-to-the|C8]], and open it again only if the lock fails from behind in flight.
- 2026-12-15: dropped by the owner ("drop following from the side"). The lock holds from behind without it (findings 110 and 117, in simulation). Open it again only if the lock fails from behind in real flight.

## Links

- Index: [[projects/drone/problems/problems|all problems]] · order of work: [[projects/drone/plan/work-order|the work order]]
- Evidence: [[projects/drone/findings/finding-080-the-simulated-drone-camera-is-not|finding 80]]
