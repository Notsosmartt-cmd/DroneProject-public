---
title: >-
  R022: GPS error with one run per PX4 start
category: projects
tags: [drone, round, logic]
node: round
id: R022
seq: 22
kind: logic
status: done
when: 2026-12-10 18:08-18:40
call: the follow fails under GPS error (0 of 6, against 2 of 2 without); S8 measured
prev: "[[projects/drone/rounds/R021-version-3-5s-pilot-classifier-in-gazebo]]"
next: "[[projects/drone/rounds/R023-no-backing-away-from-a-departing-person]]"
sources:
  - "conversation"
created: 2026-12-10T23:41:01Z
updated: 2026-12-11T00:03:55Z
summary: >-
  GPS error with one run per PX4 start
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# R022: GPS error with one run per PX4 start

← [[projects/drone/rounds/R021-version-3-5s-pilot-classifier-in-gazebo|R021]] · [[projects/drone/rounds/rounds|all rounds]] · (latest round) →

**Kind:** simulator · **Status:** done · **Call:** the follow fails under GPS error (0 of 6, against 2 of 2 without); S8 measured

## What changes and why

Round `r017c` failed under the GPS error presets, but a failed run there put the next out of step with the walking figures. Here each set is one run from a fresh PX4 start: `fol_r25_nogps_one_*` (the same build, no error), `fol_r25_gps1_one_*` (open ground), `fol_r25_gps3_one_*` (under trees), all with the height drift and the adopted stack.

## How it is judged

A run lasts the 100 s with no wrong follow.

## What ran and results

| set | GPS error (switched on 10 s after arming) | how the run ended |
|---|---|---|
| nogps a | none | lasted the 100 s |
| gps1 a | open ground | lost after 78 s (in band 50%, out to 16.9 m) |
| gps3 a | under trees | no lock within 150 s; "GPS PDOP too high" before take-off |
| nogps b | none | lasted the 100 s |
| gps1 b | open ground | lost after 23 s, never in band, 3.7-13.4 m |
| gps3 b | under trees | no lock within 150 s |
| gps1 c | open ground | no lock within 150 s |
| gps3 c | under trees | lost after 5 s |

## Call

The GPS error alone breaks the follow. [[projects/drone/findings/finding-108-under-gps-error-the-follow-fails|Finding 108]]; [[projects/drone/problems/S8-gps-and-height-errors-are-not-in|S8]].

## Outputs

`tools/audit/results/2026-12-10/chain_r022/`
