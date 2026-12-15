---
title: >-
  Finding 99: In the close follow a 120 degrees a second turn alone changes nothing; with the lens tilt and the turn feed-forward the person stays better centred and the band rises 4 points
category: projects
tags: [drone, finding, audit]
node: finding
id: 99
number: 99
status: recorded
when: 2026-12-10 06:37-06:53
sources:
  - "local: tools/audit/results/2026-12-10/chain_r019b/"
created: 2026-12-10T11:56:36Z
updated: 2026-12-10T11:56:36Z
summary: >-
  Close follow: a 120 deg/s turn alone leaves the band at 74-75%; with the lens tilt and the turn feed-forward the band is 79-80% and the worst sideways offset 0.50 instead of 0.77. The band is lost when the person stops and turns back: the drone closes to 1.1 m, then trails at 4.1-4.6 m for 3-4 s.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 99: In the close follow a 120 degrees a second turn alone changes nothing; with the lens tilt and the turn feed-forward the person stays better centred and the band rises 4 points

*Measured in [[projects/drone/rounds/R016-a-faster-turn-the-lens-tilt-and|round R016]], 2026-12-10 06:37-06:53.*

## What was found

The 2.5 m follow on the adopted stack (shirt classifier, torso crop, per-second rule with crossing doubt), 3 runs of 100 s each:

| Set | Turn limit | Lens tilt in the yaw loop, turn feed-forward | In band (mark 90%) | Worst sideways offset | Wrong follows over 1 s |
|---|---|---|---|---|---|
| R011 / R014 (for comparison) | 60 deg/s | off | 75-78% | 0.73-0.79 | 0 / 1 |
| `fol_r25_yaw120` | 120 deg/s | off | 74-75% | 0.77-0.79 | 0 |
| `fol_r25_yaw120_ff` | 120 deg/s | on (`yaw_tilt`, `yaw_ff_gain=1`) | **79-80%** | **0.50-0.51** (0.93 in one run with a swap) | 1 (1.0 s, the crosser swap at 22 s) |

- **Where the band is lost** (R011's runs, `band_why.py`): at each leg's end the person stops, the drone closes to 1.1 m (6-7% of the time under the band), then the person turns back and walks off, and the drone trails at 4.1-4.6 m for 3-4 s (17% over the band). A faster turn alone does not shorten that; the trailing is the drone reversing, not turning.
- The tilt and the feed-forward keep the person nearer the middle of the picture (worst offset 0.50 against 0.77).
- The queue's first try of these sets (`r019`, 05:56-06:11) flew the colour check with the per-frame rule by mistake; every run ended at the course's crossing at 45 s. Not counted.

## Record

- Saved output: `tools/audit/results/2026-12-10/chain_r019b/`.
- Limits: 3 runs a set; the tilt and the feed-forward were changed together (round R017 separates them at 60 deg/s).

## Leads to

[[projects/drone/problems/F3-the-drone-turns-too-slowly-for-a|F3]], [[projects/drone/problems/F1-the-follows-limits-were-set-for-9|F1]], [[projects/drone/problems/L8-the-yaw-loop-and-the-trackers-shift|L8]].

## Links

- Index: [[projects/drone/findings/findings|all findings]]
