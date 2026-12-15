---
title: >-
  C2: Back views need 80 px of readable print for a firm label
category: projects
tags: [drone, problem, data-candidate]
node: problem
id: C2
area: data-candidate
status: open
lane: a data version
relationships:
  - target: "[[projects/drone/findings/finding-070-from-behind-the-label-rule-calls]]"
    type: derived_from
track: software
blocked_by: ""
sources:
  - "local: docs/DATA_POOLS.md (candidate table, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-10T08:01:13Z
summary: >-
  Back views need 80 px of readable print for a firm label (back_min_print_128, from 120 degrees)
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# C2: Back views need 80 px of readable print for a firm label

**Status:** open (in version 3.5, agreed 2026-12-10) · **Area:** data candidate (fixed in the stills or the training recipe) · **Proposed for:** next version · **Who:** software (an agent can close it); waits for D1

## Candidate

Back views need 80 px of readable print for a firm label (`back_min_print_128`, from 120 degrees)

## Evidence

Found 2026-12-09 16:20. finding 70

## Tested so far

relabel recipe `cls_v3.2_a_backs80` on version 3.2: target backs called "not target" 19 to 12; worst back-view lock share 0-41% to 47-83% on the video test

## History

- Entered 2026-12-09 from the candidate table of `docs/DATA_POOLS.md` (state then: ready (label rule key)).
- 2026-12-10: in version 3.5, agreed by the owner (version 3.5 with every row except row 6 (C10), and the torso-crop pool (C21)).

## Links

- Index: [[projects/drone/problems/problems|all problems]] · the bundle it waits in: [[projects/drone/plan/data-version-3-5|data version 3.5]]
- Evidence: [[projects/drone/findings/finding-070-from-behind-the-label-rule-calls|finding 70]]
