---
title: >-
  Finding 217: On the real clips the lock is on the wearer 67 percent of the time they are in view and on somebody else in 26 of 1211 seconds
category: projects
tags: [drone, finding, audit]
node: finding
id: 217
number: 217
status: recorded
sources:
  - "conversation"
created: 2026-12-16T15:35:48Z
updated: 2026-12-16T15:35:48Z
summary: >-
  On the real clips the lock is on the wearer 67 percent of the time they are in view and on somebody else in 26 of 1211 seconds
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-16
---

# Finding 217: On the real clips the lock is on the wearer 67 percent of the time they are in view and on somebody else in 26 of 1211 seconds

*2026-12-16, 10:22-10:35 EST. The six clips of 2026-12-12 and one with nobody in it, through the node's own detector, tracker, shirt model (version 3.2 a, 128 px, and the torso model) and lock rule, `node/config/sim.conf` unchanged, 10 pictures a second. Scored once a second against the labels of [[projects/drone/findings/finding-204-the-real-footage-is-labelled-4|finding 204]]. Problem L16.*

## What was found

| Clip | Wearer in view, s | Lock on them | On somebody else, s | Lock dropped |
|---|---|---|---|---|
| Parking lot at dusk (2645), alone | 54 | 96% | 0 | 1 |
| Park and woods (2642), with a companion | 365 | 73% | 13 | 18 |
| Playground (2643) | 158 | 68% | 5 | 6 |
| Mall (2646) | 96 | 51% | 2 | 7 |
| Mall (2647) | 49 | 43% | 3 | 6 |
| Mall (2648) | 36 | 36% | 3 | 2 |
| No people to lock on (2575) | 0 | - | 0 | 0 |
| **All** | **758** | **67%** | **26** | 40 |

- **When the lock was on somebody it was nearly always the wearer:** 510 of 549 seconds (93%); 26 (5%) on another person, 13 on a box nobody labelled. The longest stretch on another person: about 5 s, in the park with the companion (288 to 292 s).
- **It is better than single crops suggest:** the same model called 51% of the target crops a target ([[projects/drone/findings/finding-205-in-the-real-footage-another-person|finding 205]]); the lock adds up the answers over time.
- **The gap is crowds and distance:** alone in the open 96%, in the mall 36 to 51%.
- **A new fault:** the lock swaps between two tracks 127 times, up to ten times a second, mostly two boxes on the wearer, one of the whole body and one of the upper half ([[projects/drone/problems/L17-the-lock-flips-many-times-a-second|L17]]).

## What this does not show

- A phone at eye level on one day, not the drone's camera or height. A reference; no rule was tuned on it.
- One look a second: a lock on somebody else for less than a second can be missed.
- The time before the first lock counts as not locked, also when the wearer is far away.
- The playground clip is slow, so the check that picture and label belong together is weaker there (mean difference 3.2 against 5.4 a second off; 1.4 to 2.6 against 20 to 50 in the others).

## Record

`bash tools/audit/real_lock.sh first5`; `tools/audit/real_lock_score.py`. Videos, logs and `score.json` in `sources/downloads/real_lock/` (on this machine only: people's faces).

## Leads to

[[projects/drone/problems/L16-the-lock-chain-has-not-been-run|L16]] (done), [[projects/drone/problems/L17-the-lock-flips-many-times-a-second|L17]]. The models of version 3.6 can be put through the same clips.
