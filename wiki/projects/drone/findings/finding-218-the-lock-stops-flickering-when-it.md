---
title: >-
  Finding 218: The lock stops flickering when it waits half a second and passes only to somebody in view; merging the two boxes does not help
category: projects
tags: [drone, finding, audit]
node: finding
id: 218
number: 218
status: recorded
sources:
  - "conversation"
created: 2026-12-16T16:54:55Z
updated: 2026-12-16T16:54:55Z
summary: >-
  The lock stops flickering when it waits half a second and passes only to somebody in view; merging the two boxes does not help
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-16
---

# Finding 218: The lock stops flickering when it waits half a second and passes only to somebody in view; merging the two boxes does not help

*2026-12-16, 10:56-11:50 EST. Problem L17: in the real clips of 2026-12-12 the lock went from one track to another 127 times in 20 minutes. The owner asked for several repairs to be compared. 26 settings on the seven real clips (758 s with the wearer in view) and on the 20 clips of the two simulated video tests, with the detector's and the classifier's answers kept, so that only the tracker and the lock differ.*

## What was found

**The cause.** When the followed box was missed in one picture the lock went at once to any other track with enough evidence. In 76 of the 127 swaps that other track had no box either: two empty tracks handing the lock to and fro. 96 of them came within a second of the last.

| | On the wearer | On others, s | Swaps | Within 1 s | Height jumps | Simulated tests: on the wearer 1 / 2, wrong pictures 1 / 2 |
|---|---|---|---|---|---|---|
| As it was | 67.3% | 26 | 127 | 96 | 47 | 84.0 / 94.6%, 3 / 7 |
| A: only to a track in view | 69.1% | 29 | 60 | 25 | 55 | 84.0 / 94.6%, 3 / 7 |
| B: wait 0.5 s | 66.0% | 23 | 33 | 10 | 30 | 83.8 / 94.8%, 3 / 0 |
| B: wait 1 s | 65.4% | 20 | 13 | 0 | 13 | 83.4 / 94.8%, 3 / 0 |
| C: leave out an upper-half box inside a sure whole body | 66.9% | 25 | 132 | | 49 | 83.9 / 94.6%, 3 / 7 |
| D: C, and the half alone counts as the whole person for 1 s | 66.4% | 27 | 84 | | 39 | 84.2 / 94.6%, 3 / 7 |
| H: a sure half makes a weak whole body round it sure | 65.6% | 24 | 134 | | 67 | 84.1 / 94.0%, 3 / 7 |
| **A with B 0.5 s** | **67.9%** | **23** | **26** | **4** | **33** | **83.8 / 94.8%, 3 / 0** |
| A with B 0.3 s | 68.3% | 24 | 29 | 4 | 36 | 83.9 / 94.8%, 3 / 0 |
| A with B 1 s | 66.9% | 23 | 18 | 0 | 23 | 83.4 / 94.8%, 3 / 0 |

- **Chosen: A with B at 0.5 s.** The only kind that cuts the swaps by 80% without following the wearer less or somebody else more. 0.3 and 0.5 s are level; 0.5 was taken because the crossing flights of round R029 had flown it (5 of 5). That round dropped the wait because it did not cure another problem (L13), not because it did harm.
- **The box-merging repairs (C, D, H, and thirteen mixtures of them) do not earn their place** and were taken out of the code again (kept as a patch beside the runs). Two boxes on the wearer were the picture of the fault, not its cause.
- **The mark "under 10 swaps" is not met (26), and it was the wrong mark.** The swaps left were read one by one: they are mostly the wearer found again under a new number, often from the half box back to the whole body. The lock needs those.

## What this does not show

- Differences of 1 or 2% on the wearer are within what one day of clips can tell. The choice rests on the swaps and on the reason for them.
- The crossing flights in Gazebo with the new rule are still to be flown (`sim/flights/l17_2026-12-16/`).

## Record

`tools/audit/lock_variants.sh` and `lock_variants_score.py`; the runs in `sources/downloads/real_lock/l17*` (on this machine only). The kept answers are a new option of the replay, `vision_answers`: a comparison takes 1 minute instead of 13. Settings: `takeover_seen_only`, `takeover_min_empty_s`; build `shirt_node_first7`, 949 checks.

## Leads to

[[projects/drone/problems/L17-the-lock-flips-many-times-a-second|L17]], [[projects/drone/findings/finding-217-on-the-real-clips-the-lock|finding 217]]
