---
title: >-
  C10: A person crossing in front of the target in the crop
category: projects
tags: [drone, problem, data-candidate]
node: problem
id: C10
area: data-candidate
status: waiting
lane: a data version
relationships:
  - target: "[[projects/drone/findings/finding-079-in-closed-loop-with-the-people]]"
    type: derived_from
track: software
blocked_by: "a later data version (left out of 3.5 by the owner, 2026-12-10)"
sources:
  - "local: docs/DATA_POOLS.md (candidate table, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-10T08:01:13Z
summary: >-
  A person crossing in front of the target in the classifier's crop: a front view turns "not target"
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# C10: A person crossing in front of the target in the crop

**Status:** waiting (left out of version 3.5) · **Area:** data candidate (fixed in the stills or the training recipe) · **Proposed for:** next version · **Who:** software (an agent can close it); waits for D1

## Candidate

A person crossing in front of the target in the classifier's crop: a front view turns "not target"

## Evidence

Found 2026-12-09 17:48. finding 79: 30 of 111 crossings in eight phase 6 sets had a "not target" drop while the crosser's box overlapped the target's; in 11 the lock went to another track for under 1 s

## Tested so far

not yet: count the training crops with a second person over the target's box

## History

- Entered 2026-12-09 from the candidate table of `docs/DATA_POOLS.md` (state then: idea).
- 2026-12-10: left out of version 3.5 by the owner (row 6). The lock handles crossings under the per-second rule (0 of 42 dropped, round R010).

## Links

- Index: [[projects/drone/problems/problems|all problems]] · the bundle it waits in: [[projects/drone/plan/data-version-3-5|data version 3.5]]
- Evidence: [[projects/drone/findings/finding-079-in-closed-loop-with-the-people|finding 79]]
