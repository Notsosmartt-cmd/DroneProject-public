---
title: >-
  Finding 235: On the drone's whole chain no model trained with version 3.6.2's stills beats today's model, and shifting answers to today's scale lets strangers in
category: projects
tags: [drone, finding, audit]
node: finding
id: 235
number: 235
status: recorded
sources:
  - "conversation"
created: 2026-12-17T19:21:14Z
updated: 2026-12-17T19:21:14Z
summary: >-
  On the node's whole chain on the real clips today's model (67.7% on the wearer, 29 s on others) is not beaten: models trained with version 3.6.2's stills find the wearer less or lock on strangers; answers shifted to today's scale lock on strangers 129 to 250 s; averaged models answer flatter and, as trained or stretched, find the wearer 42 to 61%; version 3.2 at 192 px is level with 128 px
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-17
---

# Finding 235: On the drone's whole chain no model trained with version 3.6.2's stills beats today's model, and shifting answers to today's scale lets strangers in

## What was found

Row A3 and mark 3 of [[projects/drone/plan/data-version-3-7|data version 3.7]], and step 6 of [[projects/drone/plan/training-tests|the training tests]]: shirt models put through the node's whole chain (detector, tracker, shirt model, lock with `node/config/sim.conf` as it stands) on the six real clips of 2026-12-12, then scored against their labels. Today's model (version 3.2, run 1, 128 px) ran in the same call. The clips are a reference only: nothing is picked or tuned on them. "On the wearer" is the share of the 758 seconds in which the wearer is in view that the lock is on them; "on others" is the seconds locked on somebody else.

| model | answers | on the wearer | on others | worst clip |
|---|---|---|---|---|
| today's (version 3.2, run 1, 128 px) | as trained | **67.7%** | **29 s** | 2648: 36%, 9 s |
| version 3.2, run 1, 192 px | as trained | 70.8% | 34 s | 2648: 28%, 10 s |
| version 3.2, averaged (192 px) | as trained | 41.8% | 8 s | 2648: 19% |
| | shifted to today's scale (+2.23) | 59.8% | 250 s | 2642: 177 s on others |
| base36 averaged | shifted (+2.07) | 60.9% | 197 s | 2642: 164 s on others |
| `all` averaged | shifted (+2.39) | 54.5% | 129 s | 2646: 3% on the wearer |
| `all` with the cloth step, averaged | shifted (+2.51) | 46.6% | 230 s | 2646: 55 s on others |
| `all` averaged | as trained | 53.7% | 27 s | 2648: 22% |
| version 3.2, averaged | stretched to today's spread (×4.04) | 52.9% | 10 s | 2648: 28% |
| `all` averaged | stretched (×2.93) | 60.7% | 36 s | 2648: 25%, 7 s on others in 2647 |

1. **No model trained with version 3.6.2's stills beats today's model on the drone's chain.** Unshifted, the averaged `all` model keeps off strangers as well (27 s) but finds the wearer 14 points less often; the December 16 runs gave the same order (finding 220).
2. **Shifting the answers to today's scale lets strangers in** (129 to 250 s against 29), version 3.2's averaged model too, although its rendered cut-off holds on real strangers ([[projects/drone/findings/finding-234-no-rendered-source-gives-a-cut|finding 234]]). The lock adds the answers up over time, so what matters is every answer, not the 2% tail: a shift adds the same amount to every person's answer in every frame, and a stranger answered at −1 becomes +1.2 and gathers evidence. The shift of `tools/audit/one_scale.py` is not used for the node.
3. **An averaged model answers flatter** (the spread of its answers on rendered crops 2.0 against today's 6.4 for version 3.2): as trained it locks late and seldom (41.8%, 8 s). Averaging steadies the crop scores ([[projects/drone/findings/finding-223-longer-training-does-not-help-the|finding 223]], finding 234) but the lock's numbers were set for a single run's confidence. Stretched back to today's spread (`one_scale.py --stretch`: every answer multiplied by one number, so the zero stays) they lock more, and still not as well as a single run: version 3.2's 52.9% and 10 s, `all`'s 60.7% and 36 s, against 67.7% and 29 s. **The averaged model is for scoring; a single run goes on the drone,** picked by mark 3 through this chain.
4. **The cloth step's real-photo gain does not reach the chain.** Its crops gained +6.0 on the real photos in single runs ([[projects/drone/findings/finding-233-on-the-full-training-set-the|finding 233]]); on the chain the same model is among the worst. The real-photo score counts crops at a cut-off; the lock adds up answers over time, and a model that answers real strangers higher loses there. Corrected 2026-12-18: this model was run only with shifted answers, and the shift alone lets strangers in (point 2). Against `all` shifted the same way it is worse (46.6% and 230 s against 54.5% and 129 s); as trained it was not run, so the step is unproven on the chain, not shown to fail.
5. **192 px against 128 px, the same data and run:** 70.8% and 34 s against 67.7% and 29 s, within the chain's spread; the larger size costs nothing on the chain ([[projects/drone/problems/D5-the-node-cuts-crops-differently-from-training|D5]]; its time on the Pi is H11 row 9).
6. Today's model gave 67.7% and 29 s twice today (13:44 and 14:49 calls, the same build); 67.9% and 23 s on December 16 with an older build.

## Record

- About 13:44 to 14:18: `bash tools/audit/real_chain_models.sh shirt_node_first23 now_1217:...:128 base_soup_scaled:sources/downloads/yolo/scaled/base_soup5_ncnn_model:192 all_soup_scaled:... all_bright_scaled:... all_soup_unscaled_1217:...` (gazebo lane). Log: `tools/audit/results/2026-12-17/real_chain_models.log`; the node's outputs in `sources/downloads/real_lock/models/NAME/x` (not in git: the clips show faces).
- 14:49 to 15:25: the same with version 3.2's averaged model (as trained and shifted), its run 1 at 192 px and today's model again. Log: `tools/audit/results/2026-12-17/real_chain_v32.log`; exports `tools/audit/results/2026-12-17/one_scale_v32.txt`.
- 15:26 to 15:28: `one_scale.py --stretch` on both averaged models (four passes at most, the answers saturate); 16:00 to 16:13 both through the chain. Output: `tools/audit/results/2026-12-17/one_scale_stretch.txt`, `real_chain_stretch.log`.
- Totals summed from the log's per-clip lines (clip 2575 has no wearer in view).

## Leads to

- Data version 3.7, "For the owner": the model to fly stays today's (item 11); the averaged model for scoring only (item 7); the cloth step in training not taken up (item 8).
- Mark 3 of the version stays the test a new model must pass before it goes on the drone.
