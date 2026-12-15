---
title: >-
  C3: A validation batch from runs of its own with every pilot and full batch
category: projects
tags: [drone, problem, data-candidate]
node: problem
id: C3
area: data-candidate
status: open
lane: a data version
relationships:
  - target: "[[projects/drone/findings/finding-069-version-3-3s-pilot-does-not-beat]]"
    type: derived_from
track: software
blocked_by: ""
sources:
  - "local: docs/DATA_POOLS.md (candidate table, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-10T08:01:13Z
summary: >-
  A validation batch from runs of its own with every pilot and full batch
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# C3: A validation batch from runs of its own with every pilot and full batch

**Status:** open (in version 3.5, agreed 2026-12-10) · **Area:** data candidate (fixed in the stills or the training recipe) · **Proposed for:** next version · **Who:** software (an agent can close it); waits for D1

## Candidate

A validation batch from runs of its own with every pilot and full batch

## Evidence

Found 2026-12-09 15:20. finding 69: thresholds picked on 25-48 validation targets decide most score differences

## Tested so far

the `val` size in `batch_sizes.py`

## History

- Entered 2026-12-09 from the candidate table of `docs/DATA_POOLS.md` (state then: ready).
- 2026-12-10: in version 3.5, agreed by the owner (version 3.5 with every row except row 6 (C10), and the torso-crop pool (C21)).

## Links

- Index: [[projects/drone/problems/problems|all problems]] · the bundle it waits in: [[projects/drone/plan/data-version-3-5|data version 3.5]]
- Evidence: [[projects/drone/findings/finding-069-version-3-3s-pilot-does-not-beat|finding 69]]
