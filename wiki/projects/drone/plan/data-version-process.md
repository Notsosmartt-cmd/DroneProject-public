---
title: >-
  How a data version is built and tested: the process
category: projects
tags: [drone, plan, data]
node: plan
id: data-version-process
status: current
sources:
  - "conversation: the owner, 2026-12-16: fix the small-pilot trap with better practices"
  - "wiki findings 209 to 213"
created: 2026-12-16T05:23:35Z
updated: 2026-12-16T05:23:35Z
summary: >-
  Add to the best training set in small steps with a same-size control, instead of testing each version alone at pilot size.
provenance:
  extracted: 0.6
  inferred: 0.35
  ambiguous: 0.05
base_confidence: 0.6
lifecycle: draft
lifecycle_changed: 2026-12-16
---

# How a data version is built and tested: the process

**Status:** current; approved by the owner 2026-12-16 with a first batch of 2,500 stills and no render quota, and version 3.6 to be rendered again this way (version 3.6.2). Nothing here changes version 3.6's own result.

## The trap

More variation makes a small pilot lose, and a lost pilot keeps the training set small ([[projects/drone/findings/finding-213-nothing-of-version-3-2-was-deleted|finding 213]]). The old test asks "are 600 stills of many new things better than 600 plain ones?" The question that matters is "does adding these stills make the best model better than adding the same number of plain ones?"

## What the numbers say

| From version 3.6's pilot (650 stills rendered) | Firm target crops for training | Stills to render for 100 |
|---|---|---|
| Plain (upright, nothing worn, front or side, uncovered) | 31 | 2,100 |
| Bent or sitting | 39 | 1,700 |
| Something worn | 48 | 1,400 |
| Back view | 48 | 1,400 |
| Nearer than 4 m | 27 | 2,400 |
| Somebody beside | 22 | 3,000 |
| Covered by a thing | 12 | 5,400 |

- A full batch of 2,000 stills of version 3.6 as it is would hold about 95 plain target crops. Version 3.2's batch holds 385. It would take about 8,000 stills to reach that. **So a full batch alone does not cure the trap.**
- Versions 3.2 and 3.6 can be trained together: the same label scheme, and version 3.6's rule changes none of version 3.2's 2,600 training labels. Version 3.6 only keeps some back views (24 to 36 px of print) that version 3.2 left out.

**Where the stills go**, training part only for the wearer:

| Step | Version 3.2 | Version 3.6's pilot |
|---|---|---|
| Rendered | 1,680 | 650 |
| In the training part | 1,079 (64%) | 450 (69%) |
| The wearer is in them | 803 (74%) | 275 (61%) |
| Found by the detector | 649 (81%) | 218 (79%) |
| Clear enough for a firm label | 431 (66%) | 139 (64%) |
| and upright | 431 (100%) | 100 (72%) |
| and nothing worn | 431 (100%) | 65 (65%) |
| and not from behind | 385 (89%) | 37 (57%) |
| and not covered, nobody beside | 385 (100%) | 31 (84%) |
| **Plain for each 100 rendered** | **22.9** | **4.8** |

Up to the firm label the two do about as well (26 and 21 for each 100 rendered). The plain ones go in the last steps: every variation is drawn by itself for every still, so most stills carry two or three at once, and the shares multiply (0.72 x 0.65 x 0.57 x 0.84 = 0.22). More stills of the same mix keep the same 22%.

## The rules

1. **Build on the best set.** A new version is the best training set so far plus new stills. Nothing in the base is replaced or thinned.
2. **A fixed plain core.** At least 60% of the wearer's training crops are plain (a starting value: version 3.2 has 89%, version 3.6 had 22%). Checked by a count before training.
3. **One module a step.** A module is one kind of variation, or two that belong together, switched on in stills that are plain in everything else. No step brings in nine.
4. **Size by what it must teach, not by render time.** At least 100 firm target crops of the new kind for training and 150 for its test (starting values; 60 was the first idea, but a share near 80% is then uncertain by 10 points, against 6 at 150). Stills are aimed at the new kind, so that most of them hold it; the table's last column is what happens when they are not.
5. **A same-size control decides.** Base + module against base + the same number of plain stills. This takes out "more data is better", which the old comparison mixed in.
6. **Two questions, both written down first:** is the module's own test better (by 7 points or more), and has the plain test not become worse (by 3 points or more)? A module that helps its own case and costs nothing joins the base.
7. **Look at the growth curve before dropping anything.** Train at a quarter, half and all of the new stills. Still rising at the end: "needs more", not "failed". Flat or falling: drop it.
8. **A count before any render or training:** plain share, firm crops for each module, distance and view mix against the best set. A miss stops the run. Version 3.6's 22% would have been caught here.

9. **Deal the variations out, do not draw them.** Each still is given its job before it is rendered: core (plain), or one named module. No still carries two modules, except a small set made to test mixtures. This is the change that turns 4.8 plain crops for each 100 stills back into about 23.
10. **The wearer in 85% of the training stills** (61% in version 3.6's pilot). Other people still appear in nearly all of them. ^[inferred]
11. **No test part in a training batch.** A third of each pilot goes into a test of about 50 targets that can decide nothing. Two fixed sets instead, rendered once: the judge (versions 3.1 to 3.3, as now) and a module test with at least 150 firm targets for each kind, close range included.
12. **One fixed validation set for every version**, half core and half modules, at least 200 firm targets. Today each version stops its training and picks its cut-off on its own set (48 targets in version 3.2, 160 in 3.6), which adds differences that are not the training stills'.

**What 2,000 stills give:** as version 3.6 drew them, about 430 firm targets, 95 of them plain. Dealt out on top of version 3.2's 385 plain ones: about 420 firm targets in four modules of about 100 (at 21 to each 100 stills). ^[inferred]

The judge, the 2% rate and the ranges of `sim/shirt_render/compare_rules.json` stay.

## What it costs

Sizes are set by firm target crops, not by stills, so the stills are a range.

| | Training stills | Checking stills | Together |
|---|---|---|---|
| First round | 1,000 (500 aimed at the module, 500 plain for the control) | 950 to 1,500 (200 firm targets for the shared validation set, 150 for the first module's test) | about 2,000 to 2,500, 4 to 5 h |
| Each later module | 500 (the control is used again) | 400 to 750 (its own 150 firm test targets, rendered once) | about 900 to 1,250, 2 to 2.5 h |

The low end is 37 firm targets for each 100 stills, expected with the wearer in 85% of them ^[inferred]; the high end is today's yield (27 in version 3.6's validation batch, about 20 in its near test). A trial of 100 stills measures it first; rendering stops when the count is reached. Version 3.6's pilot was 650 stills for nine ideas.

## Version 3.6 under this process

The owner's choice: all of it at once, 2,500 stills, in place of one module after another. The stills carry their job, so each module is still trained and judged by itself against the same number of core stills (`cls_p_close`, `_back`, `_beside`, `_cover`, `_pose` against `cls_p_control`). Changes, pass marks and results: the `MANIFEST.md` of `sim/shirt_render/synthetic_data/v3.6.2_2026-12-16_one_job_a_still/`.

## Training length and averaging

Measured 2026-12-16 ([[projects/drone/findings/finding-223-longer-training-does-not-help-the|finding 223]]): 12, 25, 50 and 100 epochs end within a point of each other, so 25 with patience 8 stays. Five starts are trained as before, and their averaged weights are the model that is scored for use: better in every comparison, up to 10.7 points on the real photos.

## Added with version 3.7 (approved by the owner 2026-12-18)

From [[projects/drone/findings/finding-224-why-version-3-6-loses-on-the|finding 224]] and [[projects/drone/findings/finding-225-more-stills-do-not-raise-the|finding 225]]; each is a row of [[projects/drone/plan/data-version-3-7|data version 3.7 (proposed)]]:

13. **The averaged model scores the version; a single run goes on the drone.** Five runs, their weights averaged; marks are read on it, single runs beside it (row A2). On the node's chain averaged models lock worse ([[projects/drone/findings/finding-235-on-the-drones-whole-chain-no|finding 235]]).
14. **The validation set stays as it is, and answers go to the lock as trained.** Tried and dropped 2026-12-17: no rendered source gives a cut-off that holds on real strangers ([[projects/drone/findings/finding-234-no-rendered-source-gives-a-cut|finding 234]]), and shifting answers to one scale lets strangers in (finding 235).
15. **The real photos as a guard: agreed by the owner 2026-12-18** ("Yes, let it block"), in `compare_rules.json` from version 3.7 on. They can stop a version, never pass one: a clear loss against the base, or against version 3.2, blocks it. Read on the single runs and on the averaged models; a clear loss on either blocks. Version 3.6 is why: −6.9 (−14 to −1) on its single runs, but −1.4 (−7 to 4) averaged, and a single run is what flies.
16. **Steadiness is reported:** the spread between runs on the real photos, not wider than the base's (mark 5).
17. **"Plain" means upright, nothing worn, uncovered, nobody beside, from any side.** Until now it left back views out, and version 3.6's plain stills never show the wearer from behind (row 1). This changes rule 2's count.
18. **The count before training also checks sizes and strangers' tops** against the real crops: firm crops at 200 to 550 px, under 100 px, blue and dark tops among the others (rows 3 and 4). This widens rule 8.
19. **More stills of a kind the real photos do not reward are not a way forward:** version 3.2 gains nothing on them past about 420 stills. A version is judged by what kinds it adds.
20. **The training recipe and the way a model is picked are tried before any render** ([[projects/drone/findings/finding-226-four-data-versions-since-3-2-added|finding 226]]): they cost minutes a run, and the only real gains measured so far came from them. A version's trainings use the best recipe found, held fixed for every comparison inside the version.
21. **A change to the stills has to answer a gap seen on the real crops** (a size, a view, a look that is missing), not add a kind for its own sake; and how far rendered crops are from real ones is measured for every batch (row A9).
22. **Before a kind of picture is added, the real crops are asked whether it goes with a miss** (`tools/audit/real_miss_factors.py`, [[projects/drone/findings/finding-227-real-misses-go-with-bright-cloth|finding 227]]): things in front, people beside and cut people did not; cloth brightness, dark pictures and size did.

## Learned from version 3.7 (2026-12-18 and 19)

23. **A mark on a test part is written after the base has been scored on it.** Version 3.7's +7 on its new parts could not be reached: the base already stood at 93.6 and 95.2% ([[projects/drone/findings/finding-241-version-3-7-finds-the-wearer-on|finding 241]]).
24. **The main and the torso classifier are trained from the same stills and judged as a pair.** The torso classifier of 2026-12-10 called a patterned fleece the shirt and spoke for every newer main classifier that hesitated ([[projects/drone/findings/finding-243-the-nodes-older-torso-model-causes|finding 243]]); trained again it halved the seconds on strangers ([[projects/drone/findings/finding-248-the-torso-classifier-trained-on-version|finding 248]]).
25. **All five runs of the standing version go through the same test as the new one's.** Today's main classifier is the best of version 3.2's five on the node's chain (67.7% against 58 to 64): a mark that asks a new version to equal it asks for a lucky run ([[projects/drone/findings/finding-243-the-nodes-older-torso-model-causes|finding 243]]).
26. **The flights of the follow logic are part of the judgement,** by `tools/one_button/takeoff_set.sh`, about an hour for 76 flights: the crop scores showed a loss of 3 points on real photos, the flights showed five lost take-offs of twelve mended ([[projects/drone/findings/finding-255-the-new-torso-classifier-locks-a|finding 255]]).
27. **Wrong answers are looked at before they are explained:** which person, which of the two classifiers. The first reading of version 3.7's miss (the new model is fooled by the pattern) was wrong; asking each model by itself on the same crops showed it.
28. **A run trains to its last epoch and the model kept is its last 4 epochs averaged** (`"keep_last_epochs": 4` in the recipe). Kept by validation, seven runs of version 3.7 gave 57 to 79% on the real photos and the best one was called the model; made this way five runs give 71 to 75% ([[projects/drone/findings/finding-263-a-run-kept-by-validation-is|finding 263]], [[projects/drone/problems/D19-single-training-runs-differ-by-up-to|D19]]). A version compared by single runs kept by validation is compared by a draw.

The tests for rules 13 to 20, with recipes and order: [[projects/drone/plan/training-tests|the training tests]].

## Links

[[projects/drone/plan/data-version-3-7|data version 3.7 (proposed)]] · [[projects/drone/plan/data-version-3-6|Version 3.6's nine rows]] · [[projects/drone/findings/finding-212-version-3-6s-pilot-fails-its-pass|finding 212]] · [[projects/drone/problems/D1-the-next-data-version-3-5-is-not|D1]]
