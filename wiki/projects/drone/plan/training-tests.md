---
title: >-
  Training tests on the stills there are: the plan
category: projects
tags: [drone, plan, data, training]
node: plan
id: training-tests
status: current
sources:
  - "conversation: the owner, 2026-12-17: save the training tests locally as a plan"
  - "wiki findings 223 to 227"
  - "tools/audit/scoreboard.py"
created: 2026-12-17T07:00:00Z
updated: 2026-12-17T07:28:00Z
summary: >-
  Nine tests of how the shirt model is trained and picked, on the rendered stills there are, no render and no real picture in training; written, not run.
provenance:
  extracted: 0.6
  inferred: 0.35
  ambiguous: 0.05
base_confidence: 0.6
lifecycle: draft
lifecycle_changed: 2026-12-17
---

# Training tests on the stills there are: the plan

**Status:** written 2026-12-17 at the owner's request; **the owner said go at about 02:03 the same day.** Step 1 (T2, T3, T4) is training; steps 2 on wait for its result. It is Part A of [[projects/drone/plan/data-version-3-7|data version 3.7 (proposed)]] in full. No render, no new data version, no real picture in any training or validation split, nothing on the Pi.

## Why these and not more stills

Four versions since 3.2 added kinds of picture and none raised the real-photo score; the training recipe never changed ([[projects/drone/findings/finding-226-four-data-versions-since-3-2-added|finding 226]]). More stills of the same kind stop helping on real photos at about 420 ([[projects/drone/findings/finding-225-more-stills-do-not-raise-the|finding 225]]). The only real gains measured came from the training side ([[projects/drone/findings/finding-223-longer-training-does-not-help-the|finding 223]]). And real misses go with a few measurable things, not with what the versions added ([[projects/drone/findings/finding-227-real-misses-go-with-bright-cloth|finding 227]]).

## The same for every test

- **Two bases.** `base32`: version 3.2's stills (recipe `cls_p_base`, about 2 minutes a run). `base36`: with version 3.6 added (`cls_p_all`, about 6 minutes a run). Tests run on `base32` first; what wins is run again on `base36`.
- **Five runs** (seeds 1 to 5), 192 px, `tools/audit/scoreboard.py train`, inside `tools/run_watched.py` and the NVIDIA lane of `tools/heavy_guard.py`.
- **Averaged:** `tools/audit/soup.py` after each (five averages of four runs, for the ranges, and one of all five).
- **Compared** with `tools/audit/compare_versions.py` against the same base under today's recipe (25 epochs, patience 8, every layer trained, no ready-made augmentation, hue 0.008, erasing 0.2).
- **Read on four things:** the fixed rendered tests; the module test; the held-out version (T5); the real photos, beside the others until the owner says they may stop a version.
- **Against luck:** with some thirty variants one will look good by chance. A winner is trained again with seeds 6 to 10 before it is taken up, and only what holds there counts.

## The tests

| # | Test | What changes | Variants (recipe names to be made) | Needs new code | Pass mark |
|---|---|---|---|---|---|
| T1 | The averaged model as the standard | nothing trained: the averages there are | `cls_p_base_soup4`, `cls_p_all_soup4` (done) | no | done: +5.2 and +10.7 on the real photos, no loss on renders (finding 223). Waits for the owner's word to be the rule |
| T2 | Shorter training | `epochs` 8, 12, 16, `patience` 100; ten runs a side | `cls_t_e8`, `cls_t_e12`, `cls_t_e16` | no | the rule of `tools/chain_epochs.sh`; a tie goes to the shorter |
| T3 | Training that keeps what the model knew | (a) the last layer alone, the rest held (`freeze` 10): how far the untouched model gets; (b) the last layer alone for 5 epochs, then every layer for 12 at a tenth of the rate; (c) the first 4, and the first 6, layers held; (d) every layer at a third and a tenth of the rate (`optimizer` AdamW with `lr0` set: with `optimizer` auto the library sets the rate itself and ignores `lr0`) | `cls_t_head`, `cls_t_lpft`, `cls_t_fr4`, `cls_t_fr6`, `cls_t_lr3`, `cls_t_lr10` | (b): two steps in `scoreboard.py`; the others are settings | fixed tests no loss of 3 points; the held-out version better with the range clear of zero |
| T4 | Ready-made augmentation | `auto_augment` randaugment, augmix, autoaugment; `erasing` 0.4; both together for the best | `cls_t_ra`, `cls_t_am`, `cls_t_aa`, `cls_t_er4` | no | as T3 |
| T5 | Stop, pick and cut off on a version left out of training | the `val` of the recipe: for `base32` the validation crops of versions 3.3 (27 targets), 3.5 (155) and 3.6 (160); for `base36` those of 3.3 and 3.5. The left-out version's test split is the fourth score above | `cls_t_valout` | no | cut-off's spread over five runs under 0.05; real strangers above it within 1 point of 2%; fixed tests no loss |
| T6 | What in version 3.6's plain stills lowers the real score ([[projects/drone/problems/D16-what-in-version-3-6s-plain-stills-lowers|D16]]) | four recipes against `cls_p_core`: look-alikes from behind "can't tell"; the plain and the back stills together; blue-topped strangers thinned to version 3.2's share; the darker and the brighter half | `cls_t_core_lb`, `cls_t_core_back`, `cls_t_core_blue`, `cls_t_core_dark`, `cls_t_core_bright` | no (relabel rules of `pools.py`; a brightness column may have to be added to the view) | one at least 5 points over `cls_p_core` on the real photos, range clear of zero, no loss on the fixed tests |
| T7 | The cloth and the picture brighter and darker in training | value jitter skewed to the real range: the cloth from 29-37% up to 31-51%, and whole crops down to the darkest real third; as a change to the crops when a recipe's view is built, the pools untouched | `cls_t_bright`, `cls_t_dark`, `cls_t_both` | yes: a tone step in the view | the fixed tests no loss; on the real photos the brightest third of the cloth (62% found) and the darkest third of the crops (57%) not below the others |
| T8 | The drone camera's look in training ([[projects/drone/problems/D13-the-measured-camera-look-is-not-in|D13]]) | `tools/camera_look.py` as an augmentation; every test scored a second time through it | `cls_t_cam` | yes: the filter in the training's picture steps | through the filter no loss on the fixed tests |
| T9 | A number for how far rendered crops are from real ones | the general pretrained classifier's numbers for each crop, then the distance between rendered and real and how often neighbours give a crop's side away; no model is trained on real crops (changed 2026-12-17: the project keeps real footage out of every training) | none | written: `tools/audit/render_gap.py` | the number falls from version 3.2 to 3.6 (the cloth came half way) and again with T7; then it is reported for every batch |

## Order, each with its exit

1. **T2, T3, T4 on `base32`:** 13 variants, about 75 runs at 1 to 2 minutes. Exit: the best recipe named, or "today's stays".
2. **The winner again with seeds 6 to 10.** Exit: it holds, or it is dropped.
3. **T5** with that recipe. Exit: where models are stopped and cut off from now on.
4. **T6** with that recipe (25 runs at about 3 minutes). Exit: the cause in the plain stills named, or none of the four.
5. **T9**, then **T7** and **T8**. Exit: the tone step and the camera look in or out.
6. **Everything taken up, together, on `base36`:** five runs, averaged, through the node's whole chain on the real clips with all five runs, answers on one scale. Exit: a model better than today's there (67.9% on the wearer, 23 s on others), or the result written down as it is.

About 150 runs, 6 to 8 hours of the NVIDIA card in all; it can share the PC with the simulator flights.

## Commands, when the owner says go

- A recipe: a copy of `sim/shirt_render/recipes/cls_p_base.json` with `"train_overrides": {...}` (as `cls_p_base_e12.json` has) or another `"val"`.
- A run: `python -I tools/heavy_guard.py run --lane rtx NAME -- python -I tools/run_watched.py --watch sim/shirt_render/runs/audit/scoreboard/NAME_192 --minutes 6 -- python -I tools/audit/scoreboard.py train sim/shirt_render/recipes/NAME.json --imgsz 192`
- Averaged: `python -P tools/audit/soup.py NAME_192`
- Compared: `python -I tools/audit/compare_versions.py cls_p_base_192 NAME_192`
- All variants on one page: `python -I tools/audit/variants_table.py`
- The whole order as one chain, to be written like `tools/chain_epochs.sh`: `tools/chain_training_tests.sh`.

## Not in this plan

- Real pictures in training, or the model's inner averages worked out again on unlabelled real pictures: both are in published work and both are the owner's to allow (version 3.7's plan, "For the owner").
- Any render. What the stills should change is version 3.7's Part B, after this.

## Links

[[projects/drone/plan/data-version-3-7|data version 3.7 (proposed)]] · [[projects/drone/plan/data-version-process|the process]] · [[projects/drone/problems/D16-what-in-version-3-6s-plain-stills-lowers|D16]] · [[projects/drone/problems/D13-the-measured-camera-look-is-not-in|D13]] · [[projects/drone/problems/D2-too-few-training-targets-and-thresholds-picked|D2]]

## Log

- 2026-12-17, about 02:03: the owner: "commit this and run the training tests". Fourteen recipes written (`sim/shirt_render/recipes/cls_t_*.json`): `cls_t_ref` (today's recipe again, ten runs, the reference for ten-run comparisons), `cls_t_e8`/`e12`/`e16` (ten runs each), `cls_t_head`, `cls_t_lpft`, `cls_t_fr4`, `cls_t_fr6`, `cls_t_lr3`, `cls_t_lr10`, `cls_t_ra`, `cls_t_am`, `cls_t_aa`, `cls_t_er4` (five each). `tools/audit/scoreboard.py` trains a recipe's `first_stage` before its main training (T3b).
- Checked on one epoch each before the set: `cls_t_lpft` holds layers 0 to 9 in its first step, then trains every layer from the first step's weights (236 of 236 taken over) at AdamW 0.000143; `cls_t_head` holds 0 to 9; `cls_t_am` runs with AugMix; `cls_t_lr10` with AdamW 0.000143. Today's runs had AdamW 0.001429, chosen by the library.
- T5 and T6 recipes come from `tools/audit/make_training_test_recipes.py` with the settings that hold after step 2. Their views checked: T5 validation 182 targets from versions 3.5 and 3.3; T6a moves 135 look-alikes seen from behind to "can't tell"; T6b adds the back stills (861 targets); T6c leaves out 124 of 495 look-alike strangers; T6d/e the plain stills' wearer crops split at a cloth brightness of 39.8% (166 and 167 left out).
- The chain: `bash tools/chain_training_tests.sh step1`, then `step2` (the winner, seeds 6 to 10), then `t5t6`. Step 1 started 02:08, restarted 02:10 (the script had been edited while it ran; no run was lost).
- 02:28: **T7 to T9 written and tried** (the owner: "write the code for T7 to T9 while it runs"); nothing of them trained yet. `sim/shirt_render/view_steps.py`: steps a recipe may name in `view_steps` (cloth brighter, crop darker, camera look), done on its view's training pictures only after `pools.py` builds it; a changed picture goes to a new file that replaces the hard link, so the pool's file is never written (its own test checks the bytes; 50 pool files checked unchanged after three views were built). Ranges set on 300 crops: cloth gain 1.2-1.9 and shade 1.0-1.2 bring the rendered cloth to 41.2% bright (real 43.5%) and a spread of 28.6% (real 29.0%); darkening a third by 0.6-0.9 matches the real darkest third. Recipes `cls_t_bright`, `cls_t_dark`, `cls_t_both`, `cls_t_cam` come from `make_training_test_recipes.py` with the settings that hold; chain `tools/chain_training_tests_t7t8.sh`. T8's scoring: `tools/audit/score_through_look.py`. T9: `tools/audit/render_gap.py`, run: [[projects/drone/findings/finding-228-rendered-crops-are-told-from-real|finding 228]].
- 06:53: **step 1 done**, 90 runs: [[projects/drone/findings/finding-230-changing-the-training-recipe-on-version|finding 230]]. No change passes the marks; exit "today's stays". AutoAugment and AugMix gain about 5 points on the rendered tests and lose 6 to 16 on the real photos. The chain's averaged comparisons set averages of nine against averages of four; a fair five-run reference (`cls_t_ref5`) was made and used (06:54 to 07:01).
- About 07:03: step 2 with `cls_t_fr4` (first four layers held), the only change a little ahead on every measure, so that it has ten runs a side; not a winner by the marks. `step2` now also compares the new seeds' averages against `cls_t_ref5` and all ten runs together against today's ten. T5 and T6 take its settings only if it holds there; otherwise today's recipe.
- 07:31: **step 2 done: `fr4` does not hold.** Its new seeds alone: −1.6 on the fixed tests, −1.0 on the real photos, +1.0 on the module test. Ten runs a side: −1.0, +1.0, +2.0 (−1 to 6); averaged −0.2, +0.2, +2.1 (back views +6.5, −0 to 19). Dropped; **today's recipe stays** (`training_tests_settings.json` `{}`, reference `cls_t_ref5_192`). Output: `tools/audit/results/2026-12-17/training_tests_step2.txt`.
- About 07:33: T5 and T6 (`step t5t6`, 35 runs), then T7 and T8 (`tools/chain_training_tests_t7t8.sh`, 20 runs), in one background job on the NVIDIA lane.
- 09:52: **T5 and T6 done:** [[projects/drone/findings/finding-231-version-3-6s-plain-stills-make-real|finding 231]]. T5 fails (picking on left-out versions −3.3 fixed, −3.4 real; validation stays as now). T6: the plain stills make real strangers score as the wearer; the back stills recover +5.0 averaged (the one change over the mark, on averages only). T7 and T8 started 09:52.
- 11:18: **T7 and T8 done:** [[projects/drone/findings/finding-232-brighter-shirt-in-training-lifts-the|finding 232]]. T7: the cloth brighter lifts the brightest real third (62 to 67%), no loss on the fixed tests; the darker pictures fail (the darkest real third 57 to 53%). T8: the camera look meets its mark (+2 to +8 through the look on renders) and loses 5.3 on the phone photos as they are. Exit of order step 5: the cloth step in, the dark step out, the camera look to step 6 beside a model without it.
- 11:20: **step 6 started** (`bash tools/chain_training_tests_step6.sh`): `cls_t_all_bright` (base36 with the cloth step, in an aimed form: the fixed gain overshot on version 3.6.2's brighter cloth, 53.7% against the real 43.5%) and `cls_t_all_bright_cam` (with the camera look as well), five runs each, against `cls_p_all`. The node's whole chain on the real clips follows with the model that holds (`tools/audit/real_lock.sh`, the gazebo lane).
- 12:44: **step 6 done:** [[projects/drone/findings/finding-233-on-the-full-training-set-the|finding 233]]. The cloth step +6.0 on the real photos in single runs (1 to 12), +1.7 averaged, no loss on the renders; the camera look adds nothing on base36 ([[projects/drone/problems/D13-the-measured-camera-look-is-not-in|D13]] closed).
- 12:45 to 12:49: **where the cut-off comes from** (`tools/audit/cutoff_source.py`): [[projects/drone/findings/finding-234-no-rendered-source-gives-a-cut|finding 234]]. No rendered source holds on real strangers for models trained with version 3.6.2's stills; averaging steadies the cut-off. 12:45 to 12:53: `tools/audit/one_scale.py` shifts a model's answers onto today's model's scale and exports it for the node (the ncnn export now runs on this PC).
- About 13:44 to 14:18: **the node's whole chain on the real clips** (`tools/audit/real_chain_models.sh`, build `shirt_node_first23`, the gazebo lane): today's model against the averaged models of base36, of `all` and of `all` with the cloth step, shifted and not. 14:21: version 3.2's averaged model and a single run at 192 px through the same chain, to tell averaging from the stills. 15:26 to 16:13: both averaged models stretched to today's spread (`one_scale.py --stretch`) and through the chain. Results: [[projects/drone/findings/finding-235-on-the-drones-whole-chain-no|finding 235]]: today's model is not beaten; shifted answers lock on strangers; averaged models find the wearer less, stretched or not; 192 px level with 128 px.
- The sizes test ([[projects/drone/problems/C27-wearer-crops-between-200-and-550-px|C27]], `tools/chain_training_tests_sizes.sh`, `cls_t_all_nosmall`: every crop under 100 px left out of training) was stopped at 12:51 with 2.25 GB free and queued again for 20 GB free. It ran 14:37 to 15:16 and failed both marks: [[projects/drone/findings/finding-236-leaving-the-small-crops-out-of|finding 236]].
- 16:13: **the training tests are done.** What is left is the owner's: "For the owner" in [[projects/drone/plan/data-version-3-7|data version 3.7]].
