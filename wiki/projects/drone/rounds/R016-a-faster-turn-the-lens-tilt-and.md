---
title: >-
  R016: A faster turn, the lens tilt and the turn feed-forward in the close follow
category: projects
tags: [drone, round, logic]
node: round
id: R016
seq: 16
kind: logic
status: done
prev: "[[projects/drone/rounds/R015-the-classifier-set-in-the-textured-world]]"
when: 2026-12-10 06:37-06:53
call: tilt with feed-forward helps; turn limit alone does not
next: "[[projects/drone/rounds/R017-the-evidence-floor-and-the-held-state]]"
sources:
  - "conversation"
created: 2026-12-10T11:56:36Z
updated: 2026-12-10T12:26:54Z
summary: >-
  A faster turn, the lens tilt and the turn feed-forward in the close follow
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# R016: A faster turn, the lens tilt and the turn feed-forward in the close follow

← [[projects/drone/rounds/R015-the-classifier-set-in-the-textured-world|R015]] · [[projects/drone/rounds/rounds|all rounds]] · [[projects/drone/rounds/R017-the-evidence-floor-and-the-held-state|R017]] →

**Kind:** logic · **Status:** done · **Call:** the tilt with the feed-forward helps (band +4 points, offset 0.77 -> 0.50); the turn limit alone does not

## What changes and why

The close follow's band is 75-77% (mark 90%). [[projects/drone/problems/F3-the-drone-turns-too-slowly-for-a|F3]]: a person walking across close in needs more than the 60 deg/s limit; [[projects/drone/problems/L8-the-yaw-loop-and-the-trackers-shift|L8]]: the yaw loop assumed a level lens. Queue round `r019b`.

## How it is judged

In band from arrival, worst sideways offset, wrong follows; against R011 and R014.

## Results

[[projects/drone/findings/finding-099-in-the-close-follow-a-120|finding 99]].

## Call

The turn limit alone changes nothing. The tilt and the feed-forward together help; R017 (queued: tilt and feed-forward at 60 deg/s, and the engage distance F8) separates them before they go into the profile's near limits.

## Problems touched

[[projects/drone/problems/F3-the-drone-turns-too-slowly-for-a|F3]], [[projects/drone/problems/L8-the-yaw-loop-and-the-trackers-shift|L8]], [[projects/drone/problems/F1-the-follows-limits-were-set-for-9|F1]]

## Outputs

- `tools/audit/results/2026-12-10/chain_r019b/`
