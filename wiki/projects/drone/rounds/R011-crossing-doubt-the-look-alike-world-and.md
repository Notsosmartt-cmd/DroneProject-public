---
title: >-
  R011: Crossing doubt, the look-alike world and the classifier at 2.5 m, under both lock rules
category: projects
tags: [drone, round, logic]
node: round
id: R011
seq: 11
kind: logic
status: done
prev: "[[projects/drone/rounds/R010-the-tracker-waits-through-a-cover-instead]]"
when: 2026-12-10 03:02-04:40
call: adopted: per-second rule with crossing doubt as the default
next: "[[projects/drone/rounds/R012-the-torso-crop-in-gazebo]]"
sources:
  - "conversation"
created: 2026-12-10T08:10:43Z
updated: 2026-12-10T09:59:13Z
summary: >-
  Crossing doubt, the look-alike world and the classifier at 2.5 m, under both lock rules
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# R011: Crossing doubt, the look-alike world and the classifier at 2.5 m, under both lock rules

← [[projects/drone/rounds/R010-the-tracker-waits-through-a-cover-instead|R010]] · [[projects/drone/rounds/rounds|all rounds]] · [[projects/drone/rounds/R012-the-torso-crop-in-gazebo|R012]] →

**Kind:** logic · **Status:** done · **Call:** adopted: per-second rule with crossing doubt as the default

## What changes and why

After [[projects/drone/rounds/R010-the-tracker-waits-through-a-cover-instead|R010]] the one failing hover run is a second person walking into the picture on top of the target and taking over their track ([[projects/drone/problems/L9-the-tracker-swaps-two-peoples-track-numbers|L9]]). The node has a switch for it, off since 2026-12-08: `crossing_doubt` sends the locked track and the other one to the doubt level when their boxes have overlapped and part, so half a second of clear answers decides again. This round turns it on, and flies the sets the default lock rule ([[projects/drone/problems/L7-which-lock-rule-is-the-default|L7]]) is to be decided on: the hover set, the look-alike world and the 2.5 m follow with the shirt classifier, under the per-second rule and the per-frame rule.

## How it is judged

Sets (5 runs of 125 s; the follow 3 runs of 100 s): `gt5_cam640_ps_cd`, `gt5_cam640_cd` (per frame), `gt5_look_ps`, `gt5_look_ps_cd`, `gt5_look_cd`, `fol_r25_ps_cd`, `fol_r25_cd`. Marks: no wrong follow over 1 s; runs that last; back views held; for the follow, the band and the floor of the goal rung.

## Results

Flown 03:02-03:16 (the first set; the PC stopped at 03:18, finding 91, and the set was written to the manifest by hand) and 03:39-04:40 (the rest, one job at a time through `tools/heavy_guard.py`). Hover sets 5 runs of 125 s, follow sets 3 runs of 100 s.

| Set | Lock rule | Runs passed | Lock on target | Crossings kept | Back views held | Wrong follows over 1 s |
|---|---|---|---|---|---|---|
| hover, `gt5_cam640_ps_cd` | per second, crossing doubt | **5 of 5** | 100% | 53 of 53 | 20 of 20 | none |
| hover, `gt5_cam640_cd` | per frame, crossing doubt | 3 of 5 | 99% | 42 of 46 (6 dropped for "not target") | 12 of 16 | none |
| look-alike world, `gt5_look_ps` | per second | 4 of 5 | 100% | 42 of 43 | 16 of 16 | **1** (the walk-in takeover, L9) |
| look-alike world, `gt5_look_ps_cd` | per second, crossing doubt | 4 of 5 | 100% | 42 of 43 | 16 of 16 | none |
| look-alike world, `gt5_look_cd` | per frame, crossing doubt | 2 of 5 | 98% | 32 of 35 | 11 of 13 | none (one takeover under 1 s) |

| Follow at 2.5 m with the shirt classifier | Lock rule | Runs lasting 100 s | Lock on target | In band (mark 90%) | Held / nearest | Wrong follows |
|---|---|---|---|---|---|---|
| `fol_r25_ps_cd` | per second, crossing doubt | **3 of 3** | 98% | 75%, 76%, 77% | 2.8 m / 1.1 m | none |
| `fol_r25_cd` | per frame, crossing doubt | 0 of 3 (6 s, 28 s, 0 s) | 74% | 92% while it lasted | 2.7 m / 1.2 m | none |

- In the look-alike world with crossing doubt, the run that did not pass stopped 3 s after the start: the walk-in at the start was dropped at once (no wrong follow) but nothing locked again within the 3 s limit (L3).
- In the follow the classifier answered "can't tell" 92% of the time from behind and "not target" never; the lock held on the back view throughout.

## Call

**Adopted: the per-second rule with crossing doubt is the node's default** (`node/config/sim.conf`, `bench.conf`), closing [[projects/drone/problems/L7-which-lock-rule-is-the-default|L7]]. It is the only rule that passed every hover run, rode out every crossing and held the close follow with the shirt classifier; crossing doubt removed the wrong follow of the walk-in takeover ([[projects/drone/problems/L9-the-tracker-swaps-two-peoples-track-numbers|L9]]). The sets that flew the per-frame rule now name it (`PERFRAME` in `tools/chain_gazebo_leg.sh`), so earlier rounds stay comparable.

- Left: the close follow's band (75-77% against 90%, [[projects/drone/problems/F1-the-follows-limits-were-set-for-9|F1]], [[projects/drone/problems/F2-nothing-protects-the-gap-when-the-person|F2]]); a lock lost at the start not coming back inside 3 s ([[projects/drone/problems/L3-the-node-stops-3-s-after-a|L3]], round R013).

## Problems touched

[[projects/drone/problems/L9-the-tracker-swaps-two-peoples-track-numbers|L9]], [[projects/drone/problems/L7-which-lock-rule-is-the-default|L7]], [[projects/drone/problems/L5-a-person-crossing-in-the-classifiers-crop|L5]], [[projects/drone/problems/L1-the-lock-drains-on-the-targets-plain|L1]], [[projects/drone/problems/C11-far-front-views-in-the-follow-called|C11]]

## Outputs

- Chain folder `~/node_logs/chain_20261210_r011/`
- `tools/audit/results/2026-12-10/chain_r011/`, `chain_r011b/`
