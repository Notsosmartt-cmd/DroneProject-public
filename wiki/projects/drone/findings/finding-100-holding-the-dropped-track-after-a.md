---
title: >-
  Finding 100: Holding the dropped track after a drop follows the crosser when the drop came from a swap: 11 s wrong follows in the hover and the follow sets
category: projects
tags: [drone, finding, audit]
node: finding
id: 100
number: 100
status: recorded
when: 2026-12-10 07:05-07:26
sources:
  - "local: tools/audit/results/2026-12-10/chain_r013/"
created: 2026-12-10T12:26:54Z
updated: 2026-12-10T12:26:54Z
summary: >-
  Held state after a drop (L3) with the evidence floor (L2): after a crossing-doubt drop that came from a tracker swap, the node held the crosser's track for the full 10 s, in the hover (4 of 5) and the follow (0 of 3). Fixed: no hold within 3 s of a crossing; flown again.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 100: Holding the dropped track after a drop follows the crosser when the drop came from a swap: 11 s wrong follows in the hover and the follow sets

*Measured in [[projects/drone/rounds/R017-the-evidence-floor-and-the-held-state|round R017]], 2026-12-10 07:05-07:26.*

## What was found

The default rule plus `evidence_drop_floor=true` (L2) and `hold_after_drop_s=10` (L3: after a "not target" drop, keep turning with that track, no forward motion, up to 10 s).

| Set | Runs passed | Wrong follows over 1 s |
|---|---|---|
| hover | 4 of 5 | 1: 5.6-17.0 s on the crosser |
| 2.5 m follow | 0 of 3 (the one that flew lasted 34 s, nearest 0.8 m) | 1: 72.6-83.6 s on the crosser |

In both, the drop came from crossing doubt after the tracker had swapped the two people; the held state then held the swapped track, which was the crosser, for the full 10 s. Without the held state (round R011) the same drops ended with no wrong follow.

The node was rebuilt at 07:26:17 with the fix below while the follow set flew; its runs started before that and used the rule as flown.

## Record

- Saved output: `tools/audit/results/2026-12-10/chain_r013/` (the queue's name for this round).

## Leads to

[[projects/drone/problems/L3-the-node-stops-3-s-after-a|L3]]: the held state now never starts within 3 s of a crossing (`pipeline.cpp`); flown again with the evidence floor alone as well (queue round `r013b`). [[projects/drone/problems/L2-after-a-drop-the-evidence-keeps-sinking|L2]].

## Flown again (round r013b, 2026-12-10 08:25-09:03)

| Set | Runs passed | Wrong follows over 1 s |
|---|---|---|
| hover, evidence floor alone | 5 of 5 (53 of 55 crossings kept) | none over 1.5 s |
| hover, floor + held state with the 3 s crossing guard | 4 of 5 | 1: 13.7 s |
| 2.5 m follow, floor + held state | 1 of 3 lasted (30 s, 119 s, 106 s) | none; flown while the pilot render ran ([[projects/drone/findings/finding-105-the-pi-speed-follow-holds-when|finding 105]]) |

The held state is rejected; L2 and L3 are dropped: drops are rare under the adopted per-second rule.

## Links

- Index: [[projects/drone/findings/findings|all findings]]
