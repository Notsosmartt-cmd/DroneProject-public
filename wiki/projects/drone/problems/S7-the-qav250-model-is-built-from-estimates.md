---
title: >-
  S7: The QAV250 model is built from estimates
category: projects
tags: [drone, problem, simulator]
node: problem
id: S7
area: simulator
status: waiting
lane: bench or field, then Gazebo
track: software
blocked_by: "H2"
sources:
  - "local: docs/STAGED_PLAN.md (register, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-10T04:41:12Z
summary: >-
  The QAV250 model is built from estimates (0.73 kg, hover 0.598); the chain flies the x500 (2 kg, 500 mm)
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# S7: The QAV250 model is built from estimates

**Status:** waiting (waits on the drone) · **Area:** simulator · **Tested first in:** bench or field, then Gazebo · **Who:** software (an agent can close it); waits for H2

## Problem and evidence

The QAV250 model is built from estimates (0.73 kg, hover 0.598); the chain flies the x500 (2 kg, 500 mm)

## Fix

Weigh the drone, log the first hover throttle, refit the model; then make it the chain's drone

## Test and pass mark

Simulated hover throttle within 5% of the logged one

## History

- Entered 2026-12-09 from the roadmap's register (state then: waits on the drone).

## Links

- Index: [[projects/drone/problems/problems|all problems]] · order of work: [[projects/drone/plan/work-order|the work order]]
