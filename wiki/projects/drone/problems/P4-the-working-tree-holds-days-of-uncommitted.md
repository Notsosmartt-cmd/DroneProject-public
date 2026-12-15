---
title: >-
  P4: The working tree holds days of uncommitted work
category: projects
tags: [drone, problem, records]
node: problem
id: P4
area: records
status: done
lane: a written rule
track: software
blocked_by: ""
sources:
  - "local: docs/STAGED_PLAN.md (register, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-10T07:01:15Z
summary: >-
  The working tree holds several days of uncommitted work
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# P4: The working tree holds days of uncommitted work

**Status:** done (committed 2026-12-10) · **Area:** records · **Tested first in:** a written rule · **Who:** software (an agent can close it); waits for the owner asking for a commit

## Problem and evidence

The working tree holds several days of uncommitted work

## Fix

A commit when the owner asks

## Test and pass mark

`git status` clean after it

## History

- Entered 2026-12-09 from the roadmap's register (state then: the owner's call).
- 2026-12-10 02:05: the owner asked for a commit. Commit `15647ac` on branch `gazebo-sim`: 682 files, the whole working tree. Left out and now ignored: `*.pt` weights fetched by the training tools and PDFs at the top of the repo (a downloaded thesis). Checked before it: no boundary coordinates, keys or site worlds among the files. `git status` was clean after it. Work after that commit (round R010 on) is uncommitted until the owner asks again.

## Links

- Index: [[projects/drone/problems/problems|all problems]] · order of work: [[projects/drone/plan/work-order|the work order]]
