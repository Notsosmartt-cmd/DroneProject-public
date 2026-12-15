---
title: >-
  L2: After a drop the evidence keeps sinking
category: projects
tags: [drone, problem, lock]
node: problem
id: L2
area: lock
status: dropped
lane: replay
relationships:
  - target: "[[projects/drone/findings/finding-079-in-closed-loop-with-the-people]]"
    type: derived_from
track: software
sources:
  - "local: docs/STAGED_PLAN.md (register, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-10T18:09:18Z
summary: >-
  After a drop the evidence keeps sinking (to -10 to -12), so the lock comes back 1.5-2.1 s after the person turns (finding 79)
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# L2: After a drop the evidence keeps sinking

**Status:** open (not built) · **Area:** lock · **Tested first in:** replay · **Who:** software (an agent can close it)

## Problem and evidence

After a drop the evidence keeps sinking (to -10 to -12), so the lock comes back 1.5-2.1 s after the person turns (finding 79)

## Fix

Keep a dropped track's evidence at the drop level

## Test and pass mark

In the replays: locked again within 1 s of the first side or front view

## History

- Entered 2026-12-09 from the roadmap's register (state then: not built).
- 2026-12-10 08:25-08:39 (round `r013b`, `tools/audit/results/2026-12-10/chain_r013b/`): the adopted rule plus `evidence_drop_floor=true`, hover 5 of 5, 53 of 55 crossings kept, no wrong stretch over 1.5 s, the same as the rule without it (R011). No "not target" drop happened in the set, so the floor never acted. Under the per-second rule (cap 20, drop at -6) drops have become rare, so this problem no longer limits a run; the option stays in the node, off by default. Dropped 2026-12-10 ([[projects/drone/findings/finding-100-holding-the-dropped-track-after-a|finding 100]]).

## Links

- Index: [[projects/drone/problems/problems|all problems]] · order of work: [[projects/drone/plan/work-order|the work order]]
- Evidence: [[projects/drone/findings/finding-079-in-closed-loop-with-the-people|finding 79]]
