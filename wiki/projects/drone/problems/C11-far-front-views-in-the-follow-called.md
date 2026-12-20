---
title: >-
  C11: Far front views in the follow called not target
category: projects
tags: [drone, problem, data-candidate]
node: problem
id: C11
area: data-candidate
status: done
lane: a data version
relationships:
  - target: "[[projects/drone/findings/finding-071-distance-changes-how-well-side-views]]"
    type: derived_from
  - target: "[[projects/drone/findings/finding-079-in-closed-loop-with-the-people]]"
    type: derived_from
  - target: "[[projects/drone/findings/finding-080-the-simulated-drone-camera-is-not]]"
    type: derived_from
track: software
blocked_by: "D1"
sources:
  - "local: docs/DATA_POOLS.md (candidate table, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-20T16:43:47Z
summary: >-
  Far views in the follow: front views over 15 m called "not target"
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# C11: Far front views in the follow called not target

**Status:** waiting for the owner's review of data version 3.7 (D1); (waits on the synced runs) · **Area:** data candidate (fixed in the stills or the training recipe) · **Proposed for:** none until re-measured · **Who:** software (an agent can close it)

## Candidate

Far views in the follow: front views over 15 m called "not target"

## Evidence

Found 2026-12-09 18:08. finding 79: in the camera-model follow runs, over 15 m the classifier said "target" 51% and "not target" 39% of the time (21 s with the target in view, mostly front); the renders read far fronts 89-98% (finding 71), so it may be the Gazebo figure's look. Finding 80: those runs used PX4's 99.7-degree lens, so a person 15 m away was about 62 px tall, as at 27 m through the AI Camera

## Tested so far

not yet: fly the follow again with the profile camera (synced 2026-12-09) before anything else
- 2026-12-17 ([[projects/drone/findings/finding-227-real-misses-go-with-bright-cloth|finding 227]]): on the real photos the size of the wearer goes with misses (63 / 63 / 75% found by thirds); far views were not measured apart, the real photos have few (6% under 100 px).

## History

- Entered 2026-12-09 from the candidate table of `docs/DATA_POOLS.md` (state then: waits on the synced runs).
- 2026-12-10: the follow sets of R011 start near the person (under 6 m 98% of the time), so far fronts were not seen; far views remain the version 3.5 pilot's and the video test's to judge.
- 2026-12-17, 12:55: status waiting for the owner's review of data version 3.7 (D1): everything an agent can do on the stills there are is done (findings 224 to 235).
- 2026-12-20, counted again on version 3.7 ([[projects/drone/findings/finding-274-the-waiting-data-candidates-counted-again|finding 274]]): **closed:** front views over 15 m are found in 99% of 173 rendered test crops by version 3.7 (3.2: 94%).

## Links

- Index: [[projects/drone/problems/problems|all problems]] · the bundle it waits in: [[projects/drone/plan/data-version-3-5|data version 3.5]]
- Evidence: [[projects/drone/findings/finding-071-distance-changes-how-well-side-views|finding 71]], [[projects/drone/findings/finding-079-in-closed-loop-with-the-people|finding 79]], [[projects/drone/findings/finding-080-the-simulated-drone-camera-is-not|finding 80]]
