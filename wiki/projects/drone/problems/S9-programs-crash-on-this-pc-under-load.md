---
title: >-
  S9: Programs crash on this PC under load
category: projects
tags: [drone, problem, simulator]
node: problem
id: S9
area: simulator
status: open
lane: bench or field
track: hardware
sources:
  - "local: docs/STAGED_PLAN.md (register, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-10T04:41:12Z
summary: >-
  Programs crash on this PC under load: WSL's Python while building the Pine Ridge world (twice) and while scoring one set; whole-PC stops on 2026-12-04 and 2026-12-05 (three mixed memory modules run above their standard speed)
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# S9: Programs crash on this PC under load

**Status:** open (open) · **Area:** simulator · **Tested first in:** bench or field · **Who:** hardware (needs the owner's hands)

## Problem and evidence

Programs crash on this PC under load: WSL's Python while building the Pine Ridge world (twice) and while scoring one set; whole-PC stops on 2026-12-04 and 2026-12-05 (three mixed memory modules run above their standard speed)

## Fix

A boot-time memory test; run the memory at its standard speed. Until then: build that world with Windows Python, and a set whose scoring crashes is scored again

## Test and pass mark

A test pass and a week of renders and sets without a crash

## History

- Entered 2026-12-09 from the roadmap's register (state then: open).

## Links

- Index: [[projects/drone/problems/problems|all problems]] · order of work: [[projects/drone/plan/work-order|the work order]]
