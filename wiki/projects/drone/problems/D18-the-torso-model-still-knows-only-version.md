---
title: >-
  D18: The torso model still knows only version 3.2 and overrules a newer shirt model
category: projects
tags: [drone, problem, data]
node: problem
id: D18
area: data
status: done
track: software
found_in: version 3.7's training
blocked_by: ""
sources:
  - "conversation"
created: 2026-12-18T22:44:22Z
updated: 2026-12-19T14:31:01Z
summary: >-
  Trained on version 3.2 stills only, the torso model calls a patterned fleece the shirt on 80% of crops and answers wherever a newer shirt model says it cannot tell
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-18
---

# D18: The torso model still knows only version 3.2 and overrules a newer shirt model

## Problem and evidence

For people 200 px and taller the node asks a second model about the upper body, and takes its "target" wherever the shirt model says "can't tell" (`classifier_torso_mode=when_unsure`, [[projects/drone/rounds/R014-the-torso-crop-only-where-the-whole|R014]]). That torso model was trained on 2026-12-10 from version 3.2's stills and version 3.3's pilot and has not been trained again, while every chain test of a newer shirt model runs with it.

On the real clips of 2026-12-12 one person in a brown fleece with a bold white pattern is 54 to 71% of the seconds version 3.7's runs 1, 4 and 5 spend locked on strangers, and 14 and 33% for runs 2 and 3 ([[projects/drone/findings/finding-243-the-nodes-older-torso-model-causes|finding 243]]). 151 crops of them, 200 px and taller, one a second, the models asked outside the node:

| Model | The fleece: "target" | "can't tell" | "target" once the torso model has spoken |
|---|---|---|---|
| The torso model alone | 80% | 0% | |
| Version 3.2, runs 1 to 5 (128 px) | 1, 2, 2, 2, 4% | 0, 5, 5, 36, 3% | 1, 5, 7, 31, 5% |
| Version 3.7, runs 1 to 5 (128 px) | 2, 1, 5, 4, 10% | 56, 1, 5, 26, 15% | 47, 1, 7, 27, 23% |

So the shirt model is seldom wrong about the fleece; it hesitates, and the torso model answers for it. Today's model (version 3.2, run 1) never hesitates there. On the wearer, 200 px and taller, the torso model adds 4 to 11 points of "target".

## Fix

1. Cut a torso pool from the stills version 3.7 trains on (3.2, 3.6.2, 3.7 first batch; `torso_cut.py --pool`, no render) and train the torso model again.
2. From then on the two models are trained from the same stills and tested on the chain as a pair.

## Test and pass mark

On rendered crops: no loss on the torso pool's test. On the node's chain (a reference, nothing tuned on it): the pair at least as often on the wearer as today's pair and at most as long on others.

## Plan

1. **Needs / unblocks:** version 3.7's stills (done). Unblocks mark 3 of version 3.7 and the choice of the pair for the drone.
2. **Change:** pool `torso2`, recipe `cls_torso2` (done); the node is told of the model by `classifier_torso_model` and `classifier_model` alone, no code.
3. **Where:** `tools/chain_torso2.sh`, `tools/audit/torso_pair.py`, `tools/chain_pair_flights.sh`.
4. **Test:** the pair on rendered people, real photos and the node's chain (done, finding 248); the simulated follow in round R042.
5. **Mark:** the round's, written before the first flight.
6. **If it fails:** today's pair stays; what the flights show goes to the next version's stills (C22, C30).

## History

- 2026-12-18, 17:43: found while looking for the reason version 3.7 misses mark 3 ([[projects/drone/findings/finding-241-version-3-7-finds-the-wearer-on|finding 241]]). The same runs without the torso model are going through the chain.
- 2026-12-18, 18:57: confirmed on the chain: with the torso model off version 3.7's runs spend 44 s on strangers on average instead of 86 and are on the wearer 62.6% instead of 60.4%; today's model does not change (29 s, 66.9% for 67.7%). Not a reason to switch it off: the close view from behind needs it (R014).
- 2026-12-18, 20:39 to 22:12: trained again at the owner's word and tested as a pair ([[projects/drone/findings/finding-248-the-torso-classifier-trained-on-version|finding 248]]): on the chain version 3.7's runs go from 60.4% and 86 s to 64.9% and 43 s, run 3 passes with 68.5% and 34 s; on the real photos the wearer is found 3.0 points less often, a miss of its mark 2. Waits for the owner's word on that, then Gazebo.
- 2026-12-18, 22:24: the owner: "Accept and fly it": the loss of 3 points on the real photos does not stop the new torso classifier; its mark 2 stays recorded as missed. The simulated follow: [[projects/drone/rounds/R042-the-new-torso-classifier-in-the-simulated|R042]].
- 2026-12-19, 01:48: flown ([[projects/drone/rounds/R042-the-new-torso-classifier-in-the-simulated|R042]], [[projects/drone/findings/finding-251-in-the-simulated-follow-the-new|finding 251]]): 12 of 12 straight-line follows with both main classifiers, from behind "target" 99 and 100% against 43%, the look-alike mark missed by one and two runs of 15. Waits for the owner's word on the drone.
- 2026-12-19: the owner: the look-alike mark is no limiter for the drone. Round R043 flies the new torso classifier in the follow logic's own sets before the choice for the drone.
- 2026-12-19, 03:25: adopted in `node/config/sim.conf` ([[projects/drone/rounds/R043-the-classifiers-for-the-drone-the-new|R043]], [[projects/drone/findings/finding-255-the-new-torso-classifier-locks-a|finding 255]]): no set of the follow logic worse, the back at the take-off 12 of 12 instead of 7, the same time on the Pi. The drone's settings wait for the owner's yes.
- 2026-12-19: flown with the program on the real Pi by the take-off session: 5 of 5 with it and 5 of 5 with the old one (finding 255, point 7). Only the owner's yes for `bench.conf` is left.
- 2026-12-19, 09:30: **closed.** The drone's own settings name the torso classifier trained again (the owner's yes; commit f0b3df1 by the take-off session), the Pi is in step, and nine flights with the program on the real Pi from those settings are good (`low_pi4` 3 of 3, `low_pi5` 6 of 6). Checked here from the flights' logs: each flew `bench.conf` with no classifier named. From now on the two classifiers are trained from the same stills and judged as a pair (rule 24 of the data version process).
