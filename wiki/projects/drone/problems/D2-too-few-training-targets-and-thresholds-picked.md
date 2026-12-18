---
title: >-
  D2: Too few training targets and thresholds picked on too few
category: projects
tags: [drone, problem, data]
node: problem
id: D2
area: data
status: done
lane: a data version
relationships:
  - target: "[[projects/drone/findings/finding-059-at-192-px-version-3-2-is]]"
    type: derived_from
  - target: "[[projects/drone/findings/finding-069-version-3-3s-pilot-does-not-beat]]"
    type: derived_from
track: software
blocked_by: ""
sources:
  - "local: docs/STAGED_PLAN.md (register, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-18T08:04:55Z
summary: >-
  431 training targets against the spec's 20,000 or more; thresholds picked on 25-48 validation targets move the scores (findings 59, 69)
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# D2: Too few training targets and thresholds picked on too few

**Status:** answered with data version 3.7, approved 2026-12-18; (in version 3.5, agreed 2026-12-10) · **Area:** data · **Tested first in:** a data version · **Who:** software (an agent can close it); waits for D1

## Problem and evidence

431 training targets against the spec's 20,000 or more; thresholds picked on 25-48 validation targets move the scores (findings 59, 69)

## Fix

Candidate 3 with every batch; the full and coverage sizes only after a winning pilot

## Test and pass mark

The threshold's spread over five seeds under 0.05

## History

- 2026-12-12 — [[projects/drone/findings/finding-173-a-validation-only-2-percent-cap|173]] used the actual separate 155-target val1 batch and measured threshold sensitivity across scenes and seeds. The tested false-accept cap still failed the stability goal.

- Entered 2026-12-09 from the roadmap's register (state then: in D1).
- 2026-12-10: in version 3.5, agreed by the owner (version 3.5 with every row except row 6 (C10), and the torso-crop pool (C21)).
- 2026-12-17: row A3 of [[projects/drone/plan/data-version-3-7|data version 3.7 (proposed)]], written at the owner's request; not approved yet.
- 2026-12-17, 12:55: status waiting for the owner's review of data version 3.7 (D1): everything an agent can do on the stills there are is done (findings 224 to 235).
- 2026-12-18, 03:04: the owner approved data version 3.7 ("Approve version 3.7"); averaged models are what is scored (its plan, "For the owner", 7); the new tests hold at least 150 targets a job.

## Links

- Index: [[projects/drone/problems/problems|all problems]] · order of work: [[projects/drone/plan/work-order|the work order]]
- Evidence: [[projects/drone/findings/finding-059-at-192-px-version-3-2-is|finding 59]], [[projects/drone/findings/finding-069-version-3-3s-pilot-does-not-beat|finding 69]]
- 2026-12-17 ([[projects/drone/findings/finding-224-why-version-3-6-loses-on-the|finding 224]]): the cut-off taken from rendered validation crops does not carry over to real pictures once half of them come from the trained version's own generator: 0.11 to 0.17 with version 3.6 against 0.53 to 0.95, and 7.0% of real strangers above it against 0.9%. A cut-off wants validation crops the model was not made from (an older version's, or the fixed tests' share), and a look at the real crops beside it.
