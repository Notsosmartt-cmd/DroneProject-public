---
title: >-
  Finding 94: In Gazebo the torso crop's more certain answer calls the wearer's back not target 41-46% of the time and drains the lock; used only where the whole crop can't tell, it costs nothing offline
category: projects
tags: [drone, finding, audit]
node: finding
id: 94
number: 94
status: recorded
when: 2026-12-10 04:40-05:10
sources:
  - "local: tools/audit/results/2026-12-10/chain_r012/"
  - "local: tools/audit/results/2026-12-10/torso_scores.txt"
created: 2026-12-10T09:59:13Z
updated: 2026-12-10T09:59:13Z
summary: >-
  The torso crop as the more certain answer drained the lock in Gazebo (0 of 13 runs passed; the wearer's back called not target 41-46%). Offline, using it only where the whole crop can't tell keeps the back gain (13% -> 54% target) with no change in not-target answers or wrong accepts; now the node's
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 94: In Gazebo the torso crop's more certain answer calls the wearer's back not target 41-46% of the time and drains the lock; used only where the whole crop can't tell, it costs nothing offline

*Measured in [[projects/drone/rounds/R012-the-torso-crop-in-gazebo|round R012]], 2026-12-10 04:40-04:55, and offline 05:00-05:10.*

## What was found

The torso crop (C21, finding 92) added to the node's classifier as the more certain of the two answers (`classifier_torso_mode=more_certain`), per-second rule with crossing doubt:

| Set | Runs passed | Back views: target / not target / can't tell | Back views held |
|---|---|---|---|
| hover | 0 of 5 (18-53 s) | 3% / 46% / 51% | 1 of 6 |
| look-alike world | 0 of 5 (17-51 s) | 3% / 43% / 54% | 1 of 6 |
| 2.5 m follow | 0 of 3 (6-30 s) | 43% / 41% / 16% | - |

Without the torso crop (round R011) the same sets passed 5 of 5, 4 of 5 and 3 of 3. On the renders the torso crop called the wearer's back "not target" 24% of the time; on the Gazebo figure about twice that (the figure's back, S2).

**A safer rule, offline** (the 215 large test people of finding 92): the torso answer counts only where the whole-person answer is "can't tell" and the torso's is "target" (`classifier_torso_mode=when_unsure`, now the default). The wearer's back: target 13% -> 54%, not target 6% -> 6%; everyone else called target 1% -> 1%. The torso answer alone, or "target only", would raise wrong accepts to 3% (another print from the side 37%).

## Record

- Saved output: `tools/audit/results/2026-12-10/chain_r012/`, `torso_scores.txt` (now with all four rules).
- The node: `identity_rules.cpp` `torso_when_unsure` (unit-tested); round R012b flies it.

## Leads to

[[projects/drone/problems/C21-the-classifier-throws-away-the-close-view|C21]], [[projects/drone/problems/S2-the-classifier-reads-the-gazebo-figure-differently|S2]] (the Gazebo figure's back read worse than the renders' by the torso crop).

## Links

- Index: [[projects/drone/findings/findings|all findings]]
