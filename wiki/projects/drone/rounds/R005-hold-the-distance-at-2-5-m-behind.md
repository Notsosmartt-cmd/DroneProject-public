---
title: >-
  R005: Hold the distance at 2.5 m behind: dead band, slow correction, short fit, feet offset
category: projects
tags: [drone, round, logic]
node: round
id: R005
seq: 5
kind: logic
status: done
prev: "[[projects/drone/rounds/R004-close-follow-at-2-5-m-behind-and]]"
when: 2026-12-09 23:39-23:50
call: rejected as a bundle; two causes found
next: "[[projects/drone/rounds/R006-braking-room-and-a-later-fade-second]]"
sources:
  - "conversation"
created: 2026-12-10T04:39:44Z
updated: 2026-12-10T04:51:58Z
summary: >-
  Hold the distance at 2.5 m behind: dead band, slow correction, short fit, feet offset
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# R005: Hold the distance at 2.5 m behind: dead band, slow correction, short fit, feet offset

← [[projects/drone/rounds/R004-close-follow-at-2-5-m-behind-and|R004]] · [[projects/drone/rounds/rounds|all rounds]] · [[projects/drone/rounds/R006-braking-room-and-a-later-fade-second|R006]] →

**Kind:** logic · **Status:** done · **Call:** rejected as a bundle; two causes found for R006

## What changes and why

[[projects/drone/rounds/R004-close-follow-at-2-5-m-behind-and|R004]] protected the gap at 2.5 m behind and 2 m up, but the distance was inside its band only 65% of the time: the drone sat about 0.4 m beyond the set distance and fell behind when the person set off again ([[projects/drone/problems/F1-the-follows-limits-were-set-for-9|F1]]). The options came from [[references/drone-close-follow-height-and-distance-research|the close-follow research page]] and from measuring the R004 logs. Changes in the node, all behind settings in the profile's near limits:

1. **Dead band 0.05 m** (was 0.2) and a **slow correction** on the distance error (`follow_integral_gain = 0.3`), so a steady offset is taken out.
2. **A short fit beside the long one** (`follow_fast_window_s = 0.5`): when the last half second disagrees with the 1.5 s fit, the person has stopped, started or turned, and the short fit is used.
3. **The feet-row range moved to the body** (`range_feet_offset_m = 0.15`): the box's bottom is the nearest foot, which a walking person has ahead of or behind their body. Measured in R004's logs: the box bottom 34-36 px below the body's ground point at 2.5-3 m, the box top within 4-8 px.
4. **Catching up allowed at 2.5 m/s** (was 1.5), since the person walks at up to 1.2 m/s.
5. **A range from the person's width** when the frame cuts both the feet and the head, learned while the feet-row range is good.

Unit tests: `follow_short_fit_sees_a_stop_at_once`, `follow_slow_correction_takes_out_a_steady_offset`, `range_feet_offset_and_width` (78 tests, 722 checks pass). The height-from-the-picture code is in the same build but switched off here; it is round R006.

## How it is judged

The same sets as [[projects/drone/rounds/R004-close-follow-at-2-5-m-behind-and|R004]]: the follow course at 2.5 m behind and 2 m up, the colour check as the identity, 2 runs of 100 s, at the PC's speed and at the Pi's. Marks: in band (1.8-3.2 m) 90% of the time from arrival, never under 1.3 m, the run lasting. Compared with R004's 65% in band and 1.3-1.5 m nearest.

## Results

| Set | Runs that lasted 100 s | Distance held (median) | Nearest | In band | Worst offset | Range error (median) |
|---|---|---|---|---|---|---|
| 2.5 m behind, PC speed | 1 of 2 (100, 45 s) | 2.8, 2.8 m | 1.0, 0.6 m (floor 1.3) | 70%, 61% | 0.73, 0.60 | 0.14 m |
| 2.5 m behind, the Pi's speed | 1 of 2 (100 s; the other ended at 24 s at the crossing) | 2.9, 2.9 m | 0.9, 1.9 m | 56%, 74% | 0.80, 0.48 | 0.14 m |

R004 for comparison: in band 65%, nearest 1.3-1.5 m, range error 0.21-0.26 m.

What the log shows at the closest moments (run 1, 41-43 s and 63-65 s): the drone was flying 1.2-1.3 m/s to catch up when the person stopped, and went from 3.0 m to 1.0 m in 2 s. It was catching up because it had just slowed to 0.4 m/s: with the dead band gone the drone reached the set distance, where the fade of R004 starts cutting the person's speed out of the command, so it dropped back, then chased, over and over (2.4 to 3.0 m every 4 s or so). Nothing held its speed to what it could still brake from.

## Call

**Rejected as a bundle.** The range estimate is better (0.14 m against 0.21-0.26 m: the feet offset), but the distance is no steadier and the gap is worse (0.6-1.0 m against 1.3-1.5 m). Two causes found, both for the next round: the fade must start inside the set distance, not at it, and the forward speed needs a limit set by braking room. Five settings were changed at once, so which of the others helps is not known from this round.

## Problems touched

[[projects/drone/problems/F1-the-follows-limits-were-set-for-9|F1]], [[projects/drone/problems/F2-nothing-protects-the-gap-when-the-person|F2]], [[projects/drone/problems/F3-the-drone-turns-too-slowly-for-a|F3]], [[projects/drone/problems/L9-the-tracker-swaps-two-peoples-track-numbers|L9]]

## Outputs

- Record: [[projects/drone/findings/finding-083-at-2-5-m-behind-the-follow|finding 83]]
- Chain folder `~/node_logs/chain_20261209_r005/` (with `gates.txt` and `stamp.txt`)
- `tools/audit/results/2026-12-09/chain_r005/`
