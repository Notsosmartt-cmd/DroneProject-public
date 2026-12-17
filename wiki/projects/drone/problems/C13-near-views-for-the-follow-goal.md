---
title: >-
  C13: Near views for the follow goal
category: projects
tags: [drone, problem, data-candidate]
node: problem
id: C13
area: data-candidate
status: open
lane: a data version
relationships:
  - target: "[[projects/drone/findings/finding-081-one-profile-for-the-camera-the]]"
    type: derived_from
track: software
blocked_by: ""
sources:
  - "local: docs/DATA_POOLS.md (candidate table, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-10T08:01:13Z
summary: >-
  Near views for the follow goal: the person 1.5-4 m from the camera, seen 15-50 degrees down, filling up to two thirds of the picture's height
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# C13: Near views for the follow goal

**Status:** open (in version 3.5, agreed 2026-12-10) · **Area:** data candidate (fixed in the stills or the training recipe) · **Proposed for:** next version · **Who:** software (an agent can close it); waits for D1

## Candidate

Near views for the follow goal: the person 1.5-4 m from the camera, seen 15-50 degrees down, filling up to two thirds of the picture's height

## Evidence

Found 2026-12-09 22:10. finding 81: the owner's goal is a follow 2 m behind at 2 m up (`sim/flight_profile.json`); the viewpoint grid starts at 4 m, so rungs r3 and r2 of the profile lie outside every still (`tools/flight_profile.py --check` reports the two gaps)

## Tested so far

not yet: a fifth distance band in `viewpoints.py`, and near clips in the second video test set (candidate 6)
- 2026-12-17 ([[projects/drone/findings/finding-225-more-stills-do-not-raise-the|finding 225]]): version 3.6's close stills raised the real-photo score (69.1% against 60.8% for the same number of plain stills), the small crops too (58% against 43% under 150 px). Row 5 of [[projects/drone/plan/data-version-3-7|data version 3.7 (proposed)]] adds 350 more; the follow's own view, close and from behind, is [[projects/drone/problems/C26-no-close-views-of-the-wearer-from|C26]].

## History

- Entered 2026-12-09 from the candidate table of `docs/DATA_POOLS.md` (state then: idea).
- 2026-12-10: in version 3.5, agreed by the owner (version 3.5 with every row except row 6 (C10), and the torso-crop pool (C21)).

## Links

- Index: [[projects/drone/problems/problems|all problems]] · the bundle it waits in: [[projects/drone/plan/data-version-3-5|data version 3.5]]
- Evidence: [[projects/drone/findings/finding-081-one-profile-for-the-camera-the|finding 81]]
