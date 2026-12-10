---
title: >-
  R003: Follow distances from 9 m to 2 m, control only
category: projects
tags: [drone, round, measure]
node: round
id: R003
seq: 3
kind: measure
status: done
call: 6 m passes; 4 m nearly; 3 m and 2 m fail on the gap
prev: "[[projects/drone/rounds/R002-one-flight-profile-for-the-camera-the]]"
when: 2026-12-09 22:23-22:59
next: "[[projects/drone/rounds/R004-close-follow-at-2-5-m-behind-and]]"
sources:
  - "local: tools/audit/results/2026-12-09/chain_ladder/"
  - "local: docs/SIM_SETUP.md (moved 2026-12-09)"
created: 2026-12-10T04:06:10Z
updated: 2026-12-10T04:06:10Z
summary: >-
  The follow course at five distances with a stand-in for the identity check: 6 m behind passes, 4 m nearly, and at 3 m and 2 m the drone closes to 0.3-1.3 m when the person stops.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# R003: Follow distances from 9 m to 2 m, control only

← [[projects/drone/rounds/R002-one-flight-profile-for-the-camera-the|R002]] · [[projects/drone/rounds/rounds|all rounds]] · [[projects/drone/rounds/R004-close-follow-at-2-5-m-behind-and|R004]] →

**Kind:** measure · **Status:** done · **Call:** 6 m behind passes; 4 m nearly; 3 m and 2 m fail because nothing protects the gap when the person stops.

## What it was for

The owner's goal is a close follow (see [[projects/drone/plan/follow-goal|the follow goal]]). This round measured where the follow holds today, with the profile camera of R002, by flying the same course at five distances. The distances are test points in simulation; the real drone flies one distance.

## Results

The follow course (`shirt_follow_mpfb`: the person walks an 88 m loop at 1.0-1.2 m/s with two 4 s stops; a second
person crosses between the drone and the person) at one rung a set, 2 runs of 100 s. The camera's detector (stock
YOLO11n at 640, squeezed) on the PC; the colour check as the identity, so the lock rule and the classifier do not
decide the result. "Today's limits": 30 degrees a second of turn, 0.5 m/s backward, 0.5 m/s2, a 0.5 m dead band, gain
0.4. "Near limits": the profile's `follow.near_limits` (60, 1.5, 2.0, 0.2, 0.8). Every set held real time (1.000).
```bash
BUILD=~/build/shirt_node_chain bash tools/chain_gates.sh ~/node_logs/chain_<stamp>          # station 1: the instruments
BUILD=~/build/shirt_node_chain bash tools/chain_gazebo_leg.sh ~/node_logs/chain_<stamp> lad_r2 lad_r2_near lad_r4 lad_r4_near lad_r3_near lad_r2_near_pi lad_r9 lad_r6_near
bash tools/chain_gazebo_score.sh ~/node_logs/chain_<stamp> tools/audit/results/<date>/chain_ladder   # marks from the rung
python3 -I tools/audit/ladder_report.py ~/node_logs/chain_<stamp>/manifest.tsv                # run by run, and how each ended
```
Marks: the true distance inside the rung's band 90% of the time from the moment the drone first has the person inside
it, never under the rung's floor, the person within 0.4 of the picture's centre, the run lasting its 100 s
(`tools/score_follow.py`). Chain folder `~/node_logs/chain_20261209_ladder/`; outputs
`tools/audit/results/2026-12-09/chain_ladder/`.

| Set | Rung (behind / up) | Limits | Wall time | Runs that lasted 100 s | Distance held (median) | Nearest | In band | Worst offset | Passed |
|---|---|---|---|---|---|---|---|---|---|
| lad_r2 | 2 m / 2 m (the goal) | today's | 3 min 17 s | 0 of 2 (43, 46 s) | 1.4, 2.8 m | 0.5, 0.5 m (floor 1.2) | 53%, 24% | 0.44, 0.48 | 0 of 2 |
| lad_r2_near | 2 m / 2 m | near | 3 min 19 s | 0 of 2 (44, 47 s) | 2.3, 2.3 m | 0.4, 0.3 m | 83%, 69% | 0.56, 0.32 | 0 of 2 |
| lad_r3_near | 3 m / 2.5 m | near | 4 min 12 s | 0 of 2 (49, 75 s) | 3.3, 3.3 m | 1.2, 1.3 m (floor 1.5) | 63%, 80% | 0.45, 0.71 | 0 of 2 |
| lad_r4 | 4 m / 3 m | today's | 4 min 51 s | 1 of 2 (100, 24 s) | 4.8, 4.7 m | 2.6, 4.6 m (floor 2.0) | 70%, 100% | 0.39, 0.25 | 0 of 2 |
| lad_r4_near | 4 m / 3 m | near | 6 min 13 s | 2 of 2 | 4.5, 4.5 m | 2.5, 2.4 m | 89%, 83% | 0.35, 0.47 | 0 of 2 |
| lad_r2_near_pi | 2 m / 2 m | near, at the Pi's speed | 3 min 2 s | 0 of 2 (7, 28 s) | none, 2.3 m | none, 0.6 m | 0%, 94% | 0.13, 0.23 | 0 of 2 |
| lad_r9 | 9 m / 5 m | today's | 4 min 54 s | 1 of 2 (100, 24 s) | 9.5, 10.2 m | 7.7, 9.6 m (floor 4.0) | 100%, 100% | 0.22, 0.24 | 1 of 2 |
| lad_r6_near | 6 m / 4 m | near | 6 min 15 s | 2 of 2 | 6.6, 6.5 m | 4.5, 4.1 m (floor 2.5) | 98%, 97% | 0.26, 0.29 | 2 of 2 |

- **The 2 m and 3 m rungs fail on the gap.** Each run ended with the drone over or beside the person. Timeline of
  `lad_r2_near` run 1: the person stopped at 41.5 s and the true gap fell from 2.2 m to under 0.4 m in 2 s, while the
  follow law still commanded 0.7-0.9 m/s forward (the person's fitted walking speed, which lags by its 1.5 s window)
  and the range read 1.65-1.80 m: with the feet out of the picture the range comes from the bottom row, and the
  nearest ground a lens tilted 25 degrees sees from 2.24 m up is 1.8 m ahead. The near limits change neither cause.
  Problem F2.
- **The 4 m rung nearly passes with the near limits:** both runs lasted, the gap never under 2.4 m, in band 83-89%
  (mark 90%), one worst offset of 0.47 (mark 0.4). With today's limits the distance lags (in band 70%).
- **The person nears the picture's edge at the near rungs** (worst offset 0.45-0.71 at 3 m): the yaw loop has no
  feed-forward for a person walking across. Problem F3.
- **One 4 m run ended at the crossing**, with the person in view and centred: the tracker swapped the two people's
  track numbers as the second person passed 4.7-6 m from the camera, the lock's track was dropped as "not target", and
  the person's track carried the other's evidence (-8). It happened at the same place in an earlier try with
  `identity = truth` (which answers "can't tell" on a back view, as the label rule does). Problem L9.
- **The range estimate holds:** within 0.21-0.35 m of the truth (median) at every rung flown, an estimate on every
  frame; the feet are cut by the frame on 3-19% of frames and the head on 0-18%.
- **Flown viewpoints from these runs** (`tools/flown_viewpoints.py`, the profile camera): at the 4 m rung with the
  near limits the camera was 3.2 m above the feet (median; the rung's 3 m plus the x500's 0.24 m), 4.5 m away, and saw
  the back 82% of the time.
- **6 m behind at 4 m up passes** with the near limits (2 of 2: never under 4.1 m, in band 97-98%). The 9 m follow of phase 8A still holds its band with the profile camera; its second run ended at the crossing, as at 4 m.
- **At the Pi's speed the 2 m follow fails the same way** (nearest 0.6 m); its first run lost the person 7 s after engaging, 38 m away.

## Problems it opened or fed

[[projects/drone/problems/F1-the-follows-limits-were-set-for-9|F1]], [[projects/drone/problems/F2-nothing-protects-the-gap-when-the-person|F2]], [[projects/drone/problems/F3-the-drone-turns-too-slowly-for-a|F3]], [[projects/drone/problems/L9-the-tracker-swaps-two-peoples-track-numbers|L9]]. Record: [[projects/drone/findings/finding-081-one-profile-for-the-camera-the|finding 81]].

## Outputs

- `tools/audit/results/2026-12-09/chain_ladder/` (a table per set, `ladder_report.txt`, `manifest.tsv`)
- Chain folder `~/node_logs/chain_20261209_ladder/`
