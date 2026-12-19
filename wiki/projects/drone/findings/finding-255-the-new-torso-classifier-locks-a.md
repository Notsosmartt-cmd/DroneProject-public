---
title: >-
  Finding 255: The new torso classifier locks a wearer whose back is to the drone in 12 of 12 and costs the follow logic nothing
category: projects
tags: [drone, finding, audit]
node: finding
id: 255
number: 255
status: recorded
sources:
  - "conversation"
created: 2026-12-19T08:25:31Z
updated: 2026-12-19T08:25:31Z
summary: >-
  Round R043, 76 flights beside the follow logic's own: back to the drone at the take-off 12 of 12 instead of 7, crouches and walls 16 of 16 instead of 14, turning walks 9 of 12 either way; version 3.7's main classifier adds nothing; the same 17 ms on the Pi
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# Finding 255: The new torso classifier locks a wearer whose back is to the drone in 12 of 12 and costs the follow logic nothing

## What was found

Round [[projects/drone/rounds/R043-the-classifiers-for-the-drone-the-new|R043]]: the follow logic's latest sets (build `shirt_node_first40`) with only the shirt classifiers changed. Good flights by `tools/one_button/judge.py`; marks written before the first flight; none of the 76 flights disturbed.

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

1. **A wearer with their back to the drone at the take-off is found: [[projects/drone/problems/L18-a-wearer-standing-with-their-back-to|L18]].** With today's pair five of twelve were never locked: "can't tell" for the whole 45 s the drone waits, then it gave up. With the new torso classifier all twelve.
2. **Nothing got worse in any set.** The turning walks stay at 9 of 12, with other walks missed (4, 11, 12 against 4, 8, 9): their misses come from distance and height, which the classifiers do not touch ([[projects/drone/findings/finding-249-in-turning-walks-the-shoulders-cost|finding 249]]).
3. **The logic lives less on memory.** On the followed person the answer is "can't tell" in 1 to 20% of the pictures instead of 30 to 71%. Behind walls the long losses stay (longest 23 s against 26 s in `low20`): those are the tracker's ([[projects/drone/findings/finding-254-a-wall-that-hides-the-legs|finding 254]]).
4. **Version 3.7's run 3 as the main classifier adds no good flight** (21 of 24 either way over `back` and `walk41`; two more were asked for), so today's main classifier stays.
5. **On the Pi it costs the same:** 16.8 ms a crop against 16.7, in turn, never throttled (`tools/audit/results/2026-12-19/torso_speed_on_pi.txt`).

6. **48 more flights with it, not planned as a test.** The other session's sets of 03:32 (build `shirt_node_first42`) name no torso classifier and so flew with the new default: `line18` 12 of 12, `low21`, `low22` and `low23` 8 of 8 each, `walk42` 9 of 12 (`tools/audit/results/2026-12-19/classifier_in_flight_first42.txt`). Two new rules for walls were on as well ([[projects/drone/findings/finding-256-behind-walls-the-fix-holds-in|finding 256]]), so the wall results cannot be put down to the classifier alone. Flown apart by that session: neither 14 of 16, its rules 15, this classifier 15, both 16 of 16; sixteen flights do not separate them, and its fast simulator gives 71 to 82%, 100%, 94 to 95% and 99%.

7. **With the program on the real Pi (the other session's `low_pi1` and `low_pi2`, the PC playing the camera): 5 of 5 with today's torso classifier and 5 of 5 with this one.** It reports the shirt check at 33 to 38 ms with either, no gap over 0.14 s, 45 C at most, never throttled.

## What this does not show

- The real camera and the real shirt: the simulator's shirt is easier to tell than the real one. On the real photos close up it finds the wearer 3 points less often and takes half as many strangers for them ([[projects/drone/findings/finding-248-the-torso-classifier-trained-on-version|finding 248]]).
- Twelve flights move by one or two from run to run; 7 to 12 is more than that, 6 to 8 of 8 is not.

## Record

- 2026-12-19, 02:04 to 03:24, up to four flights at once beside the other session's. `python -I tools/audit/classifier_in_flight.py SET ...`: `tools/audit/results/2026-12-19/classifier_in_flight_r043.txt`. Cases `back_*`, `walk41_*`, `low18_torso2`, `low20_torso2`.

## Leads to

- Adopted in the simulator's settings (`node/config/sim.conf`) on 2026-12-19, 03:25.
- **In the drone's own settings since 2026-12-19, about 08:50** (the owner's yes, given in the take-off session; `node/config/bench.conf`, commit f0b3df1; the Pi's copy in step, its 1,351 checks pass). Flown with the program on the real Pi from those settings, no case naming a classifier: `low_pi4` 3 of 3 and `low_pi5` 6 of 6 by `judge.py`; "can't tell" on the followed wearer 0.5 and 20% of the pictures, where the old one gave 60%. The old file stays on the Pi beside it.
- The flights' session flies its check with the real Pi (`low_pi1`) with it.
