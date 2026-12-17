---
title: >-
  C16: Targets in direct sun are called not target twice as often
category: projects
tags: [drone, problem, data-candidate]
node: problem
id: C16
area: data-candidate
status: open
lane: a data version
track: software
blocked_by: ""
sources:
  - "local: tools/audit/results/2026-12-10/slice_scores_v32_128.txt"
created: 2026-12-10T05:48:01Z
updated: 2026-12-10T08:01:13Z
summary: >-
  In direct sun 26% of target crops are called not target, against 12-13% in overcast and low sun.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# C16: Targets in direct sun are called not target twice as often

**Status:** open (in version 3.5, agreed 2026-12-10) · **Who:** software (an agent can close it); waits for D1 · **Area:** data candidate · **Proposed for:** the next version (proposed as an addition to 3.5)

## Candidate

More stills in direct sun with the hard shadows and bright patches it puts on the shirt, and a check of how the exposure treats a sunlit shirt.

## Evidence

Version 3.2's 128 px classifier, five seeds, test crops of version 3.2 and the version 3.3 pilot (`tools/audit/slice_scores.py`): targets in sun 65% target / 26% not target / 9% can't tell (73 crops); overcast 80 / 12 / 9% (146); low sun 79 / 13 / 8% (83). Dawn and dusk: 68 / 24 / 8% on 24 crops.

## Tested so far

Not yet. First look at a sheet of the sunlit target crops called not target, to see whether it is shadow, burnt-out white print or colour.

## History

- Opened 2026-12-10 from the review of the trained classifier's test answers and the simulation rounds (finding 85).
- 2026-12-10: in version 3.5, agreed by the owner (version 3.5 with every row except row 6 (C10), and the torso-crop pool (C21)).
- 2026-12-17 ([[projects/drone/findings/finding-227-real-misses-go-with-bright-cloth|finding 227]]): the real photos agree: the brightest third of the real cloth is found least. Into row 7 of [[projects/drone/plan/data-version-3-7|data version 3.7 (proposed)]].

## Links

- Index: [[projects/drone/problems/problems|all problems]] · the bundle it would join: [[projects/drone/plan/data-version-3-5|data version 3.5]]
