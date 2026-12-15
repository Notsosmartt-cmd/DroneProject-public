---
title: >-
  C18: In snow other people are accepted as the target more often
category: projects
tags: [drone, problem, data-candidate]
node: problem
id: C18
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
  In snow 6.9% of not-target crops are called target, against 0.4-2.0% in every other weather.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# C18: In snow other people are accepted as the target more often

**Status:** open (in version 3.5, agreed 2026-12-10) · **Who:** software (an agent can close it); waits for D1 · **Area:** data candidate · **Proposed for:** the next version (proposed as an addition to 3.5)

## Candidate

More not-target people in snow, and a look at whether falling flakes over a plain blue top read as the white print.

## Evidence

The same scores by weather, not-target crops called target: snow 6.9% (70 crops); clear 1.9% (520); high sun 2.0%; fog 1.7%; haze 1.6%; rain 1.0%; dawn and dusk 0.4%.

## Tested so far

Not yet. A sheet of the wrongly accepted snow crops first.

## History

- Opened 2026-12-10 from the review of the trained classifier's test answers and the simulation rounds (finding 85).
- 2026-12-10: in version 3.5, agreed by the owner (version 3.5 with every row except row 6 (C10), and the torso-crop pool (C21)).

## Links

- Index: [[projects/drone/problems/problems|all problems]] · the bundle it would join: [[projects/drone/plan/data-version-3-5|data version 3.5]]
