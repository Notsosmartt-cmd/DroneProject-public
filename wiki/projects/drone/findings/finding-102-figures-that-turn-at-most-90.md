---
title: >-
  Finding 102: Figures that turn at most 90 degrees a second instead of 180 change nothing for the lock: the hover set passes 5 of 5 and nothing is called not target after a turn
category: projects
tags: [drone, finding, audit]
node: finding
id: 102
number: 102
status: recorded
when: 2026-12-10 07:54-08:08
sources:
  - "local: tools/audit/results/2026-12-10/chain_r015/"
created: 2026-12-10T13:09:12Z
updated: 2026-12-10T13:09:12Z
summary: >-
  Figures turning at most 90 deg/s: the hover set passes 5 of 5 as with 180 deg/s turns; no not-target answers after a turn. The slower turn is available as a world option (--turn-rate).
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 102: Figures that turn at most 90 degrees a second instead of 180 change nothing for the lock: the hover set passes 5 of 5 and nothing is called not target after a turn

*Measured in [[projects/drone/rounds/R019-figures-that-turn-at-most-90-degrees|round R019]], 2026-12-10 07:54-08:08.*

## What was found

World `scene_grass_trees_figures_mpfb_turn90` (`make_world.py --turn-rate 90`: a turn on the spot takes the angle at 90 deg/s, at least 1 s; both figures checked, highest 90 deg/s; the lap 64 s instead of 61 s), default stack, 5 runs of 125 s.

| World | Runs passed | Front / side: target | Back: can't tell / not target | Crossings kept | Back views held |
|---|---|---|---|---|---|
| turns at 90 deg/s | 5 of 5 | 97% / 100% | 98% / 0% | 48 of 49 | 20 of 20 |
| turns at 180 deg/s (R011) | 5 of 5 | 98% / 100% | 98% / 0% | 53 of 53 | 20 of 20 |

Finding 79's "not target" at 0.7-0.99 in the first frames after a turn came with the node's earlier crop; with the crop matched it is gone at either turn rate.

## Record

- Saved output: `tools/audit/results/2026-12-10/chain_r015/` (the queue's name for this round).

## Leads to

[[projects/drone/problems/S4-the-figures-turn-on-the-spot|S4]] (done).

## Links

- Index: [[projects/drone/findings/findings|all findings]]
