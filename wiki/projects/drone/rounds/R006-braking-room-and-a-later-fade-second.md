---
title: >-
  R006: Braking room and a later fade: second try at holding the distance
category: projects
tags: [drone, round, logic]
node: round
id: R006
seq: 6
kind: logic
status: done
prev: "[[projects/drone/rounds/R005-hold-the-distance-at-2-5-m-behind]]"
when: 2026-12-09 23:52-23:59
next: "[[projects/drone/rounds/R007-height-from-the-picture-against-a-drifting]]"
call: adopted for holding the distance; the 1.3 m floor not reached
sources:
  - "conversation"
created: 2026-12-10T04:51:58Z
updated: 2026-12-10T05:01:20Z
summary: >-
  Second try at holding 2.5 m behind: the fade of the person's speed starts 0.3 m inside the set distance, and forward speed is limited to what can still stop 1.3 m short of a person who stops dead.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# R006: Braking room and a later fade: second try at holding the distance

← [[projects/drone/rounds/R005-hold-the-distance-at-2-5-m-behind|R005]] · [[projects/drone/rounds/rounds|all rounds]] · [[projects/drone/rounds/R007-height-from-the-picture-against-a-drifting|R007]] →

**Kind:** logic · **Status:** done · **Call:** adopted for holding the distance; the 1.3 m floor is not reachable at 2.5 m

## What changes and why

[[projects/drone/rounds/R005-hold-the-distance-at-2-5-m-behind|R005]] showed two faults in the follow law at 2.5 m behind. Two changes, on top of R005's settings:

1. **The fade starts 0.3 m inside the set distance** (`follow_ff_fade_start_m = 0.3`), so the drone keeps matching the person's speed at the set distance instead of slowing there and chasing afterwards.
2. **Braking room** (`follow_brake_floor_m = 1.3`): forward speed is held to what can still stop 1.3 m short of a person who stops dead, allowing 0.5 s to react and braking at 2 m/s2: v <= sqrt(2 a (range - 1.3)) - a x 0.5. At 2.5 m that is 1.19 m/s; at 3 m, 1.6 m/s; inside 1.3 m it is negative, so the drone backs away.

Unit test `follow_keeps_braking_room` (79 tests, 725 checks pass).

## How it is judged

The same two sets as [[projects/drone/rounds/R005-hold-the-distance-at-2-5-m-behind|R005]] and R004: in band (1.8-3.2 m) 90% of the time from arrival, never under 1.3 m, the run lasting; at the PC's speed and the Pi's.

## Results

| Set | Runs that lasted 100 s | Distance held (median) | Nearest | In band | Worst offset | Range error (median) |
|---|---|---|---|---|---|---|
| 2.5 m behind, PC speed | 0 of 2 (one lost the person at the start, 35 m away; one ended at 45 s with the person out of the side of the picture) | 2.6 m | 1.1 m (floor 1.3) | 83% | 0.37 | 0.09 m |
| 2.5 m behind, the Pi's speed | 1 of 2 (100 s; the other lost the person at the start, 38 m away) | 2.7 m | 1.0 m | 76% | 0.91 | 0.10 m |

| Round | In band | Distance held | Nearest on a stop | Range error |
|---|---|---|---|---|
| R004 (the fade only) | 65% | 2.9-3.0 m | 1.3-1.5 m | 0.21-0.26 m |
| R005 (five settings) | 56-70% | 2.8-2.9 m | 0.6-1.0 m | 0.14 m |
| R006 (this round) | 76-83% | 2.6-2.7 m | 1.0-1.1 m | 0.09-0.10 m |

The stop uses about 1.5 m whatever the distance held: from 2.9 m the drone ended 1.3-1.5 m away, from 2.6 m it ends 1.0-1.1 m away. The braking limit assumed 0.5 s to react and 2 m/s2; the logs fit about 0.9 s to react (the fit seeing the stop, the command, the autopilot's own response). The simulated person stops dead from walking pace, which is the hardest case.

## Call

**Adopted for holding the distance; the 1.3 m floor is not reachable at 2.5 m with this reaction time.** The drone now holds 2.6-2.7 m (set: 2.5) with the range read to 0.1 m and is in its band 76-83% of the time, up from 65%. Not passed:

- **In band 90%:** 76-83%. What is left is the time just after a stop and a restart.
- **Never under 1.3 m:** 1.0-1.1 m on a dead stop. With about 0.9 s to react and 2 m/s2 of braking, keeping 1.3 m from a person who stops dead from 1.1 m/s needs a follow of about 3.4 m; at 2.5 m the room left is about 1 m. This is a choice between the follow distance, the closest approach allowed, and the reaction time ([[projects/drone/problems/F2-nothing-protects-the-gap-when-the-person|F2]]).
- **Runs lost at the start:** the test engages on a person 35-38 m away and loses them within 10 s ([[projects/drone/problems/F8-the-follow-engages-on-a-person-35|F8]], new).
- **The person leaving the side of the picture** at the Pi's speed ([[projects/drone/problems/F3-the-drone-turns-too-slowly-for-a|F3]]).

Still 2 runs a set and the colour check, not the classifier.

## Problems touched

[[projects/drone/problems/F1-the-follows-limits-were-set-for-9|F1]], [[projects/drone/problems/F2-nothing-protects-the-gap-when-the-person|F2]]

## Outputs

- Record: [[projects/drone/findings/finding-083-at-2-5-m-behind-the-follow|finding 83]]
- Chain folder `~/node_logs/chain_20261209_r006/`
- `tools/audit/results/2026-12-09/chain_r006/`
