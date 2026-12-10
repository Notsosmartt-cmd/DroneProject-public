---
title: >-
  C4: A floor on the person's size before a crop gets a firm label
category: projects
tags: [drone, problem, data-candidate]
node: problem
id: C4
area: data-candidate
status: dropped
lane: a data version
relationships:
  - target: "[[projects/drone/findings/finding-072-the-label-audits-flagged-crops-are]]"
    type: derived_from
  - target: "[[projects/drone/findings/finding-077-a-blanket-size-floor-on-firm]]"
    type: derived_from
  - target: "[[projects/drone/findings/finding-078-a-size-floor-for-side-views]]"
    type: derived_from
track: software
sources:
  - "local: docs/DATA_POOLS.md (candidate table, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-10T04:41:12Z
summary: >-
  A floor on the person's size in the frame before a crop gets a firm label
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# C4: A floor on the person's size before a crop gets a firm label

**Status:** dropped (closed: no gain) · **Area:** data candidate (fixed in the stills or the training recipe) · **Proposed for:** none · **Who:** software (an agent can close it)

## Candidate

A floor on the person's size in the frame before a crop gets a firm label

## Evidence

Found 2026-12-09 16:30. finding 72: 10% of crops under 80 px flagged against 4% at 200 px and more

## Tested so far

blanket floor (`cls_v3.2_a_size80`, finding 77): targets found at a matched 2% wrong 0.791 to 0.645, fronts given up; side views only on top of the back-view rule (`cls_v3.2_a_backs80_side80`, finding 78): level with the back-view rule alone (0.728 against 0.761, 0.705 against 0.664, 0.764 against 0.768)

## History

- Entered 2026-12-09 from the candidate table of `docs/DATA_POOLS.md` (state then: closed: no gain).

## Links

- Index: [[projects/drone/problems/problems|all problems]] · the bundle it waits in: [[projects/drone/plan/data-version-3-5|data version 3.5]]
- Evidence: [[projects/drone/findings/finding-072-the-label-audits-flagged-crops-are|finding 72]], [[projects/drone/findings/finding-077-a-blanket-size-floor-on-firm|finding 77]], [[projects/drone/findings/finding-078-a-size-floor-for-side-views|finding 78]]
