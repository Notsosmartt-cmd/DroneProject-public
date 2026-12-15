---
title: >-
  C8: Viewpoints from a confirm manoeuvre to the side or front
category: projects
tags: [drone, problem, data-candidate]
node: problem
id: C8
area: data-candidate
status: dropped
lane: a data version
relationships:
  - target: "[[projects/drone/findings/finding-071-distance-changes-how-well-side-views]]"
    type: derived_from
track: software
blocked_by: ""
sources:
  - "local: docs/DATA_POOLS.md (candidate table, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-15T21:49:44Z
summary: >-
  Viewpoints from a confirm manoeuvre (to the side or front at the follow distance)
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# C8: Viewpoints from a confirm manoeuvre to the side or front

**Status:** dropped (the owner, 2026-12-15) · **Area:** data candidate (fixed in the stills or the training recipe) · **Proposed for:** when the roadmap takes up a confirm manoeuvre · **Who:** software (an agent can close it)

## Candidate

Viewpoints from a confirm manoeuvre (to the side or front at the follow distance)

## Evidence

Found 2026-12-09 16:15. finding 71: back views read 18-22% at any distance, side views 97% at 4-8 m

## Tested so far

not yet

## History

- Entered 2026-12-09 from the candidate table of `docs/DATA_POOLS.md` (state then: waits on the owner).
- 2026-12-15: dropped by the owner ("drop following from the side"). The lock holds from behind without it (findings 110 and 117, in simulation). Open it again only if the lock fails from behind in real flight.

## Links

- Index: [[projects/drone/problems/problems|all problems]] · the bundle it waits in: [[projects/drone/plan/data-version-3-5|data version 3.5]]
- Evidence: [[projects/drone/findings/finding-071-distance-changes-how-well-side-views|finding 71]]
