---
title: >-
  Finding 247: Version 3.7's gain on the real photos comes from the plain stills and from their number, not from the close, beside or follow jobs
category: projects
tags: [drone, finding, audit]
node: finding
id: 247
number: 247
status: recorded
sources:
  - "conversation"
created: 2026-12-19T02:13:56Z
updated: 2026-12-19T02:13:56Z
summary: >-
  On averaged models the real photos go from 69.0% to 70.1, 73.6 and 81.2% as a quarter, half and all of version 3.7 is added; 3.6.2's plain stills replaced by as many of 3.7's give +6.2 (2 to 11); follow, close and beside stills beat as many plain ones nowhere
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# Finding 247: Version 3.7's gain on the real photos comes from the plain stills and from their number, not from the close, beside or follow jobs

## What was found

The ten comparison sets of [[projects/drone/plan/data-version-3-7|data version 3.7]], five runs each at 192 px. The wearer found when 2% of other people's crops are let through; averaged models first, single runs in brackets; 95% ranges. The base is versions 3.2 and 3.6.2. The whole version: [[projects/drone/findings/finding-241-version-3-7-finds-the-wearer-on|finding 241]].

| Change | Compared | Real photos | Fixed rendered tests | Its own test part | Result |
|---|---|---|---|---|---|
| 1. Plain stills from every side | 3.6.2's plain stills taken out, as many of 3.7's put in | 69.0 to **75.2%: +6.2 (2 to 11)** (singles +11.5, 6 to 17) | +0.4 (−2 to 3) | plain −0.4 (−3 to 2) | **helps** |
| | all 700 added to the base | 69.0 to 73.2%: +4.2 (0 to 9) (singles +7.8, 2 to 13) | +1.4 (−1 to 4) | plain +1.1 (−1 to 4) | just under its mark of +5 |
| 2. The follow's view | against as many plain stills | 71.5 to 70.3%: −1.2 (−4 to 2) | −0.5 (−3 to 2) | follow +1.8 (−2 to 5); wanted +7 | mark missed |
| 4. 350 more close stills | 600 against 250 | 69.0 to 65.3%: −3.7 (−7 to 1) | −0.3 (−3 to 2) | close +1.0 (0 to 4) | no gain shown |
| 5. 280 more beside stills | 520 against 240 | 69.0 to 67.7%: −1.3 (−5 to 3) | +0.4 (−2 to 3) | beside 0.0 (−1 to 1) | no gain shown |

Change 3 (the strangers' clothes) and change 6 (the cloth) are in every new still and were not tested apart.

**The number of stills.** Version 3.7's mix added by a quarter, half and whole, averaged models on the real photos: 69.0% without, 70.1, 73.6 and **81.2%**. It has not levelled off. Single runs do not show it as plainly: 58.3, 64.8, 63.0, 67.6%. Half the mix (about 870 stills, 73.6%) does about what the 700 plain stills do alone (73.2%). Version 3.2's and 3.6's stills had stopped helping long before ([[projects/drone/findings/finding-225-more-stills-do-not-raise-the|finding 225]]).

**Why the parts do not add up to the whole** is not known: no job alone gives more than 75.2%. The number of stills is one reason that fits the growth sets.

**Real strangers over the model's own cut-off,** averaged: 1.8% for the whole version, 5.1% for the base, 8.6% with the close stills alone, 2.3% with the plain stills swapped.

## What this does not show

- The node's chain: only the whole version went through it ([[projects/drone/findings/finding-243-the-nodes-older-torso-model-causes|finding 243]]).
- One wearer, two days, a phone's camera.

## Record

- `tools/audit/results/2026-12-18/v37_scores.txt`, finished 21:09 (`tools/chain_v37_train.sh`); training 16:07 to 19:39, `v37_train2.log`.
- From 20:59 the answers were worked out by `tools/audit/fast_answers.py` on the card: each crop opened once for all runs, 11,736 crops in 2.4 s a run against about 48 before. Against the saved answers of `cls_q_all_192`: largest difference 0.009, the scores the same to 0.06 points, one run on one test by 0.27. The sets beside, plain40, close and plain50 (averaged) and the growth sets are partly or wholly from it.

## Leads to

- [[projects/drone/problems/C29-the-plain-stills-never-show-the-wearer|C29]] kept. [[projects/drone/problems/C26-no-close-views-of-the-wearer-from|C26]] and [[projects/drone/problems/C10-a-person-crossing-in-front-of-the|C10]]: no more stills of these jobs on this evidence.
- Version 3.7 as the base of the next version, all of it: the whole does better than any part. The decision is the owner's.
