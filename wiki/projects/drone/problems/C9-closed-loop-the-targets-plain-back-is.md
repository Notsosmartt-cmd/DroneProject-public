---
title: >-
  C9: Closed loop: the target's plain back is called not target
category: projects
tags: [drone, problem, data-candidate]
node: problem
id: C9
area: data-candidate
status: done
lane: a data version
relationships:
  - target: "[[projects/drone/findings/finding-079-in-closed-loop-with-the-people]]"
    type: derived_from
track: software
sources:
  - "local: docs/DATA_POOLS.md (candidate table, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-10T06:06:33Z
summary: >-
  Closed loop: the target's plain back called "not target" (the label rule says "can't tell"), so the lock drops at the first back view
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# C9: Closed loop: the target's plain back is called not target

**Status:** done (the cause was the node's crop, not the stills) · **Area:** data candidate (fixed in the stills or the training recipe) · **Proposed for:** next version, through candidates 2 and 5 · **Who:** software (an agent can close it)

## Candidate

Closed loop: the target's plain back called "not target" (the label rule says "can't tell"), so the lock drops at the first back view

## Evidence

Found 2026-12-09 17:48. finding 79: Gazebo, MPFB shirt wearer, 128 px classifier (version 3.2 `a`, seed 1), node's per-frame rule: "not target" on 62-85% of back-view time and "target" never; all 50 phase 6 runs in five sets stopped 9-21 s after Offboard at the first back view, the 10 follow runs at the first walk-away

**2026-12-10 ([[projects/drone/rounds/R008-the-node-cuts-the-classifiers-crop-as|R008]], [[projects/drone/findings/finding-086-the-node-cut-the-classifiers-crop|finding 86]]):** with the node cutting the crop as training does, the target's back reads "can't tell" on 99% of frames and "not target" on none, as the label rule intends.

## Tested so far

the closed-loop baseline (finding 79); the back-view label rule (candidate 2) not yet run in Gazebo

## History

- Entered 2026-12-09 from the candidate table of `docs/DATA_POOLS.md` (state then: evidence for 2 and 5).
- 2026-12-10: closed. The "not target" answers on the back came from the node's crop (problem D5), not from the stills; no data change is needed for it. What a back view needs to be confirmed is candidates C2 and C21.

## Links

- Index: [[projects/drone/problems/problems|all problems]] · the bundle it waits in: [[projects/drone/plan/data-version-3-5|data version 3.5]]
- Evidence: [[projects/drone/findings/finding-079-in-closed-loop-with-the-people|finding 79]]
