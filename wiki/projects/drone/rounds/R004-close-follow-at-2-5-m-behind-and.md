---
title: >-
  R004: Close follow at 2.5 m behind and 2 m up: protect the gap
category: projects
tags: [drone, round, logic]
node: round
id: R004
seq: 4
kind: logic
status: done
prev: "[[projects/drone/rounds/R003-follow-distances-from-9-m-to-2]]"
when: 2026-12-09 23:00-23:19
call: adopted for the gap; distance band not met
next: "[[projects/drone/rounds/R005-hold-the-distance-at-2-5-m-behind]]"
sources:
  - "local: node/src/control/follow.cpp"
  - "local: node/src/control/target_geometry.cpp"
created: 2026-12-10T04:06:10Z
updated: 2026-12-10T04:39:44Z
summary: >-
  The owner's try of a follow 2.5 m behind at 2 m up, with two changes to the follow law that keep the drone from flying into a person who stops.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# R004: Close follow at 2.5 m behind and 2 m up: protect the gap

← [[projects/drone/rounds/R003-follow-distances-from-9-m-to-2|R003]] · [[projects/drone/rounds/rounds|all rounds]] · (latest round) →

**Kind:** logic · **Status:** done · **Call:** adopted for the gap; the distance band is not met yet.

## What changes and why

The owner asked for a try at 2.5 m behind and 2 m up ([[projects/drone/plan/follow-goal|the follow goal]]). R003 showed why a close follow fails: when the person stops, the follow law keeps their old walking speed in its command, and once the frame cuts the feet the range stops falling ([[projects/drone/problems/F2-nothing-protects-the-gap-when-the-person|F2]]). Two changes in the node:

1. Inside the standoff the person's fitted speed is no longer added to the forward command; it fades out over 0.5 m (`follow_ff_fade_m`, `node/src/control/follow.cpp`).
2. With the feet out of the picture the range comes from the head's row and the person's height, when the lens is at least 0.3 m above the head (`estimate_range`, source `head`, `node/src/control/target_geometry.cpp`).

Unit tests: `follow_drops_the_targets_speed_inside_the_standoff`, `range_from_the_head_when_the_frame_cuts_the_feet` (74 tests, 698 checks pass).

## How it is judged

The follow course at 2.5 m behind, 2 m up (band 1.8-3.2 m, floor 1.3 m), the colour check as the identity, the near limits: the run lasts, the true gap never under the floor, in band 90% of the time from arrival. Then the same at the Pi's speed, and at 2 m behind.

## Results

| Set | Program | Runs that lasted 100 s | Distance held | Nearest | In band | Passed |
|---|---|---|---|---|---|---|
| lad_r25_near | as it stood (before the two changes) | 0 of 2 (68 s; one lost the person at once, 22 m away) | 2.7 m | 0.5 m (floor 1.3) | 63% | 0 of 2 |
| lad_r25_near | with the two changes | 1 of 2 (100 s; the other ended at 23 s at the crossing, see L9) | 2.9 m | 1.5 m, 2.7 m | 65%, 100% | 0 of 2 |
| lad_r25_near_pi | with the two changes, at the Pi's speed | 1 of 2 (100 s; the other lost the person 7 s after engaging, 39 m away) | 3.0 m | 1.3 m | 65% | 0 of 2 |
| lad_r2_near | with the two changes, 2 m behind | 1 of 2 (100, 45 s) | 2.4 m | 0.9 m, 1.0 m (floor 1.2) | 68%, 70% | 0 of 2 |

Before the changes the same follow at 2 m behind closed to 0.3-0.5 m (round R003).

Where the full 2.5 m run was, from arrival: under 1.3 m 0% of the time, 1.3-1.8 m 7%, in band (1.8-3.2 m) 64%, 3.2-4 m 19%, beyond 4 m 9%. Walking steadily the drone sits at about 2.9 m, 0.4 m beyond the set distance, and it falls behind when the person sets off again after a stop. The range came from the head's row on 5-10% of frames. At the Pi's speed the person reached 0.82 of the way to the picture's edge.

## Call

**Adopted for the gap; the distance band is not met.** At 2.5 m behind and 2 m up the drone no longer flies into a person who stops: the nearest approach was 1.5 m at the PC's speed and 1.3 m at the Pi's (the floor), against 0.5 m before the changes, and the runs last. It does not yet pass its marks:

- the distance is inside the band only 65% of the time (mark 90%): it hangs back and falls behind on restarts ([[projects/drone/problems/F1-the-follows-limits-were-set-for-9|F1]]);
- the person nears the picture's edge, most at the Pi's speed ([[projects/drone/problems/F3-the-drone-turns-too-slowly-for-a|F3]]);
- one run ended at the crossing ([[projects/drone/problems/L9-the-tracker-swaps-two-peoples-track-numbers|L9]]);
- at 2 m behind the nearest approach is still 0.9-1.0 m, under its floor ([[projects/drone/problems/F2-nothing-protects-the-gap-when-the-person|F2]]: the climb-and-back-off rule is not built).

2.5 m behind is the better of the two distances: at 2 m up the feet stay in the picture there even when the drone brakes, and the gap holds. The profile's working distance is set to it (`goal: r25`).

Not flown yet: 5 runs of 3 minutes (these were 2 runs of 100 s a set), and the real shirt classifier in place of the colour check.

## Outputs

- Record: [[projects/drone/findings/finding-082-with-the-gap-protected-a-follow|finding 82]]
- Chain folders `~/node_logs/chain_20261209_try25_asis/`, `~/node_logs/chain_20261209_try25_fix/`
- `tools/audit/results/2026-12-09/chain_try25/`
