---
title: >-
  D7: Version 3.4's folder holds stills of a generator on hold
category: projects
tags: [drone, problem, data]
node: problem
id: D7
area: data
status: done
lane: a written rule
track: software
sources:
  - "local: docs/STAGED_PLAN.md (register, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-10T08:26:30Z
summary: >-
  Version 3.4's folder holds 179 stills of a generator on hold
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# D7: Version 3.4's folder holds stills of a generator on hold

**Status:** done · **Area:** data · **Tested first in:** a written rule · **Who:** software (an agent can close it)

## Problem and evidence

Version 3.4's folder holds 179 stills of a generator on hold

## Fix

Its two changes ride in D1; the folder stays as a record and is never trained from

## Test and pass mark

`pools.py` refuses it in any role

## History

- Entered 2026-12-09 from the roadmap's register (state then: to mark in `data_pools.json` with D1).
- 2026-12-10: closed. `data_pools.json` marks v3.4 deprecated; `pools.py build` refuses it in any role (checked). Its level head and back-view rule ride in version 3.5.

## Links

- Index: [[projects/drone/problems/problems|all problems]] · order of work: [[projects/drone/plan/work-order|the work order]]
