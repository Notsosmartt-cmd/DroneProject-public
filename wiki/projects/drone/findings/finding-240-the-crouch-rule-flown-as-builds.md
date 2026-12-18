---
title: >-
  Finding 240: The crouch rule flown as builds first30 to first34
category: projects
tags: [drone, finding, audit]
node: finding
id: 240
number: 240
status: recorded
sources:
  - "conversation"
created: 2026-12-18T20:25:22Z
updated: 2026-12-18T20:25:22Z
summary: >-
  The crouch rule flown as builds first30 to first34
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-18
---

# Finding 240: The crouch rule flown as builds first30 to first34

## What was found

The rule of [[projects/drone/findings/finding-239-the-drone-came-down-on-a|finding 239]] (`visual_height_upright`, off by default) flown build by build, all on 2026-12-18. The marks were fixed before the first flight: crouch and wall flights 8 of 8, straight line 11 of 12, walks with turns 10 of 12.

| Build | Crouch and wall | Straight line | Walks with turns |
|---|---|---|---|
| defaults, rule off | `low1` 2 of 8, `low5` 0 of 4 | `line3` 11, `line4` 12 | `walk17` 11, `walk29` 10 |
| first30 | `low7` 6 | not flown | not flown |
| first31 | `low8` 8 | `line8` 8 | not flown |
| first32 | `low9` 8 | `line9` 12 | `walk34` 8 |
| first33 | `low10` 5 | not flown | `walk35` 7 |
| first34 | `low11` | `line11` | `walk36`; rule off `walk37` |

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

**15:25: first33: `walk35` 7 of 12 and `low10` 5 of 8, neither met.** All twenty flights steady.

- **The change from first32 to first33 is not what cost the crouch flights:** replayed, the two builds give the same height in all eight. So first32's 8 of 8 was partly luck, and one set of eight does not prove a build.
- **low_7, the dangerous one: 0.73 m away, 0.29 m over the head.** The wearer stepped behind the 1.2 m wall 2.46 m from the drone; the wall's edge read 4.86 m and the drone came on at 1.7 m/s for the second the rule waits. Their width said 2.43 m all along.
- **low_3 and low_4, 1.55 and 1.58 m up, mark 1.6.** In low_3 about 0.35 m of height error was left in the crouch. In low_4 the wearer walked while crouched and was taken for upright again after half a second. Sixteen settings of the rule were replayed: none helps both.
- **walk35:** in flights 4, 6 and 12 the rule raised the height error by 0.02 m at most, so those misses are not its doing; in 9 and 11 it added 0.15 and 0.20 m. Flight 12 lost the wearer for good after a climb out of their way.

Build `shirt_node_first34` (1,104 checks): the width's distance is believed at once when it is under 0.55 of the feet's, and after a sudden loss the drone keeps 0.25 m higher for at least 10 s. Over 130 recorded flights the first would act on 28 pictures at walls and crouches, the width right in all of them, and on 28 of 78,029 others, a moment's braking. The second has not been tried on anything yet.

**17:29: first34: `low11` 7 of 8, not met.** All eight steady after seven disturbed tries. `line11`, `walk36` and `walk37` were not flown. The miss is low_4, with two causes:

- **1.53 m up (mark 1.6) is the test's fault.** In low_4 the first crouch, 63 to 69 s, is on the way, 8.8 to 13.6 m out; the solid ground lay from 15 m on, so the legs showed through. The same holds for low10's 1.58 m. The ground now lies under every crouch (`takeoff_case.py`); the other crouch flights get the same ground as before.
- **The wearer lost for good is real.** At the second crouch, 0.8 m down over solid ground, the drone rose from 2.2 to 3.3 m in seven seconds while the autopilot's height stayed at 1.9 m and the picture's height was held; somebody 0.9 m tall and 2.5 m away then leaves the picture at the bottom. It looked round for 30 s and gave up. The distance was right all along. `low7` (first30) lost them at the same crouch.

## Record

- Cases and marks: `tools/one_button/cases/low7.json` to `walk37.json`; flights in `sim/flights/takeoff/`. Replay: `tools/one_button/height_replay_node.cpp`.

## Leads to

[[projects/drone/problems/F21-the-height-from-the-picture-locks-up|F21]], [[projects/drone/problems/F20-the-drone-comes-on-too-fast-when|F20]], [[projects/drone/findings/finding-242-shoulders-give-the-distance-and-a|finding 242]]
