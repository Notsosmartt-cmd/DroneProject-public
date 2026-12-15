---
title: >-
  R014: The torso crop only where the whole crop can't tell
category: projects
tags: [drone, round, data]
node: round
id: R014
seq: 14
kind: data
status: done
prev: "[[projects/drone/rounds/R013-no-identity-answer-for-covered-or-cut]]"
when: 2026-12-10 05:18-05:56
call: adopted with the classifier (when_unsure)
next: "[[projects/drone/rounds/R015-the-classifier-set-in-the-textured-world]]"
sources:
  - "conversation"
created: 2026-12-10T10:57:13Z
updated: 2026-12-10T11:27:11Z
summary: >-
  The torso crop only where the whole crop can't tell
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# R014: The torso crop only where the whole crop can't tell

← [[projects/drone/rounds/R013-no-identity-answer-for-covered-or-cut|R013]] · [[projects/drone/rounds/rounds|all rounds]] · [[projects/drone/rounds/R015-the-classifier-set-in-the-textured-world|R015]] →

**Kind:** data · **Status:** done · **Call:** adopted with the classifier (`classifier_torso_mode=when_unsure`)

## What changes and why

After round R012 the torso answer counts only where the whole-person answer is "can't tell" and the torso's is "target" (finding 94). Same sets as R012; ran from the queue as `r012b`.

## How it is judged

As R011 and R012.

## Results

Hover 4 of 5, look-alike world 5 of 5, follow 3 of 3 lasting with the back confirmed 48% of the time; one 1.1 s wrong follow from a tracker swap ([[projects/drone/findings/finding-097-used-only-where-the-whole-crop|finding 97]]).

## Call

**Adopted** for every set that uses the shirt classifier: the torso model (`classifier_torso_model`, 200 px and taller) with `when_unsure`, the node's default mode. [[projects/drone/problems/C21-the-classifier-throws-away-the-close-view|C21]] done; its training supply grows with version 3.5's near views.

## Problems touched

[[projects/drone/problems/C21-the-classifier-throws-away-the-close-view|C21]], [[projects/drone/problems/L4-no-lock-at-the-start-when-the|L4]], [[projects/drone/problems/L9-the-tracker-swaps-two-peoples-track-numbers|L9]]

## Outputs

- `tools/audit/results/2026-12-10/chain_r012b/`
