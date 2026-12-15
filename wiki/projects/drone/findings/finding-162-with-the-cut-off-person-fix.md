---
title: >-
  Finding 162: With the cut-off-person fix every follow lasted
category: projects
tags: [drone, finding, audit]
node: finding
id: 162
number: 162
status: recorded
sources:
  - "conversation"
created: 2026-12-12T19:59:13Z
updated: 2026-12-12T19:59:13Z
summary: >-
  With the cut-off-person fix every follow lasted
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-12
---

# Finding 162: With the cut-off-person fix every follow lasted

*2026-12-12 11:45-14:58, rounds `cutreg2` and `pi_turn2`. The node with two corrections: `tracker_cut_regain` (a person cut off by the picture's edge keeps their number, judged by the whole height and a matching width) and no turn toward somebody whose lock was given up. Problem F15.*

## What was measured

| Set | Before | With both |
|---|---|---|
| The follow with the older upright camera, 100 s | 8 of 10 (`cutreg`, without the second correction) | 10 of 10 ran to the end; nearest 0.67-0.94 m; 77-80% in band; 2 switches of track |
| The crossing with a look-alike in a similar print | 4 of 5 | 4 of 5 |
| The mounted camera (22 degrees, turned upright) at the Pi's own speed, 2.0 m up, 2.5 m behind | 4 of 4 with GPS (`pi_turn`, without `tracker_cut_regain`) | 3 of 3 with GPS, 3 of 3 without; nearest 1.06 m; 66% and 63% in band |

## What this does not show

- The look-alike loss is not touched: the drone followed the wrong person in that run ([[projects/drone/problems/L13-a-walk-in-takeover-during-the-print|L13]]).
- The older-camera set still fails its own pass mark (90% in band, never under its floor), as before; it was flown to see whether follows are lost.
- With the mounted camera the correction changed nothing that can be seen in 3 flights each.

## Record

- WSL `~/node_logs/chain_20261210_cutreg2`; `sim/flights/places/pi_turn2/`, `tools/audit/results/follow_places/pi_turn2.csv`.

## Leads to

Adopted in `node/config/sim.conf` and `bench.conf` (`tracker_cut_regain = true`). [[projects/drone/problems/F15-the-drone-hovers-when-the-wearer-walks|F15]].
