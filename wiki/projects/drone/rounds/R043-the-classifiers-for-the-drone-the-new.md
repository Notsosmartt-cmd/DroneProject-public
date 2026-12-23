---
title: >-
  R043: The classifiers for the drone: the new torso classifier in the flights of the follow logic
category: projects
tags: [drone, round, data]
node: round
id: R043
seq: 43
kind: data
status: done
prev: "[[projects/drone/rounds/R042-the-new-torso-classifier-in-the-simulated]]"
call: adopted
next: "[[projects/drone/rounds/R044-the-averaged-main-classifier-with-the-new]]"
sources:
  - "conversation"
created: 2026-12-19T07:02:24Z
updated: 2026-12-19T14:02:48Z
summary: >-
  The classifiers for the drone: the new torso classifier in the flights of the follow logic
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# R043: The classifiers for the drone: the new torso classifier in the flights of the follow logic

## What changes and why

The owner, 2026-12-19, about 02:00: the look-alike is for the data side and no priority; it does not hold the drone back from flying. Which classifiers should go on the drone, and what would a change do to the follow logic built by the other session, and by how much?

That logic was built and flown with today's pair (version 3.2 run 1 and the torso classifier of 2026-12-10, the defaults of `sim.conf` and `bench.conf`). The classifiers reach it in one way: their answers feed the lock's trust, which decides when a follow begins, when the wearer is let go and who is taken back. Where they say "can't tell" the logic lives on memory: a wearer with their back to the drone at the take-off is never locked ([[projects/drone/problems/L18-a-wearer-standing-with-their-back-to|L18]]), and one behind a wall was let go ([[projects/drone/findings/finding-245-recognised-by-place-the-wearer-lost|finding 245]]). Distance and height do not use them.

| Set | Flights | Arms flown here | Control |
|---|---|---|---|
| `back`: line17 with the wearer's back to the drone until they walk | 12 | now, torso2, q3 | `back_now` |
| `walk41`: walks with turns | 12 | torso2, q3 | `walk41` |
| `low18`, `low20`: crouches and walls | 8 and 8 | torso2 | `low18`, `low20` |

`torso2`: today's main classifier with the new torso classifier; `q3`: version 3.7's run 3 with it. Build `shirt_node_first40`, nothing else changed.

## How it is judged

Written 2026-12-19 before the first flight. By the flights' own follow mark; sets of twelve move by one or two flights from run to run.

1. **No harm:** an arm is no more than one good flight under its control in any set, and never with the other person more often.
2. **The back at the take-off:** how many of twelve are locked, against the control; L18's own mark is 12 of 12.
3. **What moves in the logic:** the share of "can't tell" on the followed wearer, losses of the lock and the time to find them again, beside the control.

The pair proposed for the drone: the new torso classifier if 1 holds. Version 3.7's run 3 takes the place of today's main classifier only if it is at least two good flights better over `back` and `walk41` together, since it was picked on the clips that judged it. The look-alike decides nothing here.

## What ran

`tools/one_button/takeoff_set.sh` with the cases `back_*`, `walk41_*`, `low18_torso2`, `low20_torso2` in `tools/one_button/cases/`, beside the other session's sets.

- 02:04: the order changed after 80 seconds of the first flight, which was dropped: the sets that decide the torso classifier first, then `back_q3` and `walk41_q3`.
- About 02:05, on the Pi: the new torso classifier copied beside the old one (`~/models/shirt_cls_torso2_128_s3_ncnn_model`, `bench.conf` untouched) and timed against it in turn: 16.8 ms a crop against 16.7 (`tools/audit/results/2026-12-19/torso_speed_on_pi.txt`). It costs the Pi nothing more.
- The flights' session was asked to hold its check with the real Pi (`low_pi1`) and to fly it with the new torso classifier if the first three sets pass.

## Results

| Set (flights) | Today's pair | New torso classifier | and 3.7's run 3 as main |
|---|---|---|---|
| `back`: back to the drone until they walk (12) | 7 | **12** | **12** |
| `walk41`: walks with turns (12) | 9 | 9 | 9 |
| `low18`: crouches and walls (8) | 8 | 8 | |
| `low20`: crouches and walls (8) | 6 | 8 (7 by the follow's own mark) | |
| **"Can't tell" on the followed person** | | | |
| `back` / `walk41` | 71% / 30% | 1% / 1% | 3% / 1% |
| `low18` / `low20` | 53% / 60% | 7% / 20% | |
| **Seconds without a lock, all flights of the set** | | | |
| `back` / `walk41` / `low18` / `low20` | 15 / 17 / 24 / 60 | 4 / 13 / 13 / 53 | 0 / 4 |

[[projects/drone/findings/finding-255-the-new-torso-classifier-locks-a|finding 255]].

## Call

**Adopted:** the new torso classifier (`shirt_cls_torso2_128_s3`) in the simulator's settings; proposed for the drone, where it waits for the owner's yes. Mark 1 (no harm) met in every set, mark 2 met with [[projects/drone/problems/L18-a-wearer-standing-with-their-back-to|L18]]'s own 12 of 12. Version 3.7's run 3 is not two good flights better, so version 3.2's run 1 stays the main classifier.

## Problems touched

[[projects/drone/problems/L18-a-wearer-standing-with-their-back-to|L18]], [[projects/drone/problems/D18-the-torso-model-still-knows-only-version|D18]]

## Outputs
