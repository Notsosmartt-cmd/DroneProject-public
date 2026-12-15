---
title: >-
  R030: Target answers capped after a doubt
category: projects
tags: [drone, round, logic]
node: round
id: R030
seq: 30
kind: logic
status: done
when: 2026-12-11 06:33-07:24 (r030b; r030 was cut by a Windows Update restart at 05:49)
call: rejected (doubt_clip_pos stays off); L13 waits for the data
prev: "[[projects/drone/rounds/R029-a-takeover-waits-for-the-empty-track]]"
next: "[[projects/drone/rounds/R031-audit-real-and-rendered-coverage-and-specify]]"
sources:
  - "conversation"
created: 2026-12-11T10:45:16Z
updated: 2026-12-13T03:14:35Z
summary: >-
  Target answers capped after a doubt
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-11
---

# R030: Target answers capped after a doubt

## What changes and why

Problem L13 (round R029): a doubted track on the print look-alike got "target" answers on some frames among the "not target" ones and stayed above the drop for 7 s. New lock option `doubt_clip_pos`: for `doubt_window_s` (3 s) after a doubt, a "target" answer counts at most this much a second instead of 3. Unit test `lock_drops_a_doubted_track_with_mixed_answers_under_doubt_clip_pos`: mixed answers drop within 3 s, the wearer's steady answers keep the lock. Here 0.5.

## How it is judged

Two print look-alike sets (10 runs) against R027b, R028 and R029 (2-3 of 10 runs with a wrong follow over 1 s): no wrong follow over 1 s. Hover and the 2.5 m follow against R025b and R025: the wearer kept through every ordinary crossing.

## What ran

Round `r030b`, 06:33-07:24.

## Results

| set | result | wrong follows over 1 s |
|---|---|---|
| print look-alike, with the cap | 3 of 5 | 7.1 s and 3.0 s |
| print look-alike again | 3 of 5 (one lasted but spent 15.1 s on the look-alike) | 15.1 s and 7.3 s |
| hover | 5 of 5 (53 of 54) | 1.5 s once |
| 2.5 m follow | 3 of 3 lasting | 1.0 s once |

Print look-alike runs with a wrong follow over 1 s, round by round: R027b 2 of 5, R028 1 of 5, R029 3 of 10, R030 4 of 10. Neither lock option has reduced them.

## Call

Rejected: capping the "target" answers after a doubt made no difference and may lengthen the wrong stretches. Three lock-side changes (R028's regain doubt, kept for its own fault; R029's takeover wait; R030's cap) leave the print look-alike taking a wrong lock in about a quarter to a third of the runs. The cause is upstream: at close range the shirt and torso classifiers answer "target" on the look-alike with another print on enough frames to build or keep a lock. That is the data (C22) of the next version, the owner's decision (D1). No further lock options are tried for it.

## Problems touched

## Outputs
