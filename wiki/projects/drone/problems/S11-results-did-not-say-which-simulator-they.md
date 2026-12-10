---
title: >-
  S11: Results did not say which simulator they came from
category: projects
tags: [drone, problem, simulator]
node: problem
id: S11
area: simulator
status: done
lane: a written rule
track: software
sources:
  - "local: docs/STAGED_PLAN.md (register, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-10T04:41:12Z
summary: >-
  Nothing marked which simulator a result came from
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# S11: Results did not say which simulator they came from

**Status:** done (rule written 2026-12-09) · **Area:** simulator · **Tested first in:** a written rule · **Who:** software (an agent can close it)

## Problem and evidence

Nothing marked which simulator a result came from

## Fix

In the loop (step 13, station 1): a changed instrument is its own round and the baseline is flown again; every chain folder records the profile and the camera it flew with

## Test and pass mark

Every set's summary names its camera and rung

## History

- Entered 2026-12-09 from the roadmap's register (state then: rule written 2026-12-09).

## Links

- Index: [[projects/drone/problems/problems|all problems]] · order of work: [[projects/drone/plan/work-order|the work order]]
