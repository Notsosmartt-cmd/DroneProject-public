---
title: >-
  Finding 249: In turning walks the shoulders cost three flights: side-on for a moment, the wearer read as far away
category: projects
tags: [drone, finding, audit]
node: finding
id: 249
number: 249
status: recorded
sources:
  - "conversation"
created: 2026-12-19T05:34:54Z
updated: 2026-12-19T05:34:54Z
summary: >-
  Turning walks 7 of 12 with the shoulders, 10 of 12 without. Side-on for a moment, the wearer read 3 m away at 1.6, and the drone did not back off as they walked under it. first39 no longer believes such a jump: 9 of 12, mark 10.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# Finding 249: In turning walks the shoulders cost three flights: side-on for a moment, the wearer read as far away

## What was found

The twelve walks with turns, flown with the shoulders and without them, 2026-12-18 and 19. Every flight steady.

| Set | Program | Good | Passed under 1 m over the head |
|---|---|---|---|
| `walk38` | first37: shoulders, weighed height, trust carried on | **7 of 12**, mark 10, not met | 3 (0.32, 0.43, 0.32 m) |
| `walk39` | first38, all of that off, the drone's settings until now | **10 of 12** | 1 (0.27 m) |

Twelve flights a side leave room for chance, but walks 4, 5, 7 and 8 were missed with the shoulders and good without. Both missed walk 6.

**What happens.** In the four closest flights of `walk38` the wearer stops, turns round and walks straight at the drone. It stands, or nearly, 1.3 to 1.9 m from them, and they walk under it: 2.05 m up over somebody of 1.72 m is 0.33 m.

**The shoulders' part, walks 5 and 6.** Turning, they are side-on for a moment; the shoulders close up and read 2.98 and 3.33 m where 1.57 and 1.80 were true, with their feet already below the picture. The follow took them to be walking away (it expected them at 4.5 to 6.5 m), did not back off, and the climb out of their way began 0.1 s before they were 1.0 m away. In walks 4 and 8 they left the picture at the bottom; no such reading there.

**Built, `shirt_node_first39`** (`ShoulderDistance`): with the feet below the picture nobody is further than where its lower edge meets the ground; a reading that has them leave faster than 1.8 m/s is not believed for up to 0.8 s, and they stay where they were, less what the drone came on. Nearer is always believed at once. To go by their box instead was tried first and is worse at walls.

| Replayed, wearer nearer than 3 m: pictures read over 0.5 m too far | before | first39 |
|---|---|---|
| 48 older turning walks (5% error) | 246 of 27,185 | 97 |
| 46 straight lines | 41 of 35,465 | 3 |
| 31 crouches and walls | 26 of 25,577 | 5 |
| `walk38`, shoulders as found in flight | 66 of 2,870 | 60 |

`walk38` gains little in replay: most of its rest are moments without any shoulders let through. 1,223 checks, 0 failed, on the Pi and the PC.

**00:52: `walk40` (first39) 9 of 12, mark 10, not met.** All steady, four and five simulators at once.

| Walk | `walk38` | `walk39`, off | `walk40` | in `walk40` |
|---|---|---|---|---|
| 3 | good | missed | **missed** | too far for 13.9 s: climbed out of their way, lost them below the picture, found them again after 9 s; without the shoulders the same, 13.5 s |
| 4 | missed | good | **missed** | 0.56 m over the head: came back at 2.2 m/s as they stopped and turned, the climb began at 1.0 m |
| 5, 6 | missed | good, missed | good | now climbs in time: 1.23 and 1.54 m over the head |
| 7 | missed | good | good | |
| 8 | missed | good | **missed** | 0.97 m over the head (mark 1.0), too far for 11.7 s (mark 10) |

So the false distance is dealt with; what is left is [[projects/drone/problems/F20-the-drone-comes-on-too-fast-when|F20]] and finding them again after a climb. **No walks with turns on a real flight.** first39 is kept if `line16`, `low16` and `low17` (the flights of `line14`, `low14`, `low15`) are as good as before.

## Record

- Cases `tools/one_button/cases/walk38.json`, `walk39.json`, `walk40.json`; flights in `sim/flights/takeoff/`, with `slots.csv` (two and four at once, problem [[projects/drone/problems/S34-only-one-simulated-flight-runs-at-a|S34]]).

## Leads to

[[projects/drone/problems/F21-the-height-from-the-picture-locks-up|F21]], [[projects/drone/problems/F20-the-drone-comes-on-too-fast-when|F20]]

**Later, 2026-12-19:** on the fast simulator the turning walks are as good with the shoulders as without (53% and 52% of 96 flights each). The 7 of 12 against 10 of 12 above was within chance ([[projects/drone/findings/finding-253-a-passed-set-of-8-or|finding 253]]).
