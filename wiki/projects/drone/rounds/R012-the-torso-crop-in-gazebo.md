---
title: >-
  R012: The torso crop in Gazebo
category: projects
tags: [drone, round, data]
node: round
id: R012
seq: 12
kind: data
status: done
prev: "[[projects/drone/rounds/R011-crossing-doubt-the-look-alike-world-and]]"
when: 2026-12-10 04:40-04:55
call: rejected as flown; torso only when unsure flown again (R012b)
next: "[[projects/drone/rounds/R013-no-identity-answer-for-covered-or-cut]]"
sources:
  - "conversation"
created: 2026-12-10T09:59:13Z
updated: 2026-12-10T10:19:28Z
summary: >-
  The torso crop in Gazebo
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# R012: The torso crop in Gazebo

← [[projects/drone/rounds/R011-crossing-doubt-the-look-alike-world-and|R011]] · [[projects/drone/rounds/rounds|all rounds]] · [[projects/drone/rounds/R013-no-identity-answer-for-covered-or-cut|R013]] →

**Kind:** data · **Status:** done · **Call:** rejected as flown (more certain); flown again with the torso only where the whole crop can't tell (R012b)

## What changes and why

The torso crop (C21, finding 92) read the wearer's back as target 55% of the time offline. Flown beside the whole-person classifier with the more certain answer counting (`classifier_torso_mode=more_certain`), on the sets of round R011 with the default rule. Card written after the round: it ran from the one-at-a-time queue (finding 91).

## How it is judged

As round R011: runs that last, back views held, no wrong follow over 1 s.

## Results

| Set | Runs passed (R011 without the torso) | Back views held |
|---|---|---|
| hover | 0 of 5 (5 of 5) | 1 of 6 |
| look-alike world | 0 of 5 (4 of 5) | 1 of 6 |
| 2.5 m follow | 0 of 3 (3 of 3) | - |

The torso crop called the Gazebo figure's back "not target" 41-46% of the time, and the per-second rule dropped the lock on it ([[projects/drone/findings/finding-094-in-gazebo-the-torso-crops-more|finding 94]]).

## Call

**Rejected as flown.** The node's torso default is now `when_unsure` (the torso answer only where the whole crop says "can't tell" and the torso says "target"), which offline keeps the back gain with no change in not-target answers or wrong accepts; round R012b flies it.

## Problems touched

[[projects/drone/problems/C21-the-classifier-throws-away-the-close-view|C21]], [[projects/drone/problems/S2-the-classifier-reads-the-gazebo-figure-differently|S2]]

## Outputs

- `tools/audit/results/2026-12-10/chain_r012/`
