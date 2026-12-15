---
title: >-
  Finding 89: With the tracker waiting through a cover, no run ends at a crossing and 4 of 5 hover runs last the full time; the one that fails is a person walking in on top of the target
category: projects
tags: [drone, finding, audit]
node: finding
id: 89
number: 89
status: recorded
when: 2026-12-10 02:01-02:19
sources:
  - "local: tools/audit/results/2026-12-10/chain_r010/"
  - "local: tools/audit/results/2026-12-10/chain_r010b/"
created: 2026-12-10T07:21:06Z
updated: 2026-12-10T07:21:06Z
summary: >-
  Tracker cover guard: a covered track no longer follows the part of the person still showing. No run ended at a crossing (0 of 42 against 2 of 28), lock on the target 100% of the time, 4 of 5 runs lasted 125 s. The failing run is a second person walking into the picture on top of the target and takin
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 89: With the tracker waiting through a cover, no run ends at a crossing and 4 of 5 hover runs last the full time; the one that fails is a person walking in on top of the target

*Measured in [[projects/drone/rounds/R010-the-tracker-waits-through-a-cover-instead|round R010]], 2026-12-10 02:01-02:19.*

## What was found

Hover and turn at 2 m in the Grass and trees copy, the people ported from the renders, the profile camera, the 128 px shirt classifier with the matched crop, the per-second lock rule, 5 runs of 125 s.

| | Cover guard on | Off (round R009) |
|---|---|---|
| Runs passed | 4 of 5 | 2 of 5 |
| Runs ended by a crossing breaking the target's track | 0 of 42 crossings | 2 of 28 |
| Lock on the target while in view / during back views | 100% / 100% | 98% / 95% |
| Back views held | 16 of 16 | 9 of 11 |
| Wrong follows over 1 s | 1 (4.0 s) | 1 (4.0 s) |

- **Why the track broke before:** as a nearer person came over the target, the detector boxed only the part still showing. The track followed that box as it shrank from 208 to 121 px and moved up, coasted off with that speed, and could not take the whole box back (more than 1.6 times its height), so the target got a new number with no evidence.
- **The guard:** while a nearer track's box lies over 20% or more of a track's box, a box under 85% of the track's height before the cover is not matched and starts no track; the track waits at full size. Holds 2 s from the start of a cover.
- **The run that still fails** (the third of the set, in both rounds, 6 s after the start): the target stands cut by the left edge of the picture; the second person walks in from that edge on top of them with no track of their own, and their box is matched to the target's track. The lock follows the second person for 4.0 s.
- **The follow course at 2.5 m** is unchanged by the guard (held 2.7-2.8 m, nearest 1.1-1.2 m, in band 67-71%, the second run ends at 45 s). That end is the dead stop: at 1.1 m the picture holds only the person's head and shoulders, the colour check drops the lock, and the person turns back and leaves the picture 1.5 m from the drone.

## Record

- Flown 02:01-02:13 (hover set) and 02:14-02:19 (follow course); node build `~/build/shirt_node_chain`, 82 unit tests and 733 checks pass, three of them new (the broken track reproduced without the guard and kept with it; an uncovered person's box may shrink; the guard lapses for two people who stay overlapped).
- Saved output: `tools/audit/results/2026-12-10/chain_r010/`, `chain_r010b/`.
- The change: `node/src/vision/tracker.cpp` (`tracker_cover_share` 0.2, `tracker_cover_min_height` 0.85, `tracker_cover_guard_s` 2.0; 0 turns it off).
- Limits: 5 runs, one world, one second person, one classifier seed; the look-alike set has not been flown with the guard.

## Leads to

[[projects/drone/problems/L10-a-person-crossing-in-front-breaks-the|L10]] (closed), [[projects/drone/problems/L9-the-tracker-swaps-two-peoples-track-numbers|L9]] (the walk-in takeover; `crossing_doubt` is the next round), [[projects/drone/problems/L7-which-lock-rule-is-the-default|L7]] (the default rule waits for it), [[projects/drone/problems/F2-nothing-protects-the-gap-when-the-person|F2]] and [[projects/drone/problems/F3-the-drone-turns-too-slowly-for-a|F3]] (what ends the follow course's second run).

## Links

- Index: [[projects/drone/findings/findings|all findings]]
