---
title: >-
  Training data quality for the shirt classifier and the two-class detector
category: references
tags: [drone, synthetic-data, data-quality, classifier, detector]
sources:
  - https://docs.ultralytics.com/yolov5/tutorials/tips_for_best_training_results/
  - https://docs.ultralytics.com/guides/data-collection-and-annotation/
  - https://docs.ultralytics.com/guides/model-training-tips/
  - https://arxiv.org/abs/2103.14749
  - https://arxiv.org/abs/1811.12231
  - https://arxiv.org/abs/1911.00068
  - https://docs.cleanlab.ai/stable/cleanlab/datalab/guide/issue_type_description.html
  - https://docs.cleanlab.ai/stable/tutorials/object_detection.html
  - https://docs.voxel51.com/brain/index.html
  - https://github.com/visual-layer/fastdup
  - https://ar5iv.labs.arxiv.org/html/1801.01401
  - https://github.com/GaParmar/clean-fid
  - https://arxiv.org/abs/1505.07818
  - https://ar5iv.labs.arxiv.org/html/1804.06516
  - https://arxiv.org/html/1907.07061v1
  - https://ar5iv.labs.arxiv.org/html/2112.09290
  - https://arxiv.org/abs/1902.09967
  - https://ar5iv.labs.arxiv.org/html/1812.02162
  - https://ar5iv.labs.arxiv.org/html/2012.04268
  - https://arxiv.org/abs/2202.06934
  - https://scikit-learn.org/stable/modules/learning_curve.html
  - https://arxiv.org/abs/1707.02968
created: 2026-12-04T00:00:00Z
updated: 2026-12-04T03:00:00Z
summary: >-
  What makes training data good for step 1 (shirt classifier on person crops, fine-tuned from a pretrained model) and step 2 (one detector with person and target classes), how to measure it across a whole set, what published synthetic-data work found, and how this project's data measures up.
provenance:
  extracted: 0.65
  inferred: 0.3
  ambiguous: 0.05
base_confidence: 0.6
lifecycle: draft
lifecycle_changed: 2026-12-04
---

# Training data quality for the shirt classifier and the two-class detector

> Read 2026-12-04. Numbers from papers and docs are the sources' own claims, not checked here; (S) marks a point taken from a search summary rather than the page. Hub: [[projects/drone/drone-project-overview]]. Data so far: [[references/drone-synthetic-shirt-data]]. Assets and lighting: [[references/drone-render-assets-and-lighting]].

The two steps: **step 1** keeps the stock COCO person detector and adds a yes/no shirt classifier on each person crop (YOLO11n-cls, 128 px, fine-tuned). **Step 2** is one detector trained with two classes, person and target (YOLO labels `class cx cy w h`, 0 person, 1 target), small enough for the Pi 4.

## What "good" means
| Quality | Step 1 (crops) | Step 2 (frames) | Source |
|---|---|---|---|
| Matches where it will run | crops cut by the same detector at the drone's resolution; same lights, seasons, angles | same camera, height, light and weather as flight | Ultralytics tips |
| Correct, complete labels | every crop's class right; the real crops were reviewed by eye | every person in every frame boxed, boxes tight and consistent; partial labelling "will not work" | Ultralytics tips; label errors average at least 3.3% even in benchmark test sets (arXiv 2103.14749) |
| Coverage | every heading (backs as well as fronts), distance, light, background, pose, partly hidden | same, plus small people at the detector's input size | PersonX (ar5iv 1812.02162): missing a continuous range of viewpoints hurts more than missing random ones; one orientation alone cost up to 6% mAP |
| Hard negatives | the same shirt without print, plain blues, navy, other printed long sleeves | people who are not the target in the same frames | re-identification models lean on clothing colour (S, AIES) |
| No shortcuts | nothing only the target has (fabric texture, body, trousers) | same | networks favour texture over shape (arXiv 1811.12231); this project's first classifier learned the target's fabric |
| Background-only frames | n/a | 0-10% of frames | Ultralytics tips |
| Size | a few hundred objects per class to start transfer learning; 1,500 images and 10,000 instances per class for best results | same | Ultralytics docs |
| Clean splits | near-copies kept in one split; test never seen in training | split real footage by clip or day | Ultralytics training tips |

## Measuring it across a whole set
- **Label problems:** confident learning (cleanlab) ranks likely label errors from out-of-sample model scores; its object-detection module flags missed, wrong-class and badly placed boxes and scores each image 0-1 (needs K-fold predictions). arXiv 1911.00068; cleanlab docs.
- **Duplicates, leakage, outliers, hardness:** FiftyOne Brain (uniqueness, representativeness, mistakenness with possible missing and spurious boxes, hardness, near-duplicates, leaky splits from embeddings); fastdup (duplicates, outliers, blurry images; Windows through WSL2 only).
- **Render-to-real gap:** KID is unbiased at small sample sizes where FID is not (ar5iv 1801.01401; clean-fid computes both). A domain classifier on embeddings (how well "rendered or real?" can be told apart; proxy A-distance from arXiv 1505.07818) is a second view. Several recent studies found FID often fails to predict whether synthetic data helps the final model (S). Real-test results decide; gap scores only guide.
- **Learning curves:** train on 25/50/100% and score on real data; a still-rising curve means more data helps, a flat one means different data is needed (scikit-learn docs). Vision performance tends to rise with the logarithm of data size (arXiv 1707.02968).

## What synthetic-data work found
- **Variety over realism:** randomised, non-photoreal car renders beat photoreal Virtual KITTI for two of three detectors; random textures and varied light mattered most in the ablation (ar5iv 1804.06516). The most realistic synthetic set did not train the best model in a person and car study (arXiv 1907.07061).
- **Real data on top:** synthetic pretraining then fine-tuning on real beat either alone. With 641 real person images, box AP rose from 13.8 to 42.6 with synthetic pretraining; the gain shrank as real data grew to 64,115 images (57.4 against 56.7), and synthetic-only scored far lower (PeopleSansPeople, ar5iv 2112.09290). Synthetic plus 10% real matched full real on several recall measures, but 2.5-5% real did not; fine-tuning after pretraining was steadier than mixing (arXiv 1907.07061).
- **Fully synthetic can work** with a curriculum that shows every pose and condition evenly (arXiv 1902.09967).
- **Clothing realism:** real clothing textures beat generated patterns for synthetic re-identification (64.5% against 61.0% Market rank-1), and more cameras and scenes helped (UnrealPerson, ar5iv 2012.04268).
- **Small people from drones:** objects are often under 30 px (S); slicing images into tiles raised AP 5.1-6.8, and fine-tuning on slices raised it by 12.7-14.5 in total (SAHI, arXiv 2202.06934).

## This project's data, measured (2026-12-04, `sim/shirt_render/data_audit.py`)
Version 1 (the data behind the first classifier):

| Check | Result | Reading |
|---|---|---|
| Crops per split (target / other) | train 7,031 / 7,919; val 707 / 1,428; test 913 / 1,945 | enough by count |
| Hard look-alikes among "other" | train 100% blue or navy tops (a balancing bug); val and test 65% | training had no other colours |
| Same shirt without print in training | none | the hardest negative was missing |
| Target crops by distance, height, visibility, light | no band under 30 crops; 87% of training targets at least 95% visible | coverage by distance fine; people rarely hidden |
| Near-copies (256-bit image hash, at most 10 bits apart) | 1.2% of training crops have a twin in training; 0.8% of test crops have one in training | no leakage between splits |
| Colour and texture alone, target against plain blue/navy look-alikes | 74% (train), 69% (test), against 50% if only the print separated them | a cheap fabric cue exists; matches the print-removed result (42% accepted) |
| Rendered against real target crops, pretrained features | fully separable; 3.6% of real crops within the renders' own neighbour distance | large render-to-real gap |
| Frames (step 2) | 7,400 frames; target in 92%; no background-only frames; 21% of people 16-32 px tall at a 320 px input | too few frames without the target; many small people for a Pi-sized input |

Window-copy renders against the real crops (same measure, 240 rendered crops each, camera matched): median distance from a real crop to its nearest render, over the renders' own neighbour spacing, was 3.0 for the old person, 2.8 with the fitted shirt cut and 2.0 with the Poly Haven sky and lawn (5.1% of real crops within the renders' spacing, against 0%). All three stay fully separable by a linear test. The realistic setting moved the renders closer in the pretrained network's eyes even though the classifier's back-view scores did not follow.

**KID** (clean-fid, Inception weights downloaded 2026-12-04, 95.6 MB, SHA-256 in `sources/downloads/models/cleanfid/`): lower is closer to the 253 real target crops. Two random halves of the real crops score 0.001-0.003 (noise floor); the clear-glass video against the hazy one scores 0.166.

| Rendered set | KID to the real crops |
|---|---|
| Window copy, old person | 0.215 |
| Version 1 training target crops (1,000 sampled) | 0.208 |
| Window copy, fitted shirt cut | 0.190 |
| Window copy, Poly Haven sky and lawn | 0.165 |

So the latest renders differ from the real crops about as much as the two real videos differ from each other, and each improvement moved KID down, in step with the feature-distance measure above.

### Learning curve on version 1 (2026-12-04, `sim/shirt_render/learning_curve.py`)
Same training settings as the first classifier; subsets drawn by whole scene; each model's threshold set on its own validation crops.

| Training share | Draw | Target crops | Rendered test found | Others wrongly accepted | Print removed accepted | Real found | Real backs | Real sides | Real fronts |
|---|---|---|---|---|---|---|---|---|---|
| 25% | 1 | 1,721 | 94.1% | 1.9% | 35.5% | 59.3% | 10.1% | 58.5% | 93.6% |
| 25% | 2 | 1,758 | 94.5% | 4.0% | 36.4% | 81.8% | 49.3% | 90.8% | 100% |
| 50% | 1 | 3,470 | 92.9% | 4.0% | 36.8% | 70.0% | 24.6% | 78.5% | 98.9% |
| 50% | 2 | 3,495 | 96.1% | 4.3% | 41.2% | 64.4% | 11.6% | 67.7% | 98.9% |
| 100% | seed 0 | 7,031 | 95.5% | 1.6% | 41.7% | 68.4% | 20.3% | 76.9% | 98.9% |
| 100% | seed 1 | 7,031 | 95.3% | 2.2% | 38.6% | 66.0% | 17.4% | 70.8% | 97.9% |

- The rendered test is flat from 25% to 100% (93-96%): more of the same data adds nothing there.
- On the real crops, which subset was drawn matters far more than how much: two 25% draws gave 59% and 82% (backs 10% and 49%); retraining all of the data with another seed moved real results only 2-3 points. Real back views are decided by chance features of the subset, not by the amount of data.
- More version 1 data made the print-removed shirt pass slightly more often (36% to 39-42%): the fabric shortcut grows with training.
- Conclusion: version 1 needs different data (same-cloth negatives, back views, real-looking settings, real crops), not more of it.

### Tools installed (2026-12-04)
cleanlab 2.9.0 and clean-fid 0.1.35 in the project's Python; FiftyOne 1.22.1 in its own environment (`.venv-fiftyone`, git-ignored), because it would have upgraded numpy and Pillow and added a second OpenCV build to the main one; its usage reporting is turned off in `%USERPROFILE%/.fiftyone/config.json`. cleanlab starts worker processes, so on Windows it must run from a script file with a main guard (a script piped on stdin left workers stuck). FiftyOne works from embeddings computed in the main environment and saved to disk.

### cleanlab and FiftyOne on version 1 (2026-12-04)
Out-of-fold scores: five classifiers, each trained on four fifths of the training scenes (same settings as the first model), scored the fifth they never saw; validation and test crops were scored by the full model (`sim/shirt_render/kfold_scores.py`). Features: the pretrained classifier's embeddings (256 numbers per crop). cleanlab's Datalab front-end needs extra packages, so its core functions were used (`cleanlab_crops.py`); FiftyOne ran in its own environment (`fiftyone_crops.py`) and its dataset `v1_crops` is kept for browsing.

| Check | Result |
|---|---|
| Label issues, crops (confident learning) | 105 of 19,943 (0.5%); 0.4% of training, 0.8% of val and test |
| Label issues, detector frames (stock detector as reference, `cleanlab_frames.py`) | 32 of 7,400 frames flagged (0.4%); no missed people; 670 of about 26,700 boxes (2.5%) placed differently from the detector |
| Outliers (most unusual 1% by feature distance) | most often non-blue people (white 4.5%, grey 5.8%, red 3.5%, black 3.5% of their crops) |
| Out-of-fold accuracy by group, threshold 0.5 | targets 96-97%; blue and navy look-alikes 98-99.5%; red 79%, black 83%, white 87%, grey 88% (these colours were never in training) |
| Near duplicates (FiftyOne, default 0.2 cosine distance) | 1,599 crops in 671 groups (8%) |
| Leaky splits (FiftyOne) | 188 of 2,858 test crops and 125 of 2,135 val crops close to a training crop: about the same rate as near duplicates in general, so similarity of the simple scenes, not split leakage (the 256-bit hash check agrees) |
| Uniqueness / representativeness | the same across train, val and test (median uniqueness 0.74-0.77) |

What the flagged items show (looked at by eye, 48 strongest label issues and the 12 worst frames):
1. **Crops with two people.** Many flagged "other" crops contain part of the target or another blue top standing close; the label belongs to the box's person, but the crop shows both. Overlapping people need a rule: drop or relabel crops whose box overlaps another person's.
2. **Targets that cannot be told by eye.** Many flagged targets are back or side views where neither the heart nor the sleeve lettering shows: correct by identity, but visually a plain blue top. The real back-view failures are the same case. Labelling by visible evidence (print or lettering in view) rather than identity, with the tracker carrying identity between sightings, would remove the contradiction.
3. **Detector boxes for partly hidden people.** Version 1 boxes cover the whole projected body, hidden parts included; the stock detector (trained on COCO's visible-extent boxes) boxes what shows. Step 2 labels should use visible-extent boxes, from the render's person mask.
4. Otherwise the labels are clean: no missed people, no split leakage, and under 1% flagged.

### Decision: label by what shows, and lock on then remember (2026-12-04)
- **Three labels for every person crop** (and as box classes for step 2): target (heart or sleeve lettering in view), not target (a front or sleeve in view without the print), can't tell (no print-bearing area in view well enough). In renders a print-area mask decides by visible pixel count; real crops are labelled by eye with the same questions. Rule and limits: `docs/DATA_QUALITY_SPEC.md`, point 8.
- **Why not identity labels:** where no print shows (arms over both sleeves, hidden, too far), the shirt looks like a plain blue top, so identity labels put identical-looking crops under opposite labels. (The version 3 calibration seemed to show print in every rendered back view; that came from the identification-pass fault found 2026-12-04, which put the front heart print on backs. Real back crops do show the sleeve lettering from behind, but small; the share of plain-back crops has to be measured again from fixed renders.) The model then leans on accidental render differences: version 1 accepted 95% on rendered tests, 20% of real backs, and 10-49% of real backs between learning-curve runs (guessing). A confident wrong "target" on a stranger's plain back is the failure that makes the drone follow the wrong person.
- **The concern that the model turns lazy and answers "can't tell" for everything:** real, from fuzzy labels, class imbalance or hard small crops. Answered by a measured labelling rule, balanced classes, and limits checked on every model: front views at 5-10 m called target at least 95%; "can't tell" on crops that show evidence at most 15%; target wrongly given at most 2%. A wrong "can't tell" only delays confirmation.
- **Memory lives in the tracker, not the model:** the tracker keeps each person's track; a per-track evidence score rises on "target", falls on "not target", barely moves on "can't tell" and fades slowly (20 s half-life). Lock on at a clear score with no rival; keep the lock through the plain back; drop it only on repeated "not target" or a lost track; a crossing stranger starts at zero. Formula and tests: `docs/SIM_PLAN.md`, Phase 6. Off-the-shelf trackers (ByteTrack, BoT-SORT, DeepSORT, the last two with appearance features) do the same "who" part; Ultralytics has ByteTrack and BoT-SORT built in for PC tests.
- Before the decision the node had no vision in the loop: it took one target position per message from the simulator's ground-truth bridge, with the 0.5 s coast, 3 s hover and hand-back rules.

### Solo grid, version 1 classifier (2026-12-04, `sim/shirt_render/grid_score.py`)
The target alone in each of the seven downloaded scenes, 12 headings (30-degree steps) x 5 / 10 / 15 m x the three held-out skies (one each of sun, low sun, overcast): 108 images per scene, 756 in all, camera 4 m up, auto-exposure. The stock detector cut the crop as in flight; the first classifier's threshold (0.87) decided. Results in `sim/shirt_render/learning_curve/grid/` (git-ignored; `grid_scores.json`, `grid_map.png`).

| Heading (0 = front, 180 = back) | 0-90 | 120 | 150 | 180 | 210 | 240 | 270-330 |
|---|---|---|---|---|---|---|---|
| Accepted, all scenes and skies | 100% | 83% | 40% | 27% | 43% | 59% | 94-100% |

- Person found by the stock detector in 754 of 756 images (both misses at 15 m in Pine Ridge); accepted 78.6% overall.
- By view: front 100%, side 89%, back 36.5%. The real window footage gave fronts 98.9%, sides 76.9%, backs 20.3%: the grid reproduces the real back-view failure, so it is a fair stand-in for that problem.
- By scene: City 69%, Pine Ridge 73%, Grassland and Grass and trees 78%, Summer Garden 80%, Winter Forest 81%, Desert Highway 94%. By light: overcast 73%, sun 81%, low sun 82%. Distance hardly matters (77-81%).
- Version 3 calibration showed the sleeve lettering in every rendered back view, so these rejections are the model's failure, not missing evidence: a version 3 model should accept most of them.
- The colour check passes 100% everywhere except Winter Forest (35%; snow light shifts the blue).
- Spec point 8's first limit (front views at 5 and 10 m called target at least 95%) is met by version 1 (100%); the grid will be scored again, unchanged, for every new model.

The tool's checks are rules of thumb: the 30-crop floor, the 50% shortcut baseline and the neighbour-distance coverage are this project's choices, not published limits. cleanlab and FiftyOne were run on version 1 (above).
