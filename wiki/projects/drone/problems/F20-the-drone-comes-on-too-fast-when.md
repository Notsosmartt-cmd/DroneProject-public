---
title: >-
  F20: The drone comes on too fast when the wearer stops, and climbs away
category: projects
tags: [drone, problem, follow]
node: problem
id: F20
area: follow
status: in-progress
track: software
found_in: F18
sources:
  - "conversation"
created: 2026-12-17T01:44:03Z
updated: 2026-12-17T01:44:03Z
summary: >-
  The drone comes on too fast when the wearer stops, and climbs away
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-17
---

# F20: The drone comes on too fast when the wearer stops, and climbs away

## Problem and evidence

In `walk8` 26 of 38 climbs began with the wearer stopped or turning round, the distance read right to 0.11 m: the drone itself still came on at 1.0 to 1.5 m/s ([[projects/drone/findings/finding-221-with-a-wearer-who-walks-the|finding 221]]). Up there it loses them and needs some 4 s to find them. When they then walk back at it, it goes up and they pass under it.

## Fix

To be compared on the recordings first, then flown one at a time:

1. Slow down sooner: less of the wearer's own speed matched near the set distance, braking from the first sign that they stop.
2. Back away in front of a wearer who walks at it (it can do 2 m/s, they walk 1.3) and keep the climb for when that is not enough.
3. The climb counts the drone's own speed with the way it needs to stop, as tried in `walk7`, but goes up without asking once the wearer is really near and coming. Without that last part two passes were only 0.36 and 0.73 m over the head (`cross_first11`).

## Test and pass mark

The twelve walking paths, the marks of `tools/one_button/cases/walk1.json` (11 of 12). On the walk-back course never less than 1.0 m over the head. The ordinary course in range as before (76 to 84%).

## History

- Found 2026-12-16, 20:45, from `walk8`.
- 2026-12-16, 21:40: **a bench for it**, `tools/audit/approach_bench.cpp`: the node's own follow, limiter and climb classes against a wearer on one line, 900 tries in 0.2 s. The drone's answer to a speed, fitted on 24 flights: 0.25 s late, then a lag of 0.5 s. With today's settings it shows what the flights showed: more low passes with the right distance (66%) than with the short one (35%), and fewer needless climbs (21% against 76%).
- Some 80 settings compared. 12 paces to turn and come (0.6 to 1.5 s to turn, 0.8 to 1.4 m/s), 15 tries each:

| | Turns and walks back: climbs, under 1 m over the head | Stops: climbs | Corner: climbs | Stands, then comes: climbs, under 1 m |
|---|---|---|---|---|
| As it is | 91%, 66% | 21% | 8% | 85%, 38% |
| The drone's lag taken out when slowing (`approach_lead` 1) | 84%, 50% | 0% | 0% | 68%, 10% |
| That at 1.5, follow gain 1.2, backing away at once (`approach_back_away`), no head start for the fade | **66%, 18%** | **0%** | **0%** | **26%, 0%** |

- No help, left out: a harder brake limit, other closing limits, an earlier or wider climb (more needless climbs), a climb at once when near, backing away while climbing.
- What is left is somebody who turns round in 0.6 s and strides back: 48% under 1 m over the head. At a turn of 1.0 s 8%, at 1.5 s none.
- Built (`node/src/control/approach.hpp`, `shirt_node_first13`, 1,001 checks). Flying: `walk9`, `cross_first13`, `norm_first13`.
- 2026-12-16, 21:37: `walk9` stopped after three flights. Flight 1: the height locked up, not this change ([[projects/drone/problems/F21-the-height-from-the-picture-locks-up|F21]]). Flight 2: **the drone rocked**, its speed swinging by 0.55 m/s (0.32 in `walk8`), 54% in range against 94%. Cause: the nearest foot swings with the steps, the distance with it (0.08 m every 0.77 s), and the firm braking answered each step. The bench had no steps; with them it shows the same ratio.
- Now differences under 0.4 m/s are left alone and the wearer's speed is taken over whole steps. Bench, with steps: low passes 72% to 20%, needless climbs at a stop 21% to 3%, rocking 0.13 to 0.15. Flying: `walk10`, `cross_first14`, `norm_first14`.
- 2026-12-16, 21:48: `walk10` stopped after two flights, still rocking (0.55 to 0.57 m/s). **The test was at fault:** since `walk1` the simulated walker stood still for 0.3 s at every point of a circle, every 1.6 s, and the drone followed the stops. It now walks round bends under 60 degrees without stopping. The circles, the figure of eight and the wandering of `walk1` to `walk8` were flown with the stops, so their shares in range are not comparable with later ones. Flying: `walk11` (the new settings), `walk11_base` (those of `walk8`) with the same walker, and the two courses.
