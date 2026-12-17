---
title: >-
  Finding 229: The approach settings of walk15 hold on every set and are adopted
category: projects
tags: [drone, finding, audit]
node: finding
id: 229
number: 229
status: recorded
sources:
  - "conversation"
created: 2026-12-17T07:29:08Z
updated: 2026-12-17T21:05:00Z
summary: >-
  walk15 9/12, join5 11/12, cross_first20 over the wearer once with 1.46 m spare, norm_first20 70-80%: the approach settings are now the defaults; two look-round faults found (flights 6 and 8)
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-17
---

# Finding 229: The approach settings of walk15 hold on every set and are adopted

## What was found

On build first20 (2026-12-16/17, all in Gazebo, the camera as mounted), the approach settings of [[projects/drone/problems/F20-the-drone-comes-on-too-fast-when|F20]] passed or improved on every set they were flown in:

| Set | What | Result | Before |
|---|---|---|---|
| walk15 | 12 walking flights through take-off and hand-over, judged on recovery | 9 of 12 good, no touch, never with the other person | walk14 9 of 12 (other flights) |
| join5 | 12 take-offs with detection on together | 11 of 12, never over anyone | join4 11 of 12, one pass 0.95 m over the head |
| cross_first20 | 6 courses with the wearer walking at the drone | over them once, 1.46 m to spare; 5 never over them | cross_first12: over them in all 6, 0.23 to 1.45 m |
| norm_first20 | 6 normal courses, 100 s | 78 to 80% in range with GPS, 70 to 72% without; nearest 1.64 m, no climb | norm_first12 76 to 78% |

The three walk15 flights that missed the mark:

- **Flight 3 (to and fro in front).** The climb at 115 s was needed: true gap 1.88 m, the wearer coming at 0.9 m/s, 1.10 m 3 s later. Unseen, the drone came down to 0.6 m over the goal height (2.6 m, by design: they may be under it) and found them again at 126 s, 2 s before the flight ended. The height mark (median of the last 20 s) caught the climb. Not a fault; left as it is.
- **Flight 6 (away and back, behind).** After each of two needed climbs (least true gaps 0.21 and 1.04 m) the slow look round at 20 deg/s took 160 and 121 degrees (8.6 and 6.5 s) to find them: too far 10.8 s against 10.
- **Flight 8 (stop and go along one side).** Lost on the left, the quick turn went 146 degrees left; the slow look that followed turned right and went 290 degrees, finding them 61 degrees past where the quick turn stopped: 18 s lost.

Both look-round faults have a fix in build first21, off by default: `look_on_after_turn` (the slow look goes on the way the quick turn went) and `find_again_deg_s` (its own speed, 40 deg/s; the look after the take-off stays at 20).

## Record

- 2026-12-17, 02:20 to 02:45: the keys flown in walk15 were written into `node/config/sim.conf` and `bench.conf` (block "Adopted 2026-12-17"), with the take-off keys of join1 to join5 (`approach_min_height_m` 1.6, `announce`); the goal's limits in `sim/flight_profile.json` (`near_limits`: follow_gain 1.2, follow_fast_window_s 0.77, range_feet_offset_m 0.3, escape_lead_s 0.4). `flight_profile.py --check`: all in step.
- 02:30: the Pi's copy brought in step (`pi_node_sync.sh`, built there, 1,024 checks, 0 failed; `--check-pi` in step). The two take-off keys were added after the sync; the Pi is synced again after pi9.
- The real camera's noise is on in every simulated picture from now on (`sim_noise_sd = 1.5` in `sim.conf` only; [[projects/drone/problems/S5-the-cameras-noise-is-not-measured|S5]]).
- Results: `sim/flights/takeoff/walk15/`, `join5/`; `tools/audit/results/follow_places/cross_first20.json`, `norm_first20.json`; clearance by `tools/audit/gap_score.py`.
- Queued to check the defaults and the noise: pi9 (the same flights on the real Pi), the S26 pair ([[projects/drone/problems/S26-reproduce-moving-camera-foreground-crossing-on-the|S26]]), walk16, join6, cross_first21, norm_first21; then walk17 and cross_first22 with the two look-round fixes (build first21).
- 02:31 to 02:49: **pi9, the same flights with the program on the real Pi** (its own `bench.conf` with the new defaults, the PC playing the camera): 5 of 6 good; 15 pictures a second all through, never throttled, 39 C. The miss (pi_walk_05): a needed climb (1.49 m over the head), 147 degrees (8 s) of slow looking round, and a second climb 0.3 s before the end; the faster look of build first21 is aimed at the middle part. `sim/flights/takeoff/pi9/`.
- 02:50: the Pi synced again (build with the two look-round keys, off; the take-off keys in `bench.conf`), then a diff backup of its card (549 MB, logged ok).
- 02:28 to 04:57: **the defaults and the camera noise checked** (build first20, `sim_noise_sd` 1.5 on):

| Set | Result | Before (no noise) |
|---|---|---|
| walk16 (walk15's paths) | 10 of 12 good, no touch, never with the other person; 14 losses, found again after median 0.7 s, 90% within 8.7 s, 2 over 8 s | walk15 9 of 12; 11 losses, 90% within 11.0 s, 3 over 8 s |
| join6 | 12 of 12 | join5 11 of 12 |
| cross_first21 | over the wearer twice, 1.47 and 1.73 m to spare; 4 never over them; nearest over the ground 1.09 m in those | cross_first20: once, 1.46 m |
| norm_first21 | 78 to 79% in range with GPS, 70 to 71% without; nearest 1.64 m; no climb | norm_first20 the same |

  The two walk16 misses. **Flight 6** (away and back, behind): too far 11.9 s against 10, the slow look after a climb again (walk17 tests the fix). **Flight 4** (to and fro behind, brisk, 1.3 m/s): chasing at 2.2 m/s 4.7 m behind, the wearer turned; the drone braked at once and backed at 2 m/s, but the gap fell from 3.2 to 1.15 m in 1.4 s. Its feet out of the picture, the carried distance read 2.10 m while the truth fell from 2.05 to 1.55 m, and the climb was asked at 1.15 m: 0.66 m over the head where the mark is 1.0. walk15 flew the same path well (nearest 1.23 m). Not the noise: the climb's warning (`escape_lead_s`, 0.6 until walk15, 0.4 since) is short for this case. walk18 flies the six nearest paths again with 0.6.
- No loss in these sets is explained by the noise; [[projects/drone/problems/S5-the-cameras-noise-is-not-measured|S5]] is closed.
- 05:05: the queue that was to fly walk17 and cross_first22 never started (its wait for the earlier queue matched its own check). Queued again as one script: walk17, cross_first22, the second S26 pair (seed 16), walk18.
- 05:10: the older queue finished cross_first19 and norm_first19 (build first19, the same keys given on the command line, no noise): crossing never over the wearer in 6, nearest over the ground 0.79 to 1.19 m; normal 1.66 to 1.70 m. Over the three crossing sets (first19, first20, first21) the drone went over the wearer 0, 1 and 2 times in 6, always with 1.46 m or more to spare: going over or passing beside is a coin toss on this course, not a change.
- 05:20 to 06:50: **the look-round fixes and the longer climb warning** (camera noise on):

| Set | What | Result | Before |
|---|---|---|---|
| walk17 | walk16 with `look_on_after_turn` and `find_again_deg_s` 40 (build first21) | 11 of 12; 12 losses, 90% found again within 5.5 s, longest 11.6 s, 1 over 8 s | walk16 10 of 12; 90% within 8.7 s, longest 17.5 s, 2 over 8 s |
| cross_first22 | the crossing course with the same keys | never over the wearer; nearest over the ground 0.98 to 1.11 m | cross_first21: over them twice |
| walk18 | walk16's six nearest paths with `escape_lead_s` 0.6 (build first20) | 4 of 6: flight 4 now good (1.51 m over the head), flight 8 now bad (0.91 m over the head, 10.1 s too near) | the same six in walk16: 4 of 6 |
| S26 seed 16 | the crossing pair again | no time on the wrong person; the second person in the picture with the wearer in 310 frames, covering up to 83% | seed 15 the same |

  **Adopted** in `sim.conf` and `bench.conf`: `look_on_after_turn = true`, `find_again_deg_s = 40`. `escape_lead_s` stays 0.4: 0.6 moved the fault from one flight to another.
- The one walk17 miss is flight 6 again: 0.52 m over the head and 12.1 s too far. Its three climbs were asked with the carried distance 0.2 to 0.7 m long (1.87 m read, 1.14 true; 1.94 read, 1.28 true), as in walk16 flight 4. The cause is in [[projects/drone/problems/F18-in-the-hover-the-camera-looks-12|F18]]'s carried distance: out of the feet's sight the wearer is taken to stop within 0.5 s (`range_carry_slowing_s`), but somebody who comes at the drone never shows their feet again. Build first22 adds `range_carry_keep_coming` (only the part of their walk not towards the drone slows; in the new check 0.40 m long becomes 0.23 m; 1,034 checks, 0 failed). walk19, cross_first23 and norm_first23 test it.
- 06:50 to 07:45: **`range_carry_keep_coming` rejected.** walk19 (walk17 with it, build first22): 9 of 12; 30 losses (walk17: 12), 90% found again within 6.5 s; flight 5 passed 0.08 m over the head (0.27 m over the ground), flight 6 0.32 m, flight 9 too far 19.3 s. cross_first23: never over the wearer, nearest over the ground 0.79 to 1.22 m; norm_first23: nearest 1.62 to 1.74 m, no climb. Keeping their speed towards the drone made it worse, not better: the switch stays off (the default) and is not in any config. The late climbs of walk16 flight 4 and walk17 flight 6 remain open on [[projects/drone/problems/F18-in-the-hover-the-camera-looks-12|F18]]; the next idea has to be judged on flight 5 of walk19 as well.
- 07:50: the Pi brought in step (build with the adopted look-round keys in `bench.conf`; `--check-pi` in step), then a diff backup of its card (549 MB, logged ok).
- 08:00 to 09:35: **why the climbs come late, and two tries rejected.** Every pass with less than 1.0 m over the head in walk15 to walk19, pi9 and join6 was read out (true gap, height, when the climb was asked). The late ones (walk16 flight 4, walk17 flight 6, walk19 flight 6): asked 0.2 to 0.4 s before the wearer was within 1 m, while they had crossed 2 m about 1 s before; the climb's trigger, `escape_near_m` 0.7, lies inside the 1 m the scorer judges from. walk18 flight 8: held at 2.63 m with the wearer under it for 6 s, 0.91 m over the head (`escape_unseen_climb_m` 0.6 over the held height).
  walk20 (`escape_near_m` 1.2, `escape_unseen_climb_m` 0.8, build first22): 7 of 12, 39 losses. walk21 (1.5 and 0.8): 7 of 12, 57 losses. Climbing earlier everywhere climbs far more often; each climb loses the wearer and lifts the median height (3.6 m in walk20 flight 3), and one pass was still 0.40 m over the head. Both rejected; the defaults stay.
  Next: build first23 adds `escape_carried_near_m`, which widens the trigger only while the distance is the carried one (feet out of the picture), where the late climbs were (1,037 checks, 0 failed). walk22 (1.2) and walk23 (1.5) fly it.
- 10:58: **`escape_carried_near_m` rejected.** walk22 (1.2): 9 of 12, 28 losses, passes 0.62 and 0.35 m over the head. walk23 (1.5): 9 of 12, 48 losses. Off by default and in no config. Across walk15 to walk23 the same defaults scored 9, 10 and 11 of 12: a set of twelve moves by one or two flights from run to run, so a change has to beat 11 clearly to count. Next (the owner's): the chase speed limited, walk24 (`max_forward_m_s` 1.8) and walk25 (2.1), backing away unchanged. Queued with them: the Land switch in PX4 (radio_land) and the straight-line follow set (line1), the owner's first real follow.
- 13:40: **the chase limit, as the owner asked after the late-climb tries: not adopted.** walk24 (`max_forward_m_s` 1.8): 9 of 12, 5 losses. walk25 (2.1): 11 of 12, the same as walk17, 14 losses against 12, the longest 7.0 s against 11.6 s. Both miss walk_06 (away and back, behind: the wearer walks straight back at the drone), walk25 passing 0.23 m over the head as walk17 passed 0.52 m. Not clearly better, so the defaults stay; walk_06's walk-back is F18/F20's open case.
- From 11:57 on: the straight-line follow and the Land switch are in [[projects/drone/findings/finding-237-the-straight-line-follow-and-the|finding 237]].

## Leads to

[[projects/drone/problems/F20-the-drone-comes-on-too-fast-when|F20]] (the defaults; the look-round fixes to be judged on walk17), [[projects/drone/problems/S33-take-off-and-detection-do-not-overlap|S33]], [[projects/drone/problems/S5-the-cameras-noise-is-not-measured|S5]].
