---
title: >-
  R010: The tracker waits through a cover instead of following the showing part
category: projects
tags: [drone, round, logic]
node: round
id: R010
seq: 10
kind: logic
status: done
prev: "[[projects/drone/rounds/R009-the-matched-crop-under-the-per-second]]"
when: 2026-12-10 02:01-02:19
call: adopted: no run ended at a crossing; 4 of 5 pass
next: "[[projects/drone/rounds/R011-crossing-doubt-the-look-alike-world-and]]"
sources:
  - "conversation"
created: 2026-12-10T07:01:00Z
updated: 2026-12-10T08:10:43Z
summary: >-
  The tracker waits through a cover instead of following the showing part
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# R010: The tracker waits through a cover instead of following the showing part

← [[projects/drone/rounds/R009-the-matched-crop-under-the-per-second|R009]] · [[projects/drone/rounds/rounds|all rounds]] · [[projects/drone/rounds/R011-crossing-doubt-the-look-alike-world-and|R011]] →

**Kind:** logic · **Status:** done · **Call:** adopted: no run ended at a crossing; 4 of 5 pass

## What changes and why

In [[projects/drone/rounds/R009-the-matched-crop-under-the-per-second|R009]] two of five runs ended when the second person walked in front of the target ([[projects/drone/problems/L10-a-person-crossing-in-front-breaks-the|L10]]). From the logs: as the second person came over the target the detector boxed only the part still showing; the target's track followed that box as it shrank (208 px tall down to 121) and moved up, then coasted away with the speed that gave it; when the whole person showed again the box was too tall for the shrunken track (the tracker never matches boxes more than 1.6 times apart in height), so the target got a new track with no evidence, and with their back turned nothing could lock.

The change, in the tracker (`node/src/vision/tracker.cpp`, the cover guard): while a nearer track's box (feet lower in the picture) lies over at least 20% of a track's box, a box under 85% of the height the track had before the cover is taken as the showing part. It is not matched and starts no track; the track waits at its full size and takes the whole box back. The guard holds for 2 s from the start of a cover (`tracker_cover_share`, `tracker_cover_min_height`, `tracker_cover_guard_s`; 0 turns it off).

The lock rule is not changed. The lock-side fix written on the problem page (pass the lock to a new track at the same place) is not built: it is only needed if the track still breaks.

## How it is judged

The set of [[projects/drone/rounds/R009-the-matched-crop-under-the-per-second|R009]] again (hover and turn, the per-second lock rule, the matched crop, 5 runs of 125 s). Marks: no run ended by a crossing; no wrong follow over 1 s. A tracker swap ([[projects/drone/problems/L9-the-tracker-swaps-two-peoples-track-numbers|L9]]) is a different fault and is counted apart. Unit tests: the broken track is reproduced without the guard and kept with it; an uncovered person's box may still shrink; the guard lapses for two people who stay overlapped.

## Results

Hover and turn, the set of [[projects/drone/rounds/R009-the-matched-crop-under-the-per-second|R009]] with only the tracker changed (02:01-02:13, 5 runs).

| | With the cover guard (this round) | Without (R009) |
|---|---|---|
| Runs passed (125 s) | 4 of 5 | 2 of 5 |
| How long the runs lasted | 124, 125, 125, 125, 4 s | 124, 125, 55, 20, 5 s |
| Runs ended by a crossing breaking the target's track | 0 (42 crossings) | 2 (28 crossings) |
| Lock on the target while in view | 100% | 98% |
| Lock on the target during back views | 100% | 95% |
| Crossings that dropped the lock for "not target" | 0 of 42 | 0 of 28 |
| Back views held | 16 of 16 | 9 of 11 |
| Wrong follows over 1 s | 1 (4.0 s) | 1 (4.0 s) |

**The one short run** is the third of the set in both rounds and fails the same way, 6 s after the start. It is not a broken track. The target stands at the left edge of the picture, cut by it; the second person walks into the picture from that edge right on top of them, with no track of their own yet, and their box (a little taller, in the same place) is matched to the target's track. The target's showing part then starts a new track. The lock stays on the old number, now the second person, until 3.5 s of "not target" at 1.00 drop it; the drone has turned after them and the target is out of the picture ([[projects/drone/problems/L9-the-tracker-swaps-two-peoples-track-numbers|L9]]).

**The follow course at 2.5 m** (`lad_r25_conf`, 2 runs, the node's own config, 02:14-02:19) flies as before the guard: distance held 2.7-2.8 m, nearest 1.1-1.2 m, in band 67-71%; the second run ends at 45 s as in every round since R004. From the log that end is not a track fault either: the person stops dead at the end of the leg, the drone closes to 1.1 m, at that distance the picture holds only their head and shoulders at its bottom edge, the colour check reads that box as "not target" and drops the lock, and the person turns back and walks out of the picture 1.5 m from the drone ([[projects/drone/problems/F2-nothing-protects-the-gap-when-the-person|F2]], [[projects/drone/problems/F3-the-drone-turns-too-slowly-for-a|F3]]).

## Call

**Adopted.** The cover guard is on by default in the tracker. No run ended at a crossing any more, the lock was on the target 100% of the time it was in view, and all 16 back views were held. [[projects/drone/problems/L10-a-person-crossing-in-front-breaks-the|L10]] is closed.

- What is left in the hover set is one fault, a person walking into the picture on top of the target and taking over their track ([[projects/drone/problems/L9-the-tracker-swaps-two-peoples-track-numbers|L9]]). The switch written for it exists and is off (`crossing_doubt`: when the locked track's box has overlapped another's and they part, both go to the doubt level, so half a second of clear answers decides). The next round flies this set with it on.
- The default lock rule ([[projects/drone/problems/L7-which-lock-rule-is-the-default|L7]]) waits for that round: the per-second rule with the matched crop and the guard passes 4 of 5; the wrong follow of 4 s is what stands against it.
- The lock-side fix on the problem page (pass the lock to a new track at the same place) was not needed and is not built.

## Problems touched

[[projects/drone/problems/L10-a-person-crossing-in-front-breaks-the|L10]], [[projects/drone/problems/L9-the-tracker-swaps-two-peoples-track-numbers|L9]], [[projects/drone/problems/L5-a-person-crossing-in-the-classifiers-crop|L5]], [[projects/drone/problems/L7-which-lock-rule-is-the-default|L7]]

## Outputs

- Chain folder `~/node_logs/chain_20261210_r010/`
- `tools/audit/results/2026-12-10/chain_r010/`, `chain_r010b/` (the follow course)
