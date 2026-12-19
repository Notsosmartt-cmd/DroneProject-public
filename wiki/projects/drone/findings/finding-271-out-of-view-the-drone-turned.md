---
title: >-
  Finding 271: Out of view the drone turned the wrong way as often as not because the walk was read over the turn
category: projects
tags: [drone, finding, audit]
node: finding
id: 271
number: 271
status: recorded
sources:
  - "conversation"
created: 2026-12-19T20:39:16Z
updated: 2026-12-19T20:39:16Z
summary: >-
  Lost for long, the wearer is out of the camera's view for 6 of 7 seconds. With the released settings the turn towards where they must be went the shorter way in 32% of the time. Their way read from the last half second and their pace from the last 4 s: 77% instead of 64% right two seconds on, replayed on 88 losses.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# Finding 271: Out of view the drone turned the wrong way as often as not because the walk was read over the turn

## What was found

71 turning walks in Gazebo with the right settings (`walk48`, `walk50`, `walk53`, `walk54`), the true places beside the drone's own log.

- Losses of over 4 s last 6 to 7 s, and for 5 to 6 of them the wearer is out of the camera's view. Seen again, they are followed within about a second. So it is the turning that costs the time, not the shirt check.
- While lost for over 2.5 s and with the wearer out of the picture: the turn to where they must be (`walk_on_deg_s`) went the shorter way in 32% of the time, the gentle turns in 45%, the look right round in 77%.
- **Why:** where they must be is worked out from their last second of walking. Most losses come just after they have turned round, and a fit over the turn has little speed left in it, or the old way.

**Replayed on 88 losses** (143 recorded flights), the same measurements, other ways of reading their walk:

| Way from | Pace from | Off after 1, 2, 3 s | The shorter way after 1, 2, 3 s |
|---|---|---|---|
| the last 1.0 s (now) | the same | 17, 39, 44 degrees | 62, 64, 61% |
| the last 0.5 s | the same | 15, 33, 42 | 81, 75, 65% |
| **the last 0.5 s** | **the last 4 s** | **14, 29, 36** | **81, 77, 70%** |
| they stand | | 19, 51, 116 | 69, 69, 47% |

**Built** on the branch `walks-turns`, off by default: `walk_on_fit_s=0.5`, `walk_on_pace_s=4`. Fast simulator, one change over the released settings, 640 walks each: 60 to 63% good; with refusals as on the real clips 45 to 49%. A standard error is 2 points. Walls and straight lines as before. Switched off, 640 of 640 flights are the same to the last digit as the drone's program.

**In Gazebo:** GAZEBO_271

## Leads to

[[projects/drone/problems/F22-in-turning-walks-the-drone-passes-less|F22]]
