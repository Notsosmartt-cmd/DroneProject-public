---
title: >-
  Finding 101: The lens tilt and the turn feed-forward lift the close follow's band from 75% to 80% at the 60 degrees a second limit; they are now the goal's settings
category: projects
tags: [drone, finding, audit]
node: finding
id: 101
number: 101
status: recorded
when: 2026-12-10 07:25-07:54
sources:
  - "local: tools/audit/results/2026-12-10/chain_r014/"
created: 2026-12-10T12:55:33Z
updated: 2026-12-10T12:55:33Z
summary: >-
  At 60 deg/s the lens tilt and the turn feed-forward give the close follow 80-81% in band (75% without) and a worst offset of 0.48-0.53 (0.77); hover 5 of 5 with the tilt. Now in the goal's limits with a 10 m engage distance.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 101: The lens tilt and the turn feed-forward lift the close follow's band from 75% to 80% at the 60 degrees a second limit; they are now the goal's settings

*Measured in [[projects/drone/rounds/R018-the-lens-tilt-and-the-turn-feed|round R018]], 2026-12-10 07:25-07:54.*

## What was found

| Set (adopted stack, 60 deg/s) | Runs lasting | In band (mark 90%) | Worst sideways offset | Wrong follows over 1 s |
|---|---|---|---|---|
| `fol_r25_base` | 2 of 3 (one stopped at 3 s at the start) | 75%, 75% | 0.77-0.78 | 0 (one of exactly 1.0 s) |
| `fol_r25_tilt_ff` (`yaw_tilt`, `yaw_ff_gain=1`, `follow_engage_max_m=10`) | 2 of 3 (one stopped at 16 s after a swap) | **80%, 81%** | **0.48-0.53** | 0 (one of exactly 1.0 s) |
| hover `gt5_tilt_ps_cd` (tilt in the yaw loop and the tracker's shift) | 5 of 5 | - | 0.23-0.25 | 0 |

- The same gain as with a 120 deg/s limit (finding 99): it comes from the tilt and the feed-forward, not the turn limit.
- The 1.0 s wrong follows are the tracker swap at the course's crossing at about 22 s (a red crosser of the wearer's size walking through), ended by crossing doubt; in one run the lock did not come back within the 3 s limit.

## Record

- Saved output: `tools/audit/results/2026-12-10/chain_r014/` (the queue's name for this round).
- `sim/flight_profile.json` near limits now carry `yaw_tilt: true`, `yaw_ff_gain: 1.0`, `follow_engage_max_m: 10`; synced into both config files.
- Limits: 3 runs a set; the follow course starts near the person, so the engage distance (F8) was not exercised.

## Leads to

[[projects/drone/problems/L8-the-yaw-loop-and-the-trackers-shift|L8]] (done), [[projects/drone/problems/F3-the-drone-turns-too-slowly-for-a|F3]], [[projects/drone/problems/F8-the-follow-engages-on-a-person-35|F8]], [[projects/drone/problems/F1-the-follows-limits-were-set-for-9|F1]], [[projects/drone/problems/L9-the-tracker-swaps-two-peoples-track-numbers|L9]] (the residual swap at a crossing).

## Links

- Index: [[projects/drone/findings/findings|all findings]]
