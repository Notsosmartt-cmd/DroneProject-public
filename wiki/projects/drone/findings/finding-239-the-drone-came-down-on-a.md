---
title: >-
  Finding 239: The drone came down on a wearer who crouched: the height from the picture believed every small step
category: projects
tags: [drone, finding, audit]
node: finding
id: 239
number: 239
status: recorded
sources:
  - "conversation"
created: 2026-12-18T08:43:13Z
updated: 2026-12-18T08:43:13Z
summary: >-
  The drone came down on a wearer who crouched: the height from the picture believed every small step
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-18
---

# Finding 239: The drone came down on a wearer who crouched: the height from the picture believed every small step

*2026-12-18, from 03:20 EST. Simulator, the drone's own model with the measured faults, the early take-off and the follow as in line3, build `shirt_node_first26`. The last test of [[projects/drone/problems/F21-the-height-from-the-picture-locks-up|F21]], owed before its rule went on the drone; the rule was already in `bench.conf`.*

## Corrected, 2026-12-18, 05:30: the crouch flights do not show a crouch

**The four crouch flights of `low1`, `low3` and `low4` say nothing about crouching.** The wearer was sunk into the ground to look shorter, but the simulator's ground is half see-through (its colour has an opacity of 0.5) and hid nothing. The box kept its shape (logarithm of height over width 1.11 standing, 1.12 sunk by 0.6 m; legs really hidden take a third off). The drone saw a whole person standing in a pit and held 2 m over their feet, as it should: lowest 1.41, 1.38, 1.23 and 1.14 m against 2 m less the sinking, 1.5, 1.3, 1.4 and 1.2.

What stands: **the wall flights** (a solid wall; the shape falls from 1.1 to 0.3 to 0.7 there), so the second fault below is real; and that the old guard lets a real crouch by in small steps, which the unit test and the replay with a drawn crouch show, but no flight has yet.

The rule as flown also failed on its own: in `line6` (the straight line, nobody crouching) 2 of the first 4 were good, against a mark of 11 of 12, and the set was stopped. It raised a false alarm 1 to 3 times a flight, because the autopilot's own height slipped by up to 0.15 m in two seconds. Now their shape must change too: a barometer, the pitch and the distance leave it as it is, turning round leaves the height they show. Replayed over 41 flights in which nobody crouched: 1 false alarm for 89.

**05:54, the crouch flown properly: the fault is real.** `low5` is the same four crouch flights on today's defaults (build `shirt_node_first30`, the new rule off) over solid ground. First the check that failed before: their shape must lose what a crouch takes off.

| Flight | Down by | Shape lost, of a true crouch's | Lowest, mark 1.6 m | Nearest, mark 1.0 m |
|---|---|---|---|---|
| low_1 | 0.5 m | 34%, 29% | 1.32 m | 1.38 m |
| low_2 | 0.7 m | 47%, 41% | 1.15 m | 0.80 m |
| low_3 | 0.6 m | 40%, 35% | 1.22 m | 0.91 m |
| low_4 | 0.8 m | 48%, 47% | 1.51 m | 1.78 m |

**0 of 4.** (In `low1` the shape lost 1 and 2%.) Nobody was touched. Next: `low6`, `line7` and `walk32` with the rule, each flown only if the one before it met its mark (8 of 8, 11 of 12, 10 of 12).

**06:11: `low6` is void.** A Blender scene of the data render, about 15 cores beside the simulator from 05:59 on, froze the pictures for up to 3.3 s. A check of the picture times (`tools/one_button/steady.py`: disturbed is any wait over 0.5 s or under 13.5 pictures a second, whatever the flight did) over the night's sets: `low3`, `low4`, `line6`, `low5`, `pi10`, `walk28`, `walk29` and `line3` are clean; in `low1` low_4 and low_8 were disturbed, not low_7. The set runner now waits for a quiet minute before each flight and flies a disturbed one again. `low7` takes low6's place, the wearer standing 13 s longer before they walk (in low3 and low4 they had walked off during the climb in the one flight each that was missed); the marks are the same, and said so in the file before it flew.

**07:21: `low7` (build `shirt_node_first30`, the rule on): 6 of 8, the mark not met.** All eight flights are steady; low_1 was disturbed three times by the render and flown again. Both misses come from the rule itself:

- **low_2, down to 1.35 m** (mark 1.6). The crouch was noticed. Then the autopilot's own height wandered by about 0.6 m in 8 s, and with "higher than believed" left out nothing was left that could tell the drone it was sinking.
- **low_4, the wearer lost for good.** Out of view for over a second, they counted as not upright; standing still they never counted as upright again, though the picture was right and the autopilot 0.5 m off. The distances were wrong with the height. At the next crouch the low head, taken for a standing person's, read 1.2 m for 2.1, and the drone climbed out of their way and over the top of its view.

Build `shirt_node_first31` (1,086 checks): seen anew, they are upright when their width fits their height for a second and they seem no more than a quarter short; while they are not upright, how tall they seem just after is the measure of sinking, with their width over their height as a second witness, and the drone goes up by it, at most 0.15 m/s and 1 m in all; a crouched head gives no distance.

Replayed with the node's own code (`tools/one_button/height_replay_node.cpp`, the paths as flown) over 38 flights in which nobody crouched (`line6`, `walk29`, `pi10`, `turn1`): the drone would be over 0.6 m too high in 2 of them, against 16 with first30 and none with the rule off. In the crouch flights of `low5` and `low7` it would sink 0.37 m at most before the landing, against 0.81 m. The price: behind a wall up to 1 to 1.5 m too high. `low8`, `line8` and `walk33` take the places of low7, `line7` and `walk32` (not flown), with the same marks.

**09:42: `low8` (first31): 8 of 8, met. `line8`: 8 of 12, the mark of 11 not met.** `walk33` was not flown. The rule stays off.

- **`low8`**: never under 1.72 m, never nearer than 1.70 m, the wearer kept in all eight. The price is there too: up to 4.9 m high in low_5.
- **`line8`**, two misses in ten steady flights; line_06 and line_12 were disturbed by the render five times each and have no result.
  - **line_04 is a fault of the test.** GO had to be pressed twice, the wearer walked off at a fixed time, and the drone began the chase about 12 m behind at 1.4 m/s: too far for 16.2 s, mark 10. Seven of the ten flights needed the second press.
  - **line_08 is a real miss**: 2.39 m up in the middle of the last 20 s, mark 2.3. Close by, the wearer's feet leave the picture, the picture then gives no height, and the autopilot's height fell by 0.5 m in three seconds. That happens on the defaults too (2.48 m in `line4` flight 8, 2.33 m in `line3` flight 8, both within the marks). The rule made it worse: after every such gap it waited a second before it took the picture's height again.

Replayed over 108 flights: in 72 without a crouch or a wall the drone would be over 0.6 m too high in 5 with first31, and in none with the rule off; three of the five were good flights of `line3` and `line4`. Build `shirt_node_first32` (1,089 checks) waits 0.3 s: 1 of 72. The crouch and wall flights replay the same (0.56 m low at worst, against 0.54).

`low9`, `line9` and `walk34` fly it, with the same marks. In `line9` the wearer sets off at 60 s of the simulator instead of 45, once the drone is up after one press or two. `line8`'s result stands as it is.

**12:56: first32: `low9` 8 of 8 and `line9` 12 of 12, both met; `walk34` 8 of 12, the mark of 10 not met.** The rule stays off. All 32 flights are steady; ten disturbed tries of walk34 were flown again, and the PC stopped once in between ([[projects/drone/problems/S9-programs-crash-on-this-pc-under-load|S9]]), with no flight lost. The same twelve walks on the defaults: 11 (`walk17`) and 10 (`walk29`).

| Missed | What happened | The rule's doing? |
|---|---|---|
| walk_06 | 3.41 m up in the middle of the last 20 s | misses on the defaults too ([[projects/drone/problems/F20-the-drone-comes-on-too-fast-when|F20]]); the rule added up to 0.87 m here, against 0.25 without it (replayed) |
| walk_09 | 2.34 m up, mark 2.3 | yes, 0.50 m too high against 0.19 |
| walk_11 | 2.35 m up, mark 2.3 | in part, 0.40 m against 0.28; the defaults came to 2.24 and 2.29 m |
| walk_12 | too far for 16.2 s, mark 10 | no: it climbed out of their way and they were out of sight for 14 s |

The fault: the drone climbs out of the wearer's way, loses them for a moment, and sees them anew from above, as wide as if they crouched. The look-out for sinking starts from that, and the drone's own descent then passes for sinking. Build `shirt_node_first33` (1,091 checks) does not look for sinking while the drone climbs or comes down faster than 0.3 m/s. Replayed over 140 flights: walk_09 0.19 m too high, walk_06 0.34, walk_11 0.35; the crouch and wall flights replay the same. Leaving the look-out away after every gap was tried and not taken: the crouch flights then sink further (12 of 43 by over 0.4 m, against 7).

Next: `walk35`, `low10` and `line10`, the same flights and marks on first33; all three must meet their marks.

## What was found (as written before the correction)

**The fault.** In `low1` the wearer walks 12 m, stands, and crouches twice by 0.5 to 0.8 m (low_1 to low_4), or stands behind a wall that hides the legs (low_5 to low_8). In the first two crouch flights the drone came down to **1.41 and 1.38 m** true height, mark 1.6 m. It touched nobody in those and stayed 1.8 m or more away. The whole set: **2 of 8**.

| Flight | Lowest | Nearest | |
|---|---|---|---|
| low_1 to low_4, crouching 0.5 to 0.8 m | 1.41, 1.38, 1.23, 1.14 m | 1.79 to 2.16 m | all four under the mark |
| low_5, low_6, walls 0.8 and 1.0 m | 1.73, 1.82 m | 1.17, 1.16 m | good |
| low_7, a 1.2 m wall half a metre before them | 1.75 m | **0.04 m, 0.16 m over the head** | would have touched them |
| low_8, a 0.9 m wall and a crouch | 1.61 m | 0.78 m | too near |

**The second fault, worse: hidden legs read as distance.** The wall's top passes for the feet. Feet and height then both say about twice as far (4.0 m for 2.2), agree with each other, and the drone moves in. The width said it right, until it was learned anew from the false distance (0.56 m to 1.2 m) and was lost too.

**Why.** The picture gives the drone's height by taking the wearer to be 1.72 m tall. Somebody 0.5 m shorter looks like a drone 0.8 m higher. The old guard asked the wearer's width only about steps over 0.6 m. A crouch takes about a second and the estimate follows within one, so no single step was that large.

**What does not help.** Asking the width about every step: side-on somebody is narrower, and a crouch then fits. Replayed over 31 flights the crouch still brought the drone down by 0.4 m in the middle, 2 m at worst. Nor does keeping a fast change as their share of their height (0.5 m in the middle).

**The rule now built, the height's half** (`visual_height_upright`, `node/src/control/upright.hpp`, off by default): "higher than believed" counts only from a wearer known to be upright. They stop being so when 13% of their seeming height goes within about two seconds, or when they were out of sight for a second. They are again when they walk over 0.6 m/s for a second, rise as suddenly, or, seen anew, are as tall as they should be for a second. "Lower than believed" always counts, since it only sends the drone up.

Replayed (`tools/one_button/height_replay.py`, the drone's path as flown): in the crouch and wall flights flown by then the drone would be at most 0.31 m low, 0.82 with the present rule. The price: while a wearer stands still after such a loss a sinking barometer is left uncorrected and the drone sits too high, by over 0.6 m for 11% of the time against 1%. The flights decide.

**The distance's half** (build `shirt_node_first28`, the same key): while they are not known to be upright the nearer of the feet's and the width's distance counts and no width is learned. Walking makes them upright only if their width fits their height, and a width far too great for their height for a second raises the doubt as well, for legs hidden little by little.

## Record

- `tools/one_button/cases/low1.json` (marks in the file), flights in `sim/flights/takeoff/low1/`.
- 04:50: **`low3` (low1 with both halves, build `shirt_node_first28`): 7 of 8, the mark not met.** What was dangerous is gone: never under 1.73 m (1.14 before), never nearer than 1.84 m (0.04 before). The miss is low_7: the wearer went behind the 1.2 m wall while the drone was still 7.7 m off; only head and shoulders showed, the shirt check could not tell, and the drone looked round, held its place and went to Hold. The rule never came into it there. The price: it hung back, too far for 17 to 47 s at a time in five flights. Mostly because feet and height did not agree about a crouching wearer, which left no distance at all. The width's distance was right all that time (0.92 to 1.00 of the true one in the middle of each flight).
- 04:53: build `shirt_node_first29` (1,075 checks): when the two do not agree, the width's distance counts. Flying: `low4` (low3 again), `line6` (line3), `walk31` (walk17). Adopted if low4 passes 8 of 8 and the other two are no worse than the defaults (line3 11 of 12; walk17 and walk29 11 and 10). `low2`, `line5` and `walk30` were written for earlier builds and not flown.
- 05:17: **`low4`, the same eight on `shirt_node_first29`: 7 of 8 again, the mark not met.** Never under 1.77 m, never nearer than 1.35 m. The miss, low_6, is low3's in another flight: the wearer behind the wall while the drone was still 7.5 m off, then Hold, 2.4 m up; the rule never came into it.
  - The distance is there again, but the crouch flights are clumsier than without the rule: lost 5 to 13 times each against once, up to 4.1 to 4.6 m high. While "higher than believed" is not believed, a sinking barometer lets the drone rise (2.8 m in low_4), its feet distances then read short, it backs off, climbs out of the way and loses them.
  - Not taken: the height from the feet's row and the width's distance. It is right for a crouch seen from the front or the back, but side-on they are narrower, it reads too high, and the drone would come down on them again.

## Leads to

[[projects/drone/problems/F21-the-height-from-the-picture-locks-up|F21]], [[projects/drone/problems/S28-the-one-button-take-off-has-only|S28]], [[projects/drone/problems/H12-the-take-off-settings-and-the-radios|H12]]
