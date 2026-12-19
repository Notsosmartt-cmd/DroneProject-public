---
title: >-
  P8: Scoring held the graphics card's lane and opened every picture again for every run
category: projects
tags: [drone, problem, records]
node: problem
id: P8
area: records
status: done
track: software
found_in: version 3.7's training
sources:
  - "conversation"
created: 2026-12-19T02:17:21Z
updated: 2026-12-19T02:17:23Z
summary: >-
  Version 3.7's scoring ran on the processor inside the rtx lane and kept the card idle for an hour; each crop is now opened once for all runs and asked on the card, 2.4 s a run against about 48, and the chain test runs two models at a time with the same totals
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# P8: Scoring held the graphics card's lane and opened every picture again for every run

## Problem and evidence

Seen by the owner on 2026-12-18: the NVIDIA card showed short spikes and otherwise nothing, with a projection two hours away. Measured at 20:39: the card at 1 to 6%, the processor at 33 to 46%.

1. **The lane.** `tools/chain_v37_train.sh` trains and then scores in one turn of the rtx lane. The scoring asked the models on the processor, so from 19:39 to 20:39 the lane was held by work that did not use the card, and the torso classifier's training ([[projects/drone/problems/D18-the-torso-model-still-knows-only-version|D18]]) waited for it. `tools/heavy_guard.py` already says that scoring needs no lane.
2. **The pictures.** `compare_versions.py` gave the library lists of files; it opens and resizes them one at a time, and did so again for each run: 11,736 crops, about 48 s a run. The processor had been chosen so that scoring could run beside a training; it was never the faster way. Moving it to the card alone gives little: 159 crops a second against 140 (both measured on the busy PC), because the model takes 0.2 ms of the 6.3 ms a crop needs.
3. **The chain test.** `tools/audit/real_chain_models.sh` ran one model after another; each ends with minutes of one long clip on two threads.

## Fix

1. `tools/audit/fast_answers.py`, used by `compare_versions.py`: each crop opened once, eight at a time, kept for all the runs of a call, and asked on the card in batches of 256 (the processor where there is no card).
2. `real_chain_models.sh` runs two models at a time (`JOBS`), low priority. It stays in the gazebo lane: it uses about 12 of the 32 threads, and the node in a simulated flight goes by the real clock.
3. The rule in `wiki/AGENTS.md` (heavy jobs): a step that does not use a lane's card does not hold the lane.

**Tried and dropped:** three of the old scoring processes at once, beside the chain test and the torso training. The processor stood at 100%, three entries took 14.5 minutes (about 4 minutes each one after another), and the torso runs took 100 to 254 s.

## Test and pass mark

The same scores, quicker. Met on 2026-12-18:

| Step | Before | After | The same result? |
|---|---|---|---|
| One run's answers, 11,736 crops | about 48 s | 2.4 s (21 s for the first, which opens the pictures) | `cls_q_all_192`, five runs: largest difference of an answer 0.009; 4 answers on the other side of 0.5; scores the same on five of six tests, the real photos 65.54 and 65.60%, one run by 0.27 points |
| The last nine entries of version 3.7 | about 4 minutes each | 47 s for what was left of them | |
| Two models on the chain at once | one at a time | 20 minutes on the overloaded PC; not timed on a quiet one | identical totals, clip by clip: 67.7% and 29 s, 59.0% and 101 s (`real_chain_parallel_check.log`) |

Left: the ranges are drawn 4,000 times a table on one thread, about 9 minutes for version 3.7's 22 tables.

## History

- 2026-12-18, 20:39: found by the owner's question; the running score stopped (its saved answers kept), the torso training started the same minute.
- 2026-12-18, 20:58: `fast_answers.py` written and checked; 21:00 the rest of version 3.7 answered; 21:09 its tables done.
- 2026-12-18, 21:17: the session that flies the simulated take-offs asked whether the replay may run beside its flights.
- 2026-12-18, 21:17: its answer: no, wait for the lane. As it reports, processor load has gone with disturbed flights: with replays running beside a low11 flight the node got 13.1 pictures a second (the limit is 13.5), and 13.4 on a second try beside a training run. The cause was not isolated. So replays keep to the gazebo lane.
