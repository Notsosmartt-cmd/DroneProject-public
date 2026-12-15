---
title: >-
  R020: The Pi-speed follow with and without render load
category: projects
tags: [drone, round, logic]
node: round
id: R020
seq: 20
kind: logic
status: done
when: 2026-12-10 09:04-09:12 (r020), 11:03-11:24 (r020b)
call: the r020 failures came from the render load; the adopted stack holds at the Pi's speed
prev: "[[projects/drone/rounds/R019-figures-that-turn-at-most-90-degrees]]"
next: "[[projects/drone/rounds/R021-version-3-5s-pilot-classifier-in-gazebo]]"
sources:
  - "conversation"
created: 2026-12-10T16:24:35Z
updated: 2026-12-10T23:09:07Z
summary: >-
  The Pi-speed follow with and without render load
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# R020: The Pi-speed follow with and without render load

← [[projects/drone/rounds/R019-figures-that-turn-at-most-90-degrees|R019]] · [[projects/drone/rounds/rounds|all rounds]] · (latest round) →

**Kind:** logic · **Status:** done · **Call:** the r020 failures came from the render load; the adopted stack holds at the Pi's speed

## What changes and why

The 2.5 m follow with the adopted stack (per-second lock rule with crossing doubt, torso classifier when unsure, cover guard, tilt and turn feed-forward) run at the Pi's speed (set `fol_r25_pi_adopt`). The first run (r020) flew while the version 3.5 pilot render used the NVIDIA card and most of the processor; it failed 0 of 3. r020b flew the same set again with no render running, plus `fol_r25_tilt_ff` (the PC-speed follow) as a check.

## How it is judged

Each follow run lasts until the course ends ("end: tracking") with no wrong stretch over 1 s. The band columns are reported as before; the strict band gate ("passed N of 3") has failed on every follow round so far because the drone dips to about 1.1 m after each turn ([[projects/drone/problems/F1-the-follows-limits-were-set-for-9|F1]]), so it is not the call here.

## What ran

| round | set | start | end | status |
|---|---|---|---|---|
| r020 | fol_r25_pi_adopt | 09:04 | 09:12 | done, beside the pilot render |
| r020b | fol_r25_pi_adopt | 11:03 | 11:13 | done, nothing else heavy running |
| r020b | fol_r25_tilt_ff | 11:13 | 11:24 | done |

## Results

| set | run | on target s | wrong s | end | in band | nearest m | worst |
|---|---|---|---|---|---|---|---|
| r020 pi_adopt | 1 | 64.7 | 0.0 | target lost 3 s | | | |
| r020 pi_adopt | 2 | 43.0 | 2.4 | target lost 3 s | | | |
| r020 pi_adopt | 3 | 23.1 | 0.0 | target lost 3 s | | | |
| r020b pi_adopt | 1 | 131.3 | 0.0 | tracking | 80% | 1.1 | 0.66 |
| r020b pi_adopt | 2 | 103.3 | 0.0 | tracking | 79% | 1.1 | 0.64 |
| r020b pi_adopt | 3 | 119.6 | 0.0 | tracking | 80% | 1.1 | 0.72 |
| r020b tilt_ff | 1 | 121.7 | 0.0 | tracking | 81% | 1.2 | 0.57 |
| r020b tilt_ff | 2 | 100.4 | 1.0 | tracking | 79% | 1.2 | 0.95 |
| r020b tilt_ff | 3 | 156.8 | 0.0 | tracking | 81% | 1.1 | 0.53 |

r020b pi_adopt: target seen 98% of the time, back views classed target 48%, 0 drops, 6 crossings, none lost. tilt_ff run 2 had one 1.0 s tracker switch at a crossing, the same residual seen in R014.

## Call

At the Pi's speed the adopted stack lasts 3 of 3 with no wrong follow, the same as at the PC's speed (in band 79-80% against 79-81%). The r020 failures came from the render load slowing the node, not from the stack. Flights that judge timing must not run beside a render: [[projects/drone/findings/finding-105-the-pi-speed-follow-holds-when|finding 105]].

## Problems touched

[[projects/drone/problems/F1-the-follows-limits-were-set-for-9|F1]] (band unchanged), the residual 1 s tracker switch at a crossing.

## Outputs

`tools/audit/results/2026-12-10/chain_r020/`, `tools/audit/results/2026-12-10/chain_r020b/`
