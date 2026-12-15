---
title: >-
  Finding 93: With the per-second lock rule and crossing doubt the shirt classifier holds every hover run and the whole 2.5 m follow, with no wrong follow
category: projects
tags: [drone, finding, audit]
node: finding
id: 93
number: 93
status: recorded
when: 2026-12-10 03:02-04:40
sources:
  - "local: tools/audit/results/2026-12-10/chain_r011/"
  - "local: tools/audit/results/2026-12-10/chain_r011b/"
created: 2026-12-10T09:52:04Z
updated: 2026-12-10T09:52:04Z
summary: >-
  Per-second lock rule with crossing doubt: 5 of 5 hover runs, 4 of 5 in the look-alike world with no wrong follow, and the 2.5 m follow with the shirt classifier held for all 3 runs; the per-frame rule passed 3 of 5, 2 of 5 and no follow. Made the node's default.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 93: With the per-second lock rule and crossing doubt the shirt classifier holds every hover run and the whole 2.5 m follow, with no wrong follow

*Measured in [[projects/drone/rounds/R011-crossing-doubt-the-look-alike-world-and|round R011]], 2026-12-10 03:02-04:40.*

## What was found

Gazebo, the people ported from the renders, the profile camera, the 128 px shirt classifier with the matched crop (R008) and the tracker's cover guard (R010).

| | Per second + crossing doubt | Per frame + crossing doubt |
|---|---|---|
| Hover set, runs passed | 5 of 5 (53 of 53 crossings, 20 of 20 back views) | 3 of 5 (6 crossings dropped the lock) |
| Look-alike world, runs passed | 4 of 5, no wrong follow | 2 of 5 |
| 2.5 m follow, runs lasting 100 s | 3 of 3, lock on the target 98% | 0 of 3 |

- Without crossing doubt the per-second rule followed the wrong person for over 1 s once in the look-alike world (the walk-in takeover); with it, never.
- The follow's distance was in its band 75-77% of the time (mark 90%), held at 2.8 m, nearest 1.1 m: the follow law's numbers are as with the colour check (rounds R006-R010), so the classifier no longer limits the close follow; the band does.

## Record

- Saved output: `tools/audit/results/2026-12-10/chain_r011/`, `chain_r011b/`; node build `~/build/shirt_node_chain` (85 unit tests).
- Limits: 5 hover runs and 3 follow runs a rule; one world and one look-alike; one classifier seed.

## Leads to

[[projects/drone/problems/L7-which-lock-rule-is-the-default|L7]] (closed: the default), [[projects/drone/problems/L9-the-tracker-swaps-two-peoples-track-numbers|L9]], [[projects/drone/problems/L3-the-node-stops-3-s-after-a|L3]], [[projects/drone/problems/F1-the-follows-limits-were-set-for-9|F1]].

## Links

- Index: [[projects/drone/findings/findings|all findings]]
