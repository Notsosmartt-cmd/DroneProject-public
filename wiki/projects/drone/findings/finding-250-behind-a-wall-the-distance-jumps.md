---
title: >-
  Finding 250: Behind a wall the distance jumps to the wall's top each time the shoulders drop out
category: projects
tags: [drone, finding, audit]
node: finding
id: 250
number: 250
status: recorded
sources:
  - "conversation"
created: 2026-12-19T06:48:29Z
updated: 2026-12-19T06:48:29Z
summary: >-
  low17 7 of 8 on first39: each time the shoulders dropped out behind a wall its top was taken for the feet and read 1.5 to 2.5 m too far. first40 holds the last distance, then goes by width; replayed 44 to 8 such readings.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# Finding 250: Behind a wall the distance jumps to the wall's top each time the shoulders drop out

## What was found

The sets that were good, flown again on first39 (the fix of [[projects/drone/findings/finding-249-in-turning-walks-the-shoulders-cost|finding 249]]), 2026-12-19, 00:52 to 01:43, all three together:

| Set | Cases of | Result | Mark |
|---|---|---|---|
| `line16` | `line14` | 12 of 12 | 11, met |
| `low16` | `low14` | 8 of 8 | 8, met |
| `low17` | `low15` | **7 of 8** | 8, **not met** |

Four flights were disturbed with five simulators on the PC (14.2 to 14.7 pictures a second, simulator at 0.984 to 0.998) and flown again.

**The miss, flight 6, a wall 1.0 m high:** the drone rocked between 2.1 and 4.2 m for 25 s, came up to 1.15 m, climbed, lost the wearer and stood 1.2 to 1.4 m from them for 30 s.

**Why.** While the shoulders are let through the distance is right. Each time they dropped out for over 0.35 s the node went back to the box, whose lower edge is the wall's top: 3.77 m for 2.24, 5.20 for 2.67, 5.51 for 3.56. The drone came on at up to 2.25 m/s. That happened 8 times in this flight, and once or not at all in the other 15 wall flights of `low14` to `low17`. It is as old as the shoulders, not a fault of first39: `low15` on first37 had it too and was lucky. **So 8 of 8 twice did not prove the walls.**

**Built, `shirt_node_first40`** (`without_shoulders`): when their feet were hidden as the shoulders were last let through, a box that has them over 0.5 m further all at once is not believed for 4 s: they stay where they were for 1 s, then their learned width says how far.

| Replayed | first39 | first40 |
|---|---|---|
| 16 wall flights, nearer than 3 m and read over 0.5 m too far | 44 of 7,943 | 8 |
| the same, over 1 m too far | 41 | 5 |
| `walk38`, straight lines, older crouches and walls | | the same |
| 48 older turning walks, over 1 m too far | 1 | 2 |

A first version that also covered crouches, and any distance, made the walks worse (36 pictures over 1 m too far in `walk38`, before none) and was not kept.

Next, all on first40 and together since 01:47: `line17`, `low18`, `low19` (the same cases again), `walk41` (10 of 12) and `low20`, a third wall set never flown before (8 of 8). The Pi keeps the program of first38 until these are judged.

## Record

- Cases in `tools/one_button/cases/`; flights and `slots.csv` in `sim/flights/takeoff/`.

## Leads to

[[projects/drone/problems/F21-the-height-from-the-picture-locks-up|F21]], [[projects/drone/findings/finding-249-in-turning-walks-the-shoulders-cost|finding 249]]
