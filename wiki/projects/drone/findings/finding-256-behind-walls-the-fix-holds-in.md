---
title: >-
  Finding 256: Behind walls the fix holds in both simulators; settings alone do not mend the turning walks
category: projects
tags: [drone, finding, audit]
node: finding
id: 256
number: 256
status: recorded
sources:
  - "conversation"
created: 2026-12-19T08:56:38Z
updated: 2026-12-19T08:56:38Z
summary: >-
  first42 with the new torso classifier behind walls: 24 of 24 in Gazebo, 8 of them never flown before (which of the two did it is being flown); straight line 12 of 12. Turning walks 9 of 12 and 16 settings tried on 1,536 fast flights change nothing: they need new behaviour, not tuning.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# Finding 256: Behind walls the fix holds in both simulators; settings alone do not mend the turning walks

## What was found

**Correction, 04:20: two changes are mixed in the Gazebo column.** The torso classifier in `sim.conf` became the new one at 03:25 (commit e01bd60), and these sets started at 03:32 without naming one. Their "can't tell" on the one followed is 1 to 26%, that of the older sets 30 to 54%. With the new classifier alone `low20` was 8 of 8 too (R043). The fast column is the rules alone: its library holds the old classifier. 

**Flown apart, 05:25 to 05:48**, 32 flights, none disturbed, every case naming its classifier:

| Walls | Old classifier | New classifier |
|---|---|---|
| `low22`'s cases, rules off | `low26`: 8 of 8 | `low27`: 7 of 8 |
| `low22`'s cases, rules on | `low25`: **7 of 8** | `low22`: 8 of 8 |
| `low20`'s cases, rules off | `low20`: 6 of 8 | `low20_torso2`: 8 of 8 |
| `low20`'s cases, rules on | `low24`: 8 of 8 | `low21`: 8 of 8 |

- Rules off 29 of 32, rules on 31 of 32; old classifier 29 of 32, new 31 of 32. Eight flights each cannot tell them apart ([[projects/drone/findings/finding-253-a-passed-set-of-8-or|finding 253]]).
- On the fast simulator, 96 flights each, they can. `low20`: neither 82%, rules 100%, classifier 95%, both 99%. `low22`: 71%, 100%, 94%, 99%.
- **But it was too kind to the rules.** Both misses are flight 2, the highest wall (1.35 m), rules off and on. In the picture in which the wall comes in, the detector gave the wearer twice: whole, or from the chest down, and the part over the wall. The second box became a new person, and the first track stayed empty. The fast simulator has never more than one box a person, so it cannot show this. A rule for it (two boxes with one head are one person, `shirt_node_first44`), 06:30 to 06:52, none disturbed: `low28`, `low22`'s cases again, **8 of 8**; `low29`, eight high walls never flown, 1.25 to 1.4 m, **8 of 8**, both with the old torso classifier; `line19`, the straight line with the new one, **12 of 12**.

**Walls: good with both changes.** `shirt_node_first42`: a person whose legs vanish all at once keeps their number (`tracker_same_head`, [[projects/drone/findings/finding-254-a-wall-that-hides-the-legs|finding 254]]), and half hidden, an answer against the one followed counts a quarter (`identity_part_against=0.25`, [[projects/drone/problems/L19-half-hidden-behind-a-wall-the-wearer|L19]]). Both were tried on the fast simulator ([[projects/drone/problems/S36-every-idea-waits-for-flights-in-real|S36]]) first; then 48 flights in Gazebo, 2026-12-19, 03:32 to 04:08, none disturbed:

| Set | What | Fast: before, after | Gazebo | Mark |
|---|---|---|---|---|
| `low22` | walls, never flown before | 71%, 100% | 8 of 8 | 8, met |
| `low21` | `low20` again (6 of 8 on first40) | 82%, 100% | 8 of 8 | 8, met |
| `low23` | crouches and walls (`low18`) | 94%, 99% | 8 of 8 | 8, met |
| `line18` | straight line | 95%, 95% | 12 of 12 | 11, met |
| `walk42` | turning walks | 54%, 58% | **9 of 12** | 10, **not met** |

**Turning walks: no setting mends them.** 96 fast flights each on `walk41`'s cases, 53% as it is. Give or take 10 points:
- Turning after a loss at 60, or looking round at 90 deg/s: 52%, 53%. The quick turn at 80: 49%. Any turn up to 90: 54%. Forward up to 3.2 m/s: 52%. All together: 45%.
- Without the shoulders: 52%.
- Taken for the wearer at a trust of 3, 2: 50%, 56%. Known by place for 40 s: 53%, also with 2.2 m/s: 53%, with trust 2.5: 56%. A look of 12 s: 55%.
- Backing away at 2 m/s: 52%. Following at 3.0 m: 45%.

**What goes wrong in them**, 28 bad flights of 72: in 19 the wearer was further than 3.2 m away for over 10 s, up to 19 m, after turning round and passing the drone. Of those 19, the drone had not yet found them once in 6; in 9 it had them in plain view for over a second without taking them; in the rest it found them late or was slow to close. In 16 the height was off at the end. Nobody was let go of for good. How near it passes over them: [[projects/drone/problems/F22-in-turning-walks-the-drone-passes-less|F22]].

## Record

- Gazebo: `sim/flights/takeoff/low21`, `low22`, `low23`, `line18`, `walk42`. The sweeps can be flown again with `tools/fast_sim/fly.py`, seeds 100 to 107, build of commit 8d89296.

## Leads to

[[projects/drone/problems/F20-the-drone-comes-on-too-fast-when|F20]], [[projects/drone/problems/F22-in-turning-walks-the-drone-passes-less|F22]]
