---
title: >-
  C1: Head kept level under motion-capture poses
category: projects
tags: [drone, problem, data-candidate]
node: problem
id: C1
area: data-candidate
status: open
lane: a data version
relationships:
  - target: "[[projects/drone/findings/finding-066-every-motion-capture-posed-person-has]]"
    type: derived_from
track: software
blocked_by: ""
sources:
  - "local: docs/DATA_POOLS.md (candidate table, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-10T08:01:13Z
summary: >-
  Head kept level under motion-capture poses
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# C1: Head kept level under motion-capture poses

**Status:** open (in version 3.5, agreed 2026-12-10) · **Area:** data candidate (fixed in the stills or the training recipe) · **Proposed for:** next version · **Who:** software (an agent can close it); waits for D1

## Candidate

Head kept level under motion-capture poses

## Evidence

Found 2026-12-09 13:15. audit finding 66: heads tipped back 18-25 degrees

## Tested so far

code behind `people.HEAD_LEVEL` (`env_render.py --v34`); measured 5-9 degrees; three-still smoke render

## History

- Entered 2026-12-09 from the candidate table of `docs/DATA_POOLS.md` (state then: ready behind a switch).
- 2026-12-10: in version 3.5, agreed by the owner (version 3.5 with every row except row 6 (C10), and the torso-crop pool (C21)).

## Links

- Index: [[projects/drone/problems/problems|all problems]] · the bundle it waits in: [[projects/drone/plan/data-version-3-5|data version 3.5]]
- Evidence: [[projects/drone/findings/finding-066-every-motion-capture-posed-person-has|finding 66]]
