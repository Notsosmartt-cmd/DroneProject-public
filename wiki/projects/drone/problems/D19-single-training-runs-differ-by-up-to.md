---
title: >-
  D19: Single training runs differ by up to 22 points on the real photos
category: projects
tags: [drone, problem, data]
node: problem
id: D19
area: data
status: done
track: software
found_in: version 3.7's training
sources:
  - "conversation"
created: 2026-12-19T14:02:49Z
updated: 2026-12-19T18:10:45Z
summary: >-
  Version 3.7's five runs at 192 px find 57 to 79% of the wearer on the real photos, version 3.6's 50 to 57%; the cause is being isolated: the measure, the cut-off, the saved epoch, the seed
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# D19: Single training runs differ by up to 22 points on the real photos

## Problem and evidence

The same recipe and stills, five seeds, the wearer found on the real photos when 2% of other people are let through: version 3.7 at 192 px 79, 70, 66, 57, 57%; version 3.6 54, 54, 50, 57, 57%; version 3.2 at 128 px 64, 59, 51, 58, 47% ([[projects/drone/findings/finding-243-the-nodes-older-torso-model-causes|finding 243]]). On the rendered tests the same runs lie within a few points. A single run is what flies. Asked by the owner, 2026-12-19: isolate why.

## Plan

1. **Needs / unblocks:** nothing; unblocks how the model for the drone is chosen ([[projects/drone/plan/data-version-next|the next version]]).
2. **Change / leave alone:** `tools/audit/run_variance.py` (new), `sim/shirt_render/recipes/cls_q_all_ep.json` (new: every epoch kept). No training setting is changed here.
3. **Steps,** each a possible cause, ruled in or out by a number:
   - *the measure:* one model, the real test drawn again by clip stretches: how far does its own score move? Check: the spread between runs against it.
   - *the cut-off:* the 2% tail is some 75 real strangers. Check: the runs' spread at a fixed answer and without any cut-off (how often a wearer's crop is answered above a stranger's).
   - *where:* by place and size of the crops, and whether the runs disagree on the wearer or on the strangers.
   - *the saved epoch:* validation is level from about epoch 5 and the best epoch by it is kept. Check: runs trained again with every epoch kept, each epoch scored; the last epoch against the kept one.
   - *the seed against chance in the machine:* seeds 1 and 4 again (79 and 57%): do they come out the same?
   - *how many runs:* five more seeds.
4. **Values to start from:** the saved answers of every scoreboard entry (`answers_seed*.npz`).
5. **Run:** `python -I tools/audit/run_variance.py`; `scoreboard.py train sim/shirt_render/recipes/cls_q_all_ep.json --seeds 1,4,6,7,8,9,10 --imgsz 192`. Output: `tools/audit/results/2026-12-19/`.
6. **If it fails:** if no single cause carries most of it, say so, with each share.

The real photos measure here; they pick no model and tune nothing.

## What was found so far (2026-12-19, 09:20; `tools/audit/results/2026-12-19/run_variance.txt`, `epoch_variance.py`, `epoch_average.py`)

| Possible cause | Verdict | The number |
|---|---|---|
| Chance in the machine | **no** | seeds 1 and 4 trained again: 78.9 and 56.7% for 78.6 and 56.8%; the answers agree crop by crop 1.00 |
| The measure's cut-off | **no** | the runs keep their order at 1, 2, 5 and 10% of strangers let through and with no cut-off at all (91.9 to 96.8% of pairs right) |
| One place or one size | **no** | the best run is best in all four places and all three sizes |
| The test being small | not for this: the test is the same for every run. Drawn again by clip stretch a score moves with sd 3.4, so 3 to 4 points mean nothing | |
| **Which epoch is kept** | **yes, most of it** | inside one run the real score moves 9.4 (seed 1) and 4.6 points (seed 4) from one epoch to the next, 58.7 to 81.9 and 56.7 to 70.2 from epoch 6 on, while validation accuracy stays within 77.7 to 86.8 and the rendered tests within 85 to 92. The epoch kept is the best by validation, which says nothing about the real score |
| **Stopping early** | **yes, it adds** | over 450 runs of 90 recipes: runs stopped by patience lie sd 5.6 from their recipe's mean, runs trained to the last epoch sd 3.6. Version 3.7 at 192 px: stopped early 79, 57, 57; to the end 70, 66. At 128 px: stopped early 59, 59; to the end 68, 67, 66 |
| The seed itself (a run's own level) | some | two runs' levels over their late epochs: about 70 and 63 |

- **It is not special to version 3.7.** Over the recipes the spread between five runs on the real photos is sd 1.2 to 11.2, mostly 3 to 6, on the rendered tests 0.3 to 6. Version 3.6's base was one of the steady ones.
- **Where the runs differ is the strangers:** on the wearer their answers agree crop by crop 0.85, on real strangers 0.59, and of the 75 strangers each run answers highest two runs share 24. The renders fix what the model says of rendered people, not of real ones.
- **A run's last epochs averaged into one model** (no training, the same size on the Pi): seed 4 from 56.7 to 72.2% (last 4 epochs) and 70.6% (last 8), seed 1 from 78.9 to 80.4 and 78.9%; rendered tests 90.3 to 92.7 on average. Two runs; five more and the drone's size are training.

## What was found in the end (2026-12-19, 10:30; [[projects/drone/findings/finding-263-a-run-kept-by-validation-is|finding 263]])

Twelve runs with every epoch kept. Inside a run the real score varies with sd 5.7 from epoch to epoch, the runs' own levels with sd 3.0: about three quarters of the spread is the epoch kept. Kept by validation the seven 192 px runs give 57 to 79% (sd 7.5); trained to the last epoch and their last 4 epochs averaged, five runs give 70.8 to 74.8% (sd 1.8), at 128 px three runs 65.6 to 69.5% (sd 2.0). The measure's own noise is sd 3.4. Neither half works alone: a full run kept by validation still drew 62.6, and an early-stopped run averaged stayed at 58.6.

## Fix

`"keep_last_epochs": 4` in a recipe (`tools/audit/scoreboard.py`, 2026-12-19): the run trains to its last epoch, its last 4 epochs are averaged into `best.pt`, the trainer's own choice stays beside it as `best_by_validation.pt`. Without the key nothing changes, so every earlier entry stands as it was. Checked on a copy of a finished run: the same weights as the model scored above.

## Test and pass mark

The cause named with its share of the spread, and a way of making the drone's model whose runs lie no further apart than the measure's own noise. **Met on the real photos** (sd 1.8 and 2.0 against 3.4; rendered tests 92.2 against 91.7%). **No harm to the lock** on the real clips, three runs both ways: on the wearer 67.3% of the time against 66.8% kept by validation, on others 35 against 36 s. A model made this way still goes through the simulated flights before it goes on the drone, as any new model does (rule 26 of the process).

## History

- 2026-12-19, 09:02: opened at the owner's question; the plan above.
- 2026-12-19, 09:20: the cause narrowed to the kept epoch and early stopping; averaging a run's last epochs lifts the unlucky run by 14 to 16 points. Being confirmed on five more seeds and at 128 px.
- 2026-12-19, 10:30: twelve runs scored epoch by epoch; the fix is an option of the training tool; rule 28 of the process. The chain test is queued.
- 2026-12-19, 13:10: the chain on the real clips, three runs both ways: no harm. Closed.
