---
title: >-
  Finding 98: In the textured Grass and trees copy the shirt classifier reads the people as in the plain-shape copy, and the default stack passes every hover run
category: projects
tags: [drone, finding, audit]
node: finding
id: 98
number: 98
status: recorded
when: 2026-12-10 06:11-06:25
sources:
  - "local: tools/audit/results/2026-12-10/chain_r016/"
created: 2026-12-10T11:27:11Z
updated: 2026-12-10T11:27:11Z
summary: >-
  Textured Grass and trees copy: 5 of 5 hover runs, front 98% target, side 100%, back 97% can't tell, as in the plain-shape copy; the background does not change the classifier.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 98: In the textured Grass and trees copy the shirt classifier reads the people as in the plain-shape copy, and the default stack passes every hover run

*Measured in [[projects/drone/rounds/R015-the-classifier-set-in-the-textured-world|round R015]], 2026-12-10 06:11-06:25.*

## What was found

`scene_grass_trees_figures_textured_mpfb` (ground and bark from the scene's own textures, `make_world.py --look textured`), the people ported from the renders, default lock rule, 5 runs of 125 s.

| World | Runs passed | Front: target | Side: target | Back: can't tell / not target | Crossings kept | Back views held |
|---|---|---|---|---|---|---|
| textured | 5 of 5 | 98% | 100% | 97% / 0% | 54 of 55 | 20 of 20 |
| plain shapes (R011) | 5 of 5 | 98% | 100% | 98% / 0% | 53 of 53 | 20 of 20 |

The textured background changes nothing measurable in the classifier's answers or the lock. The dark trunks of Pine Ridge changed the back answer in finding 79, but that was with the node's earlier crop (finding 86).

## Record

- Saved output: `tools/audit/results/2026-12-10/chain_r016/` (the queue's name for this round).
- Limits: one textured world, 5 runs.

## Leads to

[[projects/drone/problems/S3-the-classifier-sets-fly-in-plain-shape|S3]] (done).

## Links

- Index: [[projects/drone/findings/findings|all findings]]
