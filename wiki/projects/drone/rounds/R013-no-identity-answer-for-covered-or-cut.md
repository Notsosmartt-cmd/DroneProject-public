---
title: >-
  R013: No identity answer for covered or cut-off boxes
category: projects
tags: [drone, round, logic]
node: round
id: R013
seq: 13
kind: logic
status: done
prev: "[[projects/drone/rounds/R012-the-torso-crop-in-gazebo]]"
when: 2026-12-10 04:56-05:19
call: skip-covered works (L5 done), off by default; skip-cut not needed
next: "[[projects/drone/rounds/R014-the-torso-crop-only-where-the-whole]]"
sources:
  - "conversation"
created: 2026-12-10T10:19:28Z
updated: 2026-12-10T10:57:13Z
summary: >-
  No identity answer for covered or cut-off boxes
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# R013: No identity answer for covered or cut-off boxes

← [[projects/drone/rounds/R012-the-torso-crop-in-gazebo|R012]] · [[projects/drone/rounds/rounds|all rounds]] · [[projects/drone/rounds/R014-the-torso-crop-only-where-the-whole|R014]] →

**Kind:** logic · **Status:** done · **Call:** skip-covered works (L5 done), off by default; skip-cut not needed

## What changes and why

Two node options (2026-12-10): `identity_skip_covered` gives no identity answer while a nearer person's box lies over the track (the crop shows the other person, [[projects/drone/problems/L5-a-person-crossing-in-the-classifiers-crop|L5]]); `identity_skip_cut` gives none for a box cut by the picture's edge (the dead stop of the close follow, [[projects/drone/problems/F2-nothing-protects-the-gap-when-the-person|F2]]). Card written after the round, which ran from the one-at-a-time queue as `r018`.

## How it is judged

The hover set under the per-frame rule with crossing doubt (R011: 3 of 5) and the 2.5 m follow under the default rule (R011: 3 of 3, in band 75-77%).

## Results

Hover 5 of 5 with skip-covered; the follow 2 of 3 lasting, in band 74% and 78% ([[projects/drone/findings/finding-096-skipping-the-identity-answer-while-a|finding 96]]).

## Call

Skip-covered fixes the per-frame rule's crossings; kept as an option (the default per-second rule does not drop on crossings). Skip-cut changes nothing; off.

## Problems touched

[[projects/drone/problems/L5-a-person-crossing-in-the-classifiers-crop|L5]], [[projects/drone/problems/F2-nothing-protects-the-gap-when-the-person|F2]]

## Outputs

- `tools/audit/results/2026-12-10/chain_r018/`
