---
title: >-
  D19: Single training runs differ by up to 22 points on the real photos
category: projects
tags: [drone, problem, data]
node: problem
id: D19
area: data
status: found
track: software
found_in: version 3.7's training
sources:
  - "conversation"
created: 2026-12-19T14:02:49Z
updated: 2026-12-19T14:02:49Z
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

## Fix

Not chosen. Candidates once the cause is known: the averaged model for the drone (round R044), a steadier way of keeping an epoch.

## Test and pass mark

The cause named with its share of the spread, and a way of making the drone's model whose runs lie no further apart than the measure's own noise.

## History

- 2026-12-19, 09:02: opened at the owner's question; the plan above.
