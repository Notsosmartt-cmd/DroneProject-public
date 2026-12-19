---
title: >-
  R042: The new torso classifier in the simulated follow, with today's main classifier and with version 3.7's run 3
category: projects
tags: [drone, round, data]
node: round
id: R042
seq: 42
kind: data
status: running
prev: "[[projects/drone/rounds/R041-smoke-test-the-moving-portrait-foreground-crossing]]"
sources:
  - "conversation"
created: 2026-12-19T03:26:28Z
updated: 2026-12-19T04:22:48Z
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

## Results

## Call

## Problems touched

[[projects/drone/problems/D18-the-torso-model-still-knows-only-version|D18]], [[projects/drone/problems/L13-a-walk-in-takeover-during-the-print|L13]], [[projects/drone/problems/C22-a-blue-long-sleeve-with-another-print|C22]]

## Outputs

- `sim/flights/pairs/<arm>/`, `sim/flights/takeoff/pair_torso2/`, `pair_q3/` (git-ignored)
