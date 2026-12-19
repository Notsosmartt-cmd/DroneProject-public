---
title: >-
  Finding 263: A run kept by validation is a draw on the real photos: three quarters of the spread between runs is the epoch kept; trained to the end with its last 4 epochs averaged, runs lie 2 points apart
category: projects
tags: [drone, finding, audit]
node: finding
id: 263
number: 263
status: recorded
sources:
  - "conversation"
created: 2026-12-19T15:31:10Z
updated: 2026-12-19T15:31:10Z
summary: >-
  A run kept by validation is a draw on the real photos: three quarters of the spread between runs is the epoch kept; trained to the end with its last 4 epochs averaged, runs lie 2 points apart
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# Finding 263: A run kept by validation is a draw on the real photos: three quarters of the spread between runs is the epoch kept; trained to the end with its last 4 epochs averaged, runs lie 2 points apart

*2026-12-19, 09:03 to 10:30. Problem [[projects/drone/problems/D19-single-training-runs-differ-by-up-to|D19]], the owner: "Can you isolate and determine why single runs have so much variance?" Twelve runs of version 3.7's recipe with every epoch kept: seven at 192 px (`cls_q_all_ep_192`), five at the drone's 128 px (`cls_q_all_epd_128`). The real photos measure here; they pick no model.*

## What was found

**1. Inside one run the real score moves more than the runs differ from each other.** Over the seven 192 px runs, from epoch 6 on: the real score varies inside a run with sd 5.7, the runs' own levels differ with sd 3.0. About three quarters of the spread is which epoch is kept. Validation accuracy over the same epochs is level (83 to 87%) and the rendered tests stay within 3 points: the trainer keeps the best epoch by validation, which says nothing about the real score.

**2. The kept epoch against a run's last 4 epochs averaged** (the wearer found on the real photos, 2% of others let through):

| Run | Epochs | Kept by validation | Last 4 averaged |
|---|---|---|---|
| 192 px, run 1 | 15, stopped early | 78.9 | 80.4 |
| run 4 | 16, stopped early | 56.7 | 72.2 |
| run 6 | 25 | 73.3 | 71.5 |
| run 7 | 25 | 72.0 | 73.9 |
| run 8 | 25 | 73.8 | 74.5 |
| run 9 | 25 | 70.5 | 70.8 |
| run 10 | 25 | 62.6 | 74.8 |
| **192 px, seven runs** | | **69.7, sd 7.5** | **74.0, sd 3.2** |
| 128 px, run 1 | 16, stopped early | 59.4 | 69.7 |
| run 2 | 14, stopped early | 59.5 | 58.6 |
| run 3 | 25 | 68.3 | 68.2 |
| run 4 | 25 | 67.2 | 65.6 |
| run 5 | 25 | 65.7 | 69.5 |
| **128 px, five runs** | | **64.0, sd 4.3** | **66.3, sd 4.6** |

- **Runs trained to the last epoch and averaged over their last 4 lie sd 1.8 apart at 192 px (five runs, 70.8 to 74.8) and sd 2.0 at 128 px (three runs, 65.6 to 69.5).** Drawn again by clip stretch one model's own score moves with sd 3.4, so these runs can no longer be told apart.
- Training to the end is not enough by itself: run 10 trained all 25 epochs and its kept epoch (19) scores 62.6, its last one 71.9.
- Averaging is not enough by itself: a run stopped at 14 epochs stays at 58.6. The learning rate has not run down there.
- The rendered tests lose nothing: 91.7% kept, 92.2% with the last 4 averaged (192 px, seven runs).
- The averaged model is one model of the same size: nothing changes on the Pi.

**3. Stopping early widens the spread in every recipe:** over 450 runs of 90 recipes, runs stopped by patience lie sd 5.6 from their recipe's mean, runs trained to the last epoch sd 3.6.

**4. The lock on the real clips is no worse** (13:09; the node's chain, the new torso classifier, `tools/chain_d19_epochs.sh`; no mark had been written for this beforehand, so it is a check for harm only):

| Version 3.7 at 128 px | On the wearer, kept by validation | last 4 epochs averaged | On others, kept | averaged |
|---|---|---|---|---|
| run 3 | 68.5% | 69.1% | 34 s | 32 s |
| run 4 | 66.9% | 65.2% | 34 s | 32 s |
| run 5 | 64.9% | 67.5% | 40 s | 41 s |
| **mean** | **66.8%** | **67.3%** | **36 s** | **35 s** |

- The differences go both ways (+0.6, -1.7, +2.6 points): three runs show no harm and no gain.
- On the chain the runs lie about as far apart either way (3.6 and 3.9 points from best to worst). The steadiness gained is in the score on single photos, not in the lock.

## What this does not show

- How a run made this way flies: it has been through the node's chain on the real clips (below), not through simulated flights.
- Eight full runs of one recipe. Other recipes were not trained again.
- The level itself (74% at 192 px, 67% at 128 px) is the recipe's; this only removes the draw.

## Record

`tools/audit/epoch_variance.py`, `tools/audit/epoch_average.py`; `tools/audit/results/2026-12-19/epoch_variance_192.txt`, `epoch_variance_128.txt`, `epoch_average_192.txt`, `epoch_average_128.txt`, `run_variance.txt`.

## Leads to

`"keep_last_epochs": 4` in a recipe (`tools/audit/scoreboard.py`): no early stop, the last 4 epochs averaged into the model kept, the trainer's choice beside it as `best_by_validation.pt`. Rule 28 of [[projects/drone/plan/data-version-process|the process]].
