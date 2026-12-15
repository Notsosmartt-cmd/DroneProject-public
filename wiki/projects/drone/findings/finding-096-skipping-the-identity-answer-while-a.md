---
title: >-
  Finding 96: Skipping the identity answer while a person is covered lets the per-frame lock rule keep every crossing; skipping boxes cut by the frame changes nothing in the close follow
category: projects
tags: [drone, finding, audit]
node: finding
id: 96
number: 96
status: recorded
when: 2026-12-10 04:56-05:19
sources:
  - "local: tools/audit/results/2026-12-10/chain_r018/"
created: 2026-12-10T10:19:28Z
updated: 2026-12-10T10:19:28Z
summary: >-
  identity_skip_covered: the per-frame rule with crossing doubt passes 5 of 5 hover runs and keeps 53 of 53 crossings (3 of 5 without). identity_skip_cut changed nothing in the 2.5 m follow (in band 74-78%).
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 96: Skipping the identity answer while a person is covered lets the per-frame lock rule keep every crossing; skipping boxes cut by the frame changes nothing in the close follow

*Measured in [[projects/drone/rounds/R013-no-identity-answer-for-covered-or-cut|round R013]], 2026-12-10 04:56-05:19.*

## What was found

| Set | Options | Runs passed | Crossings kept | Back views held | Wrong follows |
|---|---|---|---|---|---|
| hover, per-frame rule + crossing doubt | `identity_skip_covered` | **5 of 5** (3 of 5 without it, R011) | 53 of 53 (42 of 46) | 20 of 20 (12 of 16) | none |
| 2.5 m follow, default rule | `identity_skip_cut`, `identity_skip_covered` | 2 of 3 lasting 100 s (3 of 3 without, R011) | - | - | none |

- The covered-track skip removes what dropped the per-frame rule at crossings: the crop showing the other person. Under the default per-second rule no crossing dropped the lock before either (R011).
- In the follow the in-band share was 74% and 78% (75-77% in R011): the classifier answers "can't tell" on the cut-off box at the dead stop, so skipping it changes nothing. One run stopped 8 s after the start, as one start did in R011's look-alike set (L3).

## Record

- Saved output: `tools/audit/results/2026-12-10/chain_r018/` (the queue's name for this round: r018).
- Limits: 5 hover and 3 follow runs.

## Leads to

[[projects/drone/problems/L5-a-person-crossing-in-the-classifiers-crop|L5]] (done: the option exists and works; off by default, since the default rule does not need it), [[projects/drone/problems/F2-nothing-protects-the-gap-when-the-person|F2]], [[projects/drone/problems/L3-the-node-stops-3-s-after-a|L3]].

## Links

- Index: [[projects/drone/findings/findings|all findings]]
