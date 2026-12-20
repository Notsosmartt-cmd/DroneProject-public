---
title: >-
  C12: Camera noise above the renders' range
category: projects
tags: [drone, problem, data-candidate]
node: problem
id: C12
area: data-candidate
status: waiting
lane: a data version
relationships:
  - target: "[[projects/drone/findings/finding-079-in-closed-loop-with-the-people]]"
    type: derived_from
track: software
blocked_by: "H5"
sources:
  - "local: docs/DATA_POOLS.md (candidate table, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-20T16:43:46Z
summary: >-
  Camera noise above the renders' range
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# C12: Camera noise above the renders' range

**Status:** waiting (waits on the camera) · **Area:** data candidate (fixed in the stills or the training recipe) · **Proposed for:** once the AI Camera's own noise is measured (it is on its way) · **Who:** software (an agent can close it); waits for H5

## Candidate

Camera noise above the renders' range

## Evidence

Found 2026-12-09 18:33. finding 79: noise added in the node at 6 levels of 255 (`sim_noise_sd`): side views "not target" 38% against 14% without, 38 drops in 5 runs against 16 in 10; at 3 levels back views 98% "not target" against 67%. The renders' noise (`camera_model.py`) is about 1-2 levels at mid-grey in daylight, up to about 5 in dim light

## Tested so far

not yet

## History

- Entered 2026-12-09 from the candidate table of `docs/DATA_POOLS.md` (state then: waits on the camera).
- 2026-12-12 11:40 ([[projects/drone/findings/finding-156-the-real-cameras-look-measured-and|finding 156]]): the real camera's noise is 0.6-2.2 levels, inside the renders' range, not above it.
- 2026-12-20, counted again on version 3.7 ([[projects/drone/findings/finding-274-the-waiting-data-candidates-counted-again|finding 274]]): kept: the highest third of noise 92% found against 94% for the lowest, 2 points, not clear.

## Links

- Index: [[projects/drone/problems/problems|all problems]] · the bundle it waits in: [[projects/drone/plan/data-version-3-5|data version 3.5]]
- Evidence: [[projects/drone/findings/finding-079-in-closed-loop-with-the-people|finding 79]]
