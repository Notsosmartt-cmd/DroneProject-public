---
title: >-
  R026: Far walkers behind the wearer are not crossings
category: projects
tags: [drone, round, logic]
node: round
id: R026
seq: 26
kind: logic
status: done
when: 2026-12-11 02:36-03:20
call: adopted (crossing_min_height_ratio = 0.7 in both config files)
prev: "[[projects/drone/rounds/R025-the-node-on-its-config-files-alone]]"
next: "[[projects/drone/rounds/R027-camera-noise-and-the-print-look-alike]]"
sources:
  - "conversation"
created: 2026-12-11T07:21:48Z
updated: 2026-12-11T08:36:54Z
summary: >-
  Far walkers behind the wearer are not crossings
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-11
---

# R026: Far walkers behind the wearer are not crossings

## What changes and why

Problem L11: two follow runs ended in their first 20 s when a walker about 20 m away passed behind the wearer at 9 m, their boxes overlapped in the picture, and the crossing doubt then cleared the wearer's evidence. New option `crossing_min_height_ratio`: an overlap with a box under that share of the locked box's height is not a crossing. Off by default.

## How it is judged

Five Pi-speed follow runs without the option (`fol_r25_base_pi`) and five with it at 0.7 (`fol_r25_far_pi`): runs lasting, early stops, wrong follows over 1 s. The hover set with it (`gt5_far`): crossings kept as R011/R025 (a close crossing must still cast doubt).

## What ran

Round `r026`, 02:36-03:20, nothing else heavy running.

## Results

| set | runs lasting | early stops | wrong follow over 1 s | worst wrong stretch |
|---|---|---|---|---|
| Pi-speed follow, without | 3 of 5 | 2 (7.3 s and 7.5 s on target) | 0 | 0.0 s |
| Pi-speed follow, with 0.7 | 5 of 5 | 0 | 0 | 0.2 s |
| hover, with 0.7 | 5 of 5 (crossings kept 52 of 53, backs 20 of 20) | 0 | 0 | 0.8 s |

With the option the crossing doubt still fired at 53 close crossings in hover (R025b: 54), so the crossings it exists for are untouched; the 1.0 s tracker switch seen at the follow course's crossing in R014-R025 did not occur.

## Call

Adopted: `crossing_min_height_ratio = 0.7` in `node/config/sim.conf` and `bench.conf`. Problem L11 done.

## Problems touched

## Outputs
