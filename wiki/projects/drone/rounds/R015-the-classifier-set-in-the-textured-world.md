---
title: >-
  R015: The classifier set in the textured world
category: projects
tags: [drone, round, simulator]
node: round
id: R015
seq: 15
kind: simulator
status: done
prev: "[[projects/drone/rounds/R014-the-torso-crop-only-where-the-whole]]"
when: 2026-12-10 06:11-06:25
call: the background does not change the classifier
next: "[[projects/drone/rounds/R016-a-faster-turn-the-lens-tilt-and]]"
sources:
  - "conversation"
created: 2026-12-10T11:27:11Z
updated: 2026-12-10T11:56:36Z
summary: >-
  The classifier set in the textured world
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# R015: The classifier set in the textured world

← [[projects/drone/rounds/R014-the-torso-crop-only-where-the-whole|R014]] · [[projects/drone/rounds/rounds|all rounds]] · [[projects/drone/rounds/R016-a-faster-turn-the-lens-tilt-and|R016]] →

**Kind:** simulator · **Status:** done · **Call:** the background does not change the classifier; plain-shape worlds judge it as well

## What changes and why

[[projects/drone/problems/S3-the-classifier-sets-fly-in-plain-shape|S3]]: the classifier sets flew in plain-shape worlds. The hover set flown in the textured copy of Grass and trees with the default rule (queue round `r016`).

## How it is judged

Against the same set in the plain copy (R011): runs, the classifier's answers by view, crossings and back views.

## Results

Identical within a point ([[projects/drone/findings/finding-098-in-the-textured-grass-and-trees|finding 98]]).

## Call

[[projects/drone/problems/S3-the-classifier-sets-fly-in-plain-shape|S3]] done: the textured look is not needed to judge the classifier.

## Problems touched

[[projects/drone/problems/S3-the-classifier-sets-fly-in-plain-shape|S3]]

## Outputs

- `tools/audit/results/2026-12-10/chain_r016/`
