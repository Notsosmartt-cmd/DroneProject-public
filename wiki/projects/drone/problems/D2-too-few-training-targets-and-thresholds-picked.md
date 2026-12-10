---
title: >-
  D2: Too few training targets and thresholds picked on too few
category: projects
tags: [drone, problem, data]
node: problem
id: D2
area: data
status: waiting
lane: a data version
relationships:
  - target: "[[projects/drone/findings/finding-059-at-192-px-version-3-2-is]]"
    type: derived_from
  - target: "[[projects/drone/findings/finding-069-version-3-3s-pilot-does-not-beat]]"
    type: derived_from
track: software
blocked_by: "D1"
sources:
  - "local: docs/STAGED_PLAN.md (register, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-10T04:41:12Z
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

**Status:** waiting (in D1) · **Area:** data · **Tested first in:** a data version · **Who:** software (an agent can close it); waits for D1

## Problem and evidence

431 training targets against the spec's 20,000 or more; thresholds picked on 25-48 validation targets move the scores (findings 59, 69)

## Fix

Candidate 3 with every batch; the full and coverage sizes only after a winning pilot

## Test and pass mark

The threshold's spread over five seeds under 0.05

## History

- Entered 2026-12-09 from the roadmap's register (state then: in D1).

## Links

- Index: [[projects/drone/problems/problems|all problems]] · order of work: [[projects/drone/plan/work-order|the work order]]
- Evidence: [[projects/drone/findings/finding-059-at-192-px-version-3-2-is|finding 59]], [[projects/drone/findings/finding-069-version-3-3s-pilot-does-not-beat|finding 69]]
