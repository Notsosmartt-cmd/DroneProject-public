---
title: >-
  Finding 241: Version 3.7 finds the wearer on far more real photos and misses three of its five marks
category: projects
tags: [drone, finding, audit]
node: finding
id: 241
number: 241
status: recorded
sources:
  - "conversation"
created: 2026-12-18T21:07:55Z
updated: 2026-12-18T21:07:55Z
summary: >-
  Version 3.7's averaged model finds 81.2% of the wearer on the real photos (3.6 69.0%, 3.2 70.4%) with no loss on the rendered tests, but none of its five 128 px runs matches today's model on the node's whole chain, its new test parts gain less than 7 points, and its single runs differ more
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-18
---

# Finding 241: Version 3.7 finds the wearer on far more real photos and misses three of its five marks

## What was found

[[projects/drone/plan/data-version-3-7|Data version 3.7]], the whole first batch (1,748 stills) added to versions 3.2 and 3.6.2, five runs at 192 px and five at 128 px. The marks were written before any training (the pool's `MANIFEST.md`). The wearer's crops found when 2% of other people's are let through; 95% ranges.

| Averaged models, 192 px | Version 3.2 | 3.6 (the base) | **3.7** | 3.7 against 3.6 | 3.7 against 3.2 |
|---|---|---|---|---|---|
| Fixed rendered tests (the judge) | 84.7% | 91.9% | **93.2%** | +1.3 (−1 to 3) | +8.5 (4 to 12) |
| Real photos | 70.4% | 69.0% | **81.2%** | **+12.1 (8 to 18)** | **+10.7 (5 to 17)** |
| Version 3.6's job test | 79.8% | 95.5% | 94.5% | −1.0 (−3 to 1) | +14.7 |
| New test, the follow's view | 53.7% | 93.6% | 96.3% | +2.6 (0 to 6) | +42.5 |
| New test, plain from every side | 81.4% | 95.2% | 94.8% | −0.4 (−3 to 2) | +13.4 |

| Mark | Result |
|---|---|
| 1. No loss on the rendered tests; each new test part at least +7 | **missed:** no loss anywhere, but +2.6 and −0.4 on the new parts. Version 3.6's averaged model already stood at 93.6 and 95.2% there, so +7 could not be reached: the mark was set without knowing the base's score |
| 2. No clear loss on the real photos (the block) | **met:** against the base and against version 3.2, single runs and averaged |
| 3. One run fit for the drone | **missed**, below |
| 4. The mix | met, every count |
| 5. Steadiness: runs no further apart than the base's | **missed for single runs:** 58 to 80% on the real photos, a spread of 22 against 7; averaged 78 to 83%, 5 against 4. The spread is upwards: the worst run equals the base's best (finding 243) |

**1. The best result on the real photos so far, on averaged models.** Single runs: 67.6% against 58.3% (+9.3, 0 to 19). With the cut-off it sets itself the averaged model finds 80.2% and lets in 1.8% of real strangers (version 3.6: 77.1% and 5.1%), so version 3.6's main fault, strangers taken for the wearer ([[projects/drone/findings/finding-231-version-3-6s-plain-stills-make-real|finding 231]]), is mostly gone.

**2. On the node's whole chain no run matches today's model** (the real clips of 2026-12-12, 128 px, answers as trained, the same call):

| Model | On the wearer | On others |
|---|---|---|
| **Today's (version 3.2, run 1)** | **67.7%** | **29 s** |
| 3.7 run 1 | 54.5% | 149 s |
| 3.7 run 2 | 59.0% | 48 s |
| 3.7 run 3 | 66.9% | 46 s |
| 3.7 run 4 | 62.8% | 87 s |
| 3.7 run 5 | 59.0% | 101 s |
| Wanted | at least 67.7% | at most 35 s |

At 128 px its crop scores are better than version 3.2's (+8.6 on the rendered tests, 5 to 13; +5.1 on the real photos, −3 to 13), so the crop scores and the chain disagree again, as in [[projects/drone/findings/finding-235-on-the-drones-whole-chain-no|finding 235]]. Today's model is one run of five, and version 3.2's other four were never put through the chain: whether it is a typical run or a lucky one is being measured. **Why the runs miss (added 17:50): [[projects/drone/findings/finding-243-the-nodes-older-torso-model-causes|finding 243]].** In runs 1, 4 and 5 most of the seconds on strangers are one person in a patterned fleece whom the node's older torso model, not version 3.7, calls the wearer ([[projects/drone/problems/D18-the-torso-model-still-knows-only-version|D18]]).

**3. Change 3 (strangers dressed as real ones) misses its own mark.** Real strangers let in at the same strictness, averaged models: dark tops 2.1% (3.6: 2.7%; wanted at most 1.4%), **blue tops 4.3% (3.6: 2.5%; wanted no more)**. Fewer blue strangers in training, and more blue ones get through; only 97 of the 3,719 real strangers wear blue.

## What this does not show

- Which of the six changes did it: [[projects/drone/findings/finding-247-version-3-7s-gain-on-the-real|finding 247]].
- The drone's own camera: the photos and clips are a phone's, on two days, and the wearer is the same person in all of them.

## Record

- Training 2026-12-18, 14:41 to 15:42 (a process ended by a memory fault at 14:54, started again; [[projects/drone/problems/S9-programs-crash-on-this-pc-under-load|S9]]). Scores: `tools/audit/results/2026-12-18/v37_scores_first.txt`; chain: `v37_real_chain.log` (`tools/audit/chain_v37_node.sh`, build `shirt_node_first23`; totals: `tools/audit/real_chain_totals.py`).
- Models: `sim/shirt_render/runs/audit/scoreboard/cls_q_all_192`, `_soup4_192`, `_128`.

## Leads to

- [[projects/drone/findings/finding-243-the-nodes-older-torso-model-causes|finding 243]]: why marks 3 and 5 are missed.
- Nothing of version 3.7 goes on the drone on this result. Whether it becomes the base for the next version is the owner's, after the comparison sets.
- The chain and the crop scores disagree for the second time: what the chain asks of a model (answers added up over time, at 128 px) is not what the crop tests measure.
