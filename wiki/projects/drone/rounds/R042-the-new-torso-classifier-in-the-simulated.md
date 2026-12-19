---
title: >-
  R042: The new torso classifier in the simulated follow, with today's main classifier and with version 3.7's run 3
category: projects
tags: [drone, round, data]
node: round
id: R042
seq: 42
kind: data
status: done
prev: "[[projects/drone/rounds/R041-smoke-test-the-moving-portrait-foreground-crossing]]"
call: needs data
next: "[[projects/drone/rounds/R043-the-classifiers-for-the-drone-the-new]]"
sources:
  - "conversation"
created: 2026-12-19T03:26:28Z
updated: 2026-12-19T07:02:24Z
summary: >-
  The new torso classifier in the simulated follow, with today's main classifier and with version 3.7's run 3
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# R042: The new torso classifier in the simulated follow, with today's main classifier and with version 3.7's run 3

## What changes and why

The torso classifier trained again on version 3.7's stills ([[projects/drone/findings/finding-248-the-torso-classifier-trained-on-version|finding 248]]) goes into the simulated follow. The owner accepted its 3-point loss on the real photos on 2026-12-18 ("Accept and fly it"). Three pairs, everything else the same:

| Arm | Main shirt classifier | Torso classifier |
|---|---|---|
| `now` (control) | today's (version 3.2, run 1) | today's |
| `torso2` | today's | the new one (run 3) |
| `q3` | version 3.7, run 3 | the new one (run 3) |

Simulation only. Nothing goes on the drone or the Pi by this round.

## How it is judged

Written 2026-12-18 before the first flight.

1. **The straight-line follow** (the owner's first real follow): `line14`'s twelve flights again with only the classifiers changed; the control is `line14s`, the same twelve cases flown several at once as the two arms are (changed 2026-12-18, 23:00, before any flight of this round, at the suggestion of the session that flies the take-offs; `line14`, flown one at a time, 12 of 12, is shown beside it). Mark: at least 11 of 12 good, or no fewer than `line14s` if that has under 11; no time with the other person. Sets of twelve move by one or two flights from run to run ([[projects/drone/findings/finding-229-the-approach-settings-of-walk15-hold|finding 229]]), so one flight more or less decides nothing between the pairs.
2. **The close follow**, 2.5 m behind, three runs of 100 s an arm, the camera as mounted, the Pi's detector and speed. Mark: every run lasts, no stretch over 1 s on another person, and the wearer from behind called "target" at least as often as by the control.
3. **The look-alike in another print** ([[projects/drone/problems/L13-a-walk-in-takeover-during-the-print|L13]]), 15 runs of 125 s an arm. Mark: no more runs with over 1 s on the look-alike than the control; [[projects/drone/problems/L13-a-walk-in-takeover-during-the-print|L13]]'s own mark is none. Rounds R027 to R030 had 10 of 30 with today's pair.

A pair that meets all three is proposed for the drone. If both do, today's main classifier with the new torso classifier comes first: version 3.7's run 3 was picked as the best of five on the same clips that judged it, and led by 0.2 points. A part the PC disturbed (pictures a second, longest wait) is flown again before it is read.

## What ran

`tools/chain_pair_flights.sh` (`lines`, `parts`), several flights at once, each in a slot of its own ([[projects/drone/problems/S34-only-one-simulated-flight-runs-at-a|S34]]); a flight the PC disturbed is set aside by its picture times alone and flown again. Build `shirt_node_first37` for every arm, `node/config/sim.conf` as it stands; the straight-line cases `tools/one_button/cases/pair_torso2.json` and `pair_q3.json`.

- 23:17, at the owner's word: two flights of this round beside two of the other session's `walk38`. With a training beside all four, the other session's fell to 12.0 and 12.3 pictures a second (13.5 needed) and were set aside; this round's first two (close follow, arms `now` and `torso2`) were steady: 7.3 and 7.2 a second where one in 0.13 s is asked for, longest wait 0.34 s, the simulator at 0.996 of real time. The training was stopped at 23:22.

- 23:22 to 23:31: without the training, still too many. The other session's walks got 11.9 pictures a second with four simulators on the PC and 11.5 with three; 2 of 5 runs of this round's first look-alike set fell under 13.5, so the set was put aside. Two look-alike sets in the air were stopped at 23:32 and fly again. Kept so far: the close follow's first part, all three arms, steady.
- Why: the node finds people on the processor with 4 threads. Alone that takes 32 to 46 ms a picture, beside two or three others about 70, and 66 are allowed at 15 a second. With nothing but nodes side by side: 33, 46, 63 and 91 ms with 1, 2, 3 and 4 of them (`tools/audit/results/2026-12-18/detector_threads_bench.txt`). Two flights in all fit this PC as it is set up; fewer threads a node are being measured by the other session.

- 2026-12-19, 00:02: before the next flight, the build goes to `shirt_node_first38` (first37 plus `detector_server`). The straight-line flights and the look-alike runs find people on the NVIDIA card, all arms and the control `line14s` alike (S34: the same people in 780 of 780 pictures, boxes within 1 px in 99%). The close follow keeps the Pi fallback's 320 px finder on the processor, so its first part (first37) stands.

- 00:15: `line14s`, the control, is flown: 12 of 12 with up to four at once, 14.8 to 15.0 pictures a second. The look-alike runs look at most once in 0.06 s from now on, as every take-off and follow set does (the drone's camera gives 14 a second); unlimited, they took a share of the card and the processor the drone does not have. Decided before any look-alike run was kept.
- 00:15: all parts still to fly start in one pool, each flight with a share of its own (problem P9).

## Results

| Test | Today's pair (control) | Today's main + new torso | 3.7 run 3 + new torso | Mark |
|---|---|---|---|---|
| Straight-line follow, good flights | 12 of 12 | 12 of 12 | 12 of 12 | **met by both** |
| in range (median flight; least) | 87%; 69% | 85%; 74% | 89%; 80% | |
| with the other person; nearest | 0; 1.61 m | 0; 1.58 m | 0; 1.66 m | |
| Close follow, three runs of 100 s | all last, no wrong stretch | the same | the same | **met by both** |
| from behind, called "target" | 43% | **99%** | **100%** | |
| from behind, "can't tell" | 56% | 0% | 0% | |
| Look-alike in another print, runs with over 1 s on it | 4 of 15 | 5 of 15 | 6 of 15 | **missed by both**, by one and by two runs |
| all time on somebody else | 33 s | 49 s | 20 s | |

The look-alike's three counts cannot be told apart by fifteen runs, and the new torso classifier leaves the answers on the look-alike as they were (17.5% "target" against 17.9%). [[projects/drone/findings/finding-251-in-the-simulated-follow-the-new|finding 251]].

## Call

Marks 1 and 2 met by both pairs, mark 3 missed by both. By the round's own rule neither is proposed for the drone; what it would take on is no worse than today's on the look-alike as far as 15 runs can show, and much better from behind. The owner decides. Today's main classifier with the new torso classifier comes first, as written before the flights.

## Problems touched

[[projects/drone/problems/D18-the-torso-model-still-knows-only-version|D18]], [[projects/drone/problems/L13-a-walk-in-takeover-during-the-print|L13]], [[projects/drone/problems/C22-a-blue-long-sleeve-with-another-print|C22]]

## Outputs

- `sim/flights/pairs/<arm>/`, `sim/flights/takeoff/pair_torso2/`, `pair_q3/` (git-ignored)
