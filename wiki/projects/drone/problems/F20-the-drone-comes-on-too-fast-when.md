---
title: >-
  F20: The drone comes on too fast when the wearer stops, and climbs away
category: projects
tags: [drone, problem, follow]
node: problem
id: F20
area: follow
status: in-progress
track: software
found_in: F18
sources:
  - "conversation"
created: 2026-12-17T01:44:03Z
updated: 2026-12-17T18:40:00Z
summary: >-
  The drone comes on too fast when the wearer stops, and climbs away
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-17
---

# F20: The drone comes on too fast when the wearer stops, and climbs away

## Problem and evidence

In `walk8` 26 of 38 climbs began with the wearer stopped or turning round, the distance read right to 0.11 m: the drone itself still came on at 1.0 to 1.5 m/s ([[projects/drone/findings/finding-221-with-a-wearer-who-walks-the|finding 221]]). Up there it loses them and needs some 4 s to find them. When they then walk back at it, it goes up and they pass under it.

## Fix

To be compared on the recordings first, then flown one at a time:

1. Slow down sooner: less of the wearer's own speed matched near the set distance, braking from the first sign that they stop.
2. Back away in front of a wearer who walks at it (it can do 2 m/s, they walk 1.3) and keep the climb for when that is not enough.
3. The climb counts the drone's own speed with the way it needs to stop, as tried in `walk7`, but goes up without asking once the wearer is really near and coming. Without that last part two passes were only 0.36 and 0.73 m over the head (`cross_first11`).

## Test and pass mark

The twelve walking paths, the marks of `tools/one_button/cases/walk1.json` (11 of 12). On the walk-back course never less than 1.0 m over the head. The ordinary course in range as before (76 to 84%).

## History

- Found 2026-12-16, 20:45, from `walk8`.
- 2026-12-16, 21:40: **a bench for it**, `tools/audit/approach_bench.cpp`: the node's own follow, limiter and climb classes against a wearer on one line, 900 tries in 0.2 s. The drone's answer to a speed, fitted on 24 flights: 0.25 s late, then a lag of 0.5 s. With today's settings it shows what the flights showed: more low passes with the right distance (66%) than with the short one (35%), and fewer needless climbs (21% against 76%).
- Some 80 settings compared. 12 paces to turn and come (0.6 to 1.5 s to turn, 0.8 to 1.4 m/s), 15 tries each:

| | Turns and walks back: climbs, under 1 m over the head | Stops: climbs | Corner: climbs | Stands, then comes: climbs, under 1 m |
|---|---|---|---|---|
| As it is | 91%, 66% | 21% | 8% | 85%, 38% |
| The drone's lag taken out when slowing (`approach_lead` 1) | 84%, 50% | 0% | 0% | 68%, 10% |
| That at 1.5, follow gain 1.2, backing away at once (`approach_back_away`), no head start for the fade | **66%, 18%** | **0%** | **0%** | **26%, 0%** |

- No help, left out: a harder brake limit, other closing limits, an earlier or wider climb (more needless climbs), a climb at once when near, backing away while climbing.
- What is left is somebody who turns round in 0.6 s and strides back: 48% under 1 m over the head. At a turn of 1.0 s 8%, at 1.5 s none.
- Built (`node/src/control/approach.hpp`, `shirt_node_first13`, 1,001 checks). Flying: `walk9`, `cross_first13`, `norm_first13`.
- 2026-12-16, 21:37: `walk9` stopped after three flights. Flight 1: the height locked up, not this change ([[projects/drone/problems/F21-the-height-from-the-picture-locks-up|F21]]). Flight 2: **the drone rocked**, its speed swinging by 0.55 m/s (0.32 in `walk8`), 54% in range against 94%. Cause: the nearest foot swings with the steps, the distance with it (0.08 m every 0.77 s), and the firm braking answered each step. The bench had no steps; with them it shows the same ratio.
- Now differences under 0.4 m/s are left alone and the wearer's speed is taken over whole steps. Bench, with steps: low passes 72% to 20%, needless climbs at a stop 21% to 3%, rocking 0.13 to 0.15. Flying: `walk10`, `cross_first14`, `norm_first14`.
- 2026-12-16, 21:48: `walk10` stopped after two flights, still rocking (0.55 to 0.57 m/s). **The test was at fault:** since `walk1` the simulated walker stood still for 0.3 s at every point of a circle, every 1.6 s, and the drone followed the stops. It now walks round bends under 60 degrees without stopping. The circles, the figure of eight and the wandering of `walk1` to `walk8` were flown with the stops, so their shares in range are not comparable with later ones. Flying: `walk11` (the new settings), `walk11_base` (those of `walk8`) with the same walker, and the two courses.
- 2026-12-16, 22:17: **`walk11` stopped, 2 of 6: the circles good, every path with a turn-round not.** `walk_04` traced against the truth: 1 s after the wearer stopped the drone had braked 1.9 m away and was starting to back off, and then it climbed, lost them, and they walked under it. Backing away would have held about 1.8 m.
- **What set the climb off: a person turning round looks much wider for a moment** (0.95 m for 0.55, arms and stride from the side). The width said 1.2 m for 2.2, the distance carried on with it read 0.4 m short, and the climb's own check asks for widening too, so all of it said "rushing". The bench had no such thing; with it, it shows the flight: 98% climbs at a turn of 1.5 s.
- Four changes, build `shirt_node_first16`, 1,015 checks:
  1. A sudden widening while the feet still show means they are turning round, and comes before they have stopped: brake firmly (`approach_turn_wider` 0.3, 1 m/s backwards asked for 0.7 s).
  2. The width is not believed for 1 s after it was off (`range_carry_mistrust`). Alone this made the low passes worse (21% to 47%): the false alarm had also made the drone brake.
  3. The climb counts the wearer's own speed, 0.4 s ahead, after the backing away (`escape_own_brake_m_s2` 4, `escape_lead_s` 0.4).
  4. Seen again from the lower height it stays there (`escape_stay_low`); it went up from 2.6 to 3.5 m first.

| Bench, with the widening | Before | With the four |
|---|---|---|
| Turns in 1.5 s and walks back: climbs, in range | 98%, 52% | **1%, 88%** |
| Turns in 0.6 to 1.5 s: climbs, under 1 m over the head | 86%, 21% | **32%, 1%** |
| The same if a person looks no wider when turning | 61%, 17% | 53%, 21% |
| Only stops: climbs | 51% | 0% |

- The third line is the caution: how much a real person widens is not measured. Without the widening the gain at a turn-round is gone, and it is no worse than before.
- Queued behind `join1`: `walk12`, `cross_first16`, `norm_first16`.
- 2026-12-16, 22:45: **`walk12` stopped after four flights.** The two circles good (88 and 93% in range). On the two paths with turn-rounds the climbs fell from 5 and 7 (`walk8`) to 1 and 2, and from 64 s on `walk_04` never lost the wearer again. In range only 41 and 42%: now the drone backed away too far, to 5.5 m. Traced:
  1. A retreat could only be ended at 2 m/s2, while a forward speed is braked at 4; with the drone's lag it ran on for some 2 m.
  2. Flying back, the distance reads up to 0.7 m short (the distance carried on lags, and the height sinks).
  3. In every recorded set the feet read 0.10 to 0.28 m short in the middle (over 50,000 pictures), so the drone stands that much too far off ([[projects/drone/problems/F11-the-follow-reads-the-wearer-0-3-m|F11]]).
- Changed (`shirt_node_first18`, 1,022 checks): `max_unback_accel_m_s2` 4, `approach_lead_out` 1, `approach_back_away` 0.8, `approach_turn_keep_s` 1.0, `range_feet_offset_m` 0.30 for 0.15. The bench with effects 2 and 3 in it: a turn in 1.5 s and back, 82% in range, 1% climbs, no low pass; turns of 0.6 to 1.5 s together 29% climbs, 1% low.
- `range_feet_offset_m` is fitted on the simulated figure and the detector's boxes of it. To be checked on the real drone before it is believed there.
- Flying: `walk13`, then `join3`, `cross_first18`, `norm_first18`.
- 2026-12-16, 23:05: **`walk13`, five flights scored before it was stopped:**

| Path | `walk8`: in range, climbs | `walk13`: in range, climbs |
|---|---|---|
| 01, 02 circles (the walker changed in between) | 96 and 94%, 0 | 94 and 91%, 0 |
| 03 to and fro across the front | 52%, 5 | **76%, 1: good for the first time** |
| 04 to and fro across the back, brisk | 26%, 7 | 69.3% (mark 70), 3 |
| 05 away and back | 48%, 3 | 63%, 2 |

- 05: the wearer stopped, the drone came to 1.05 m and read 2.6 m, and they walked under it, 0.47 m over the head. With the feet out of view they were taken to walk on as before, and their width was not believed just then. Now they are taken to come to a stand within 0.5 s (`range_carry_slowing_s`), and the head's row counts again, by how near they are (`range_carry_head_err_m` 0.15). On the recordings, the wearer at 0.6 to 1.3 m: too far by up to 1.5 m in the worst tenth before, 0.7 m now; far readings hardly change. `shirt_node_first19`, 1,024 checks; flying: `walk14`, `join4`, `cross_first19`, `norm_first19`.
- 2026-12-17, 00:20: **`walk14`: 9 of 12 good under the owner's new mark (recovery), 3 of 12 under the old one.** Losses 33 (`walk8`) to 11. Left:
  - 06: the wearer stopped, the drone braked, then crept up again (the distance carried on read 2.2 for 1.7), and they came back: 0.24 m over the head. Now no speed towards them once the feet have been out of view for 0.5 s (`approach_needs_feet`); out of view they are nearer than the set distance anyway.
  - 09: a turn-round that began only after the feet had left the picture: the width said 1.4 m for 2.2, it climbed, and the turn after the loss went 330 degrees away from them (it took the climb to mean they had passed under). The full turn is now only for a wearer last read within 1 m (`lost_under_within_m`). The widening itself, unseen with the feet out of view, is not solved.
  - 12: 10.6 s too far, against 10.
- Build `shirt_node_first20`, 1,024 checks. Queued after `join4` and the two courses: `walk15`, `join5`, `cross_first20`, `norm_first20`.
- 2026-12-17, 02:20 ([[projects/drone/findings/finding-229-the-approach-settings-of-walk15-hold|finding 229]]): **`walk15` 9 of 12, `join5` 11 of 12, `cross_first20` over the wearer once (1.46 m spare, against all six before), `norm_first20` 70 to 80%. The approach settings are now the defaults** in `sim.conf`, `bench.conf` and the profile, and on the Pi. Left: two faults in the look round after a loss (flights 6 and 8), fixed in build `shirt_node_first21` behind `look_on_after_turn` and `find_again_deg_s`, to be judged on `walk17` and `cross_first22`. Flight 3's miss is the height mark catching a needed climb 13 s before the end.
- 2026-12-17, 05:05: with the noise on, walk16 10 of 12, join6 12 of 12. walk16 flight 4 (brisk to and fro) passed 0.66 m over the head: the climb was asked at 1.15 m while the carried distance read 0.5 m long. walk18 tries `escape_lead_s` 0.6 on the six nearest paths ([[projects/drone/findings/finding-229-the-approach-settings-of-walk15-hold|finding 229]]).
- 2026-12-17, 06:55: walk17 11 of 12 with the look-round keys, cross_first22 never over the wearer: `look_on_after_turn` and `find_again_deg_s` 40 adopted. `escape_lead_s` 0.6 (walk18) moved the fault, not fixed it: stays 0.4. The late climbs come from the carried distance (F18); walk19 tests the fix ([[projects/drone/findings/finding-229-the-approach-settings-of-walk15-hold|finding 229]]).
- 2026-12-17, 07:50: the defaults now hold walk17's keys (11 of 12). The keep-coming idea for the late climbs failed (walk19, 9 of 12); F18 keeps it ([[projects/drone/findings/finding-229-the-approach-settings-of-walk15-hold|finding 229]]).
- 2026-12-17, 13:40: the chase limited (walk24 1.8 m/s: 9 of 12; walk25 2.1 m/s: 11 of 12, as walk17): not adopted. The near-trigger tries before it (walk20 to walk23, 7 to 9 of 12) were rejected too ([[projects/drone/findings/finding-229-the-approach-settings-of-walk15-hold|finding 229]]). walk_06, the wearer walking straight back at the drone, is the one that still fails.
