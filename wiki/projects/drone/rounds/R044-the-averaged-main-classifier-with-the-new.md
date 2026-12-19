---
title: >-
  R044: The averaged main classifier with the new torso classifier, on the chain and in flight
category: projects
tags: [drone, round, data]
node: round
id: R044
seq: 44
kind: data
status: running
prev: "[[projects/drone/rounds/R043-the-classifiers-for-the-drone-the-new]]"
sources:
  - "conversation"
created: 2026-12-19T14:02:48Z
updated: 2026-12-19T14:02:49Z
summary: >-
  The averaged main classifier with the new torso classifier, on the chain and in flight
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# R044: The averaged main classifier with the new torso classifier, on the chain and in flight

## What changes and why

The owner, 2026-12-19: "Run the check". Averaged over its five runs, version 3.7's main classifier finds the wearer on 81% of the real photos; its single runs on 57 to 79% ([[projects/drone/problems/D19-single-training-runs-differ-by-up-to|D19]]). On the node's chain averaged models locked poorly ([[projects/drone/findings/finding-235-on-the-drones-whole-chain-no|finding 235]]), but only ever beside the old torso classifier, which is replaced. If the averaged model now locks and flies as well as a single run, a version no longer depends on which run is drawn.

| Arm | Main classifier | Torso classifier |
|---|---|---|
| `one` (control) | today's: version 3.2, run 1 | the new one |
| `avg` | version 3.7, five runs averaged (`cls_q_all_soup5_128`), answers as trained | the new one |

Simulation and replay only. Nothing goes on the drone by this round.

## How it is judged

Written 2026-12-19, 09:02, before anything ran.

1. **The flights judge.** `line21`'s twelve straight lines, the same twelve with the wearer's back to the drone, `low30`'s eight crouches and walls, both arms flown here; `walk43`'s twelve turning walks for `avg`, with `walk43` as flown this morning as the control (same build, same settings). Mark: `avg` no more than one good flight under `one` in any set, never with the other person more often, and the wearer locked at the take-off as often.
2. **The node's chain on the real clips** is reported beside it and picks nothing: today's main classifier with the new torso classifier again (68.3% on the wearer and 29 s on others on 2026-12-18), `avg`, version 3.2's five runs averaged, and `avg` with its answers stretched to today's spread (`one_scale.py --stretch`). Version 3.7's mark 3 asked at least 67.7% and at most 35 s.
3. Flown is `avg` as trained. Only if it fails mark 1 by locking late or seldom is the stretched one flown, and judged by flights alone.

Met: an averaged model can stand in for a single run, and the next version's model for the drone is its averaged one. Today's main classifier is replaced only if `avg` is two good flights better over all sets together, and then on the owner's word.

## What ran

`tools/one_button/takeoff_set.sh` with the cases `r44_*`; `tools/audit/real_chain_models.sh shirt_node_first23` with the four models.

- 09:04: this round's flights were pulled back for the other session's flights on the real Pi (the drone's settings after the switch of the torso classifier); they start again when those have landed. The chain's first call never started a model: Git Bash had rewritten the path of the torso classifier; run again at 09:30 with `MSYS_NO_PATHCONV=1`.
- **Why Gazebo and not the fast simulator** ([[projects/drone/problems/S36-every-idea-waits-for-flights-in-real|S36]]): the fast simulator draws no pictures; the shirt answers come from a library of what the classifiers said in recorded Gazebo flights, and one exists only for today's main classifier with the first and with the second torso classifier. A classifier it has no flights of, like the averaged one, has to fly in Gazebo first. Afterwards this round's flights can be made into libraries (`on_pi.sh library`, one a classifier pair) and the two arms flown some hundreds of times each, which twelve flights a set cannot give. It cannot find a new kind of mistake of a classifier, only repeat those recorded.
- 10:02: the flights had not started: the loop that waited for the real Pi's flights looked for the words `the_real_Pi` in the guard's status and found them in this session's own note on the board. Stopped and started by hand; nothing had flown.

## Results

**The node's chain on the real clips** (10:00, `tools/audit/results/2026-12-19/r044_real_chain.log`; reported, picks nothing):

| Main classifier, with the new torso classifier | On the wearer | On others |
|---|---|---|
| today's: version 3.2, run 1 (`one`) | 68.3% | 29 s |
| version 3.7, five runs averaged (`avg`) | 62.0% | 17 s |
| the same, answers stretched to today's spread | 65.6% | 28 s |
| version 3.2, five runs averaged | 49.3% | 13 s |

- Today's pair gives the same figures as on 2026-12-18: the chain repeats.
- The averaged model of version 3.7 is on the wearer 6 points less and on others 12 s less; stretched it comes within 3 points and loses the gain on others. Under mark 3 of version 3.7 (67.7%) either way.
- Averaging hurts version 3.2 far more than version 3.7 (49 against 62%): an averaged model answers less sharply, and the lock asks for sharp answers.

**The flights:** flying since 10:02.

## Call

## Problems touched

[[projects/drone/problems/D19-single-training-runs-differ-by-up-to|D19]], [[projects/drone/problems/D1-the-next-data-version-3-5-is-not|D1]]

## Outputs
