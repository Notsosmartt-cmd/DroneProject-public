---
title: >-
  R017: The evidence floor and the held state after a drop
category: projects
tags: [drone, round, logic]
node: round
id: R017
seq: 17
kind: logic
status: done
prev: "[[projects/drone/rounds/R016-a-faster-turn-the-lens-tilt-and]]"
when: 2026-12-10 07:05-07:26
call: rejected as flown; hold changed and flown again
next: "[[projects/drone/rounds/R018-the-lens-tilt-and-the-turn-feed]]"
sources:
  - "conversation"
created: 2026-12-10T12:26:54Z
updated: 2026-12-10T12:55:33Z
summary: >-
  The evidence floor and the held state after a drop
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# R017: The evidence floor and the held state after a drop

← [[projects/drone/rounds/R016-a-faster-turn-the-lens-tilt-and|R016]] · [[projects/drone/rounds/rounds|all rounds]] · [[projects/drone/rounds/R018-the-lens-tilt-and-the-turn-feed|R018]] →

**Kind:** logic · **Status:** done · **Call:** rejected as flown (wrong follows); the held state changed and flown again

## What changes and why

[[projects/drone/problems/L2-after-a-drop-the-evidence-keeps-sinking|L2]]: after a drop the evidence sank to -10 to -12; [[projects/drone/problems/L3-the-node-stops-3-s-after-a|L3]]: the node stopped 3 s after a drop while the tracker still had the person. Queue round `r013` (sets `gt5_hold_ps_cd`, `fol_r25_hold_ps_cd`, without the torso crop).

## How it is judged

Against R011: runs, wrong follows over 1 s.

## Results

[[projects/drone/findings/finding-100-holding-the-dropped-track-after-a|finding 100]].

## Call

**Rejected as flown.** The held state must not inherit a swapped track: it now never starts within 3 s of a crossing. The floor alone and the changed hold are flown again (queue `r013b`).

## Problems touched

[[projects/drone/problems/L2-after-a-drop-the-evidence-keeps-sinking|L2]], [[projects/drone/problems/L3-the-node-stops-3-s-after-a|L3]]

## Outputs

- `tools/audit/results/2026-12-10/chain_r013/`
