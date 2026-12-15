---
title: >-
  Finding 165: A wearer who walks back at the drone now passes well below it
category: projects
tags: [drone, finding, audit]
node: finding
id: 165
number: 165
status: recorded
sources:
  - "conversation"
created: 2026-12-13T00:17:51Z
updated: 2026-12-13T00:17:51Z
summary: >-
  A wearer who walks back at the drone now passes well below it
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-13
---

# Finding 165: A wearer who walks back at the drone now passes well below it

*2026-12-12 17:00-19:17. Problem F17. The mounted camera (22 degrees down, on its side), the chip's speed, 2.0 m up, 2.5 m behind. Gaps are the simulator's true ones (`tools/audit/gap_score.py`): over the ground, and between the drone's body and the top of the head while they are within 0.7 m over the ground.*

## What was measured

The wearer turns round on the spot and walks straight back at 1.3 m/s:

| Node | Flights | Least room over the head |
|---|---|---|
| As it was | 6 | -0.02 to 0.07 m: **a collision** |
| Braking harder | 3 | -0.02 to 0.05 m |
| Climbing away | 3 | 0.03 to 0.13 m |
| Both | 3 | 0.03 to 0.20 m |
| Both, reacting sooner | 3 + 8 (4 with GPS off) | **1.34 to 1.59 m** |
| Reacting sooner, without the climb | 2 | 0.00 to 0.09 m |

The other courses with the last version, against the node as it was:

| Course | Nearest over the ground, before / now | In band, before / now |
|---|---|---|
| The ordinary follow, GPS on | 1.31 / 1.65 m | 78% / 78% |
| The ordinary follow, GPS off | 1.33 / 1.65 m | 74% / 80% |
| From 35 m away | 1.32 / 1.51 m | 10 of 10 / 4 of 4 held |
| Face to face | - / 2.12 m | 6 of 6 / 2 of 2 held |

What "sooner" means: the wearer's walking speed is dropped as soon as the measured distance shrinks (the fit needs 0.5-1.5 s to notice), the brake command is not smoothed, and the climb starts when they would be within 0.7 m in 0.6 s and goes at 3 m/s.

**Finding them again after the pass** (added 20:45). In the turn-round course the follow ended after the second pass in 11 of 11: the wearer was behind the drone. Now it turns right round after a pass (`lost_turn.hpp`), and stops turning when somebody in view has begun to look like them:

| Node | Flights of 60 s that lasted | Least room over the head |
|---|---|---|
| No look behind | 0 of 11 | 1.34 m |
| Turns right round | 5 of 6: the sixth swept past the wearer, who was at 3.96 of the 4 needed | 1.35 m |
| And stops for someone who may be them | **10 of 10**, half with GPS off | 1.32 m |

With other people about (the hover course, 5 flights each): 5 of 5 as before with a red top; 3 of 5 with a look-alike in a similar print (4 of 5 before). The new turn took no part in either loss.

## What this does not show

- Real climbing: the simulated drone is the stock one, with power to spare; this one has not hovered yet.
- **Under trees the climb would fly into branches.** It is for open ground.
- In the ordinary follow the drone goes up to about 3.5 m once to three times a flight, when the wearer turns back past it.
- A child, a bicycle, two people: not flown.

## Record

- `sim/flights/places/course_cross`, `cross_*`, `cross2_*`, `cross3`, `norm2_both`, `norm3`, `face3`, `far3`; the courses: `sim/gazebo/course_worlds.py`.

## Leads to

[[projects/drone/problems/F17-the-drone-passes-over-a-wearer-who|F17]]: adopted in `sim/flight_profile.json` (`near_limits`) and both config files; `max_backward_m_s` 1.5 to 2. The 9 m baseline keeps the old behaviour.
