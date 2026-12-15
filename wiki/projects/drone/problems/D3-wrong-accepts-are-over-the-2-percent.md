---
title: >-
  D3: Wrong accepts are over the 2 percent limit
category: projects
tags: [drone, problem, data]
node: problem
id: D3
area: data
status: open
lane: a data version
track: software
blocked_by: ""
sources:
  - "local: docs/STAGED_PLAN.md (register, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-10T08:01:13Z
summary: >-
  Wrong accepts 7.1% (6.2% at 192 px) against the 2% limit
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# D3: Wrong accepts are over the 2 percent limit

**Status:** open (in version 3.5, agreed 2026-12-10) · **Area:** data · **Tested first in:** a data version · **Who:** software (an agent can close it); waits for D1

## Problem and evidence

Wrong accepts 7.1% (6.2% at 192 px) against the 2% limit

## Fix

D1's look-alikes and validation batch, then the operating point chosen at 2%

## Test and pass mark

2% or less on the test split over five seeds with targets found no lower

## History

- 2026-12-12 — [[projects/drone/findings/finding-173-a-validation-only-2-percent-cap|173]] applied a validation-only 2% cap to the five saved v3.5 checkpoints. Test false accepts remained above 2% on v3.2 for every seed and target recall fell. Leave the model threshold unchanged.

- Entered 2026-12-09 from the roadmap's register (state then: in D1).
- 2026-12-10: in version 3.5, agreed by the owner (version 3.5 with every row except row 6 (C10), and the torso-crop pool (C21)).

## Links

- Index: [[projects/drone/problems/problems|all problems]] · order of work: [[projects/drone/plan/work-order|the work order]]
