---
title: >-
  Data version 3.7: approved by the owner 2026-12-18
category: projects
tags: [drone, plan, data]
node: plan
id: data-version-3-7
status: current
sources:
  - "conversation: the owner, 2026-12-17: write every proposal into the plan for data version 3.7"
  - "wiki findings 220, 223, 224, 225, 226, 227, 228, 230, 231"
scored: 2026-12-18
created: 2026-12-17T06:50:00Z
updated: 2026-12-17T15:30:00Z
summary: >-
  The next data version, approved 2026-12-18 without its sizes row (row 3): find what in version 3.6's plain stills lowers the real-photo score, then add plain stills that show the wearer from every side at the sizes real pictures have, a job for the follow's own view (close, from behind), more close stills, and strangers dressed as real ones; judged on averaged models, with the real photos as a guard.
provenance:
  extracted: 0.6
  inferred: 0.35
  ambiguous: 0.05
base_confidence: 0.6
lifecycle: draft
lifecycle_changed: 2026-12-17
---

# Data version 3.7: approved by the owner 2026-12-18

**Status:** approved by the owner on 2026-12-18 ("Approve version 3.7"), rows 1, 2 and 4 to 8; **row 3 (the sizes) and the shade of blue are dropped.** **Rendered, trained and scored once (2026-12-18, 16:07): marks 2 and 4 met, 1, 3 and 5 missed** ([[projects/drone/findings/finding-241-version-3-7-finds-the-wearer-on|finding 241]]; why: [[projects/drone/findings/finding-243-the-nodes-older-torso-model-causes|finding 243]]). Real photos 81.2% against the base's 69.0% on averaged models; on the node's chain no run matches today's model, so it is not on the drone. The comparison sets ([[projects/drone/findings/finding-247-version-3-7s-gain-on-the-real|finding 247]]): the gain is the plain stills' and the number's. With the torso classifier trained again, run 3 passes the chain's mark: 68.5% and 34 s ([[projects/drone/findings/finding-248-the-torso-classifier-trained-on-version|finding 248]]). **Closed 2026-12-19:** nothing of its main classifier goes on the drone (version 3.2's run 1 is as good there, [[projects/drone/findings/finding-255-the-new-torso-classifier-locks-a|finding 255]]); the torso classifier trained on its stills is adopted in the simulator. **It is the base of the next version** (the owner, 2026-12-19: "Use 3.7 as the base"): [[projects/drone/plan/data-version-next|what that would carry]]. The pool is `sim/shirt_render/synthetic_data/v3.7_2026-12-18_every_side_and_follow/`; its pass marks and results are in its `MANIFEST.md`. It follows [[projects/drone/plan/data-version-process|the process]] (the best set plus new stills, one job a still, a same-size control, 2,500 stills in the first batch). Back to the [[projects/drone/drone-project-overview|project hub]].

## Where version 3.6 stands

It passes its marks on rendered pictures (+16.0 on the hard cases, +5.1 on the fixed tests) and loses on the real photos (58.3% against 65.2%), so it is the base and is not on the drone ([[projects/drone/findings/finding-220-version-3-6-passes-its-marks-on|finding 220]]). Why, fault by fault: [[projects/drone/findings/finding-224-why-version-3-6-loses-on-the|finding 224]], [[projects/drone/findings/finding-225-more-stills-do-not-raise-the|finding 225]]. In short:

- It is not the amount: on the real photos version 3.2 stops gaining at about 420 stills (57, 64, 65, 65% at 211, 422, 844 and 1,079 stills).
- Version 3.6's plain stills lower the real score, the more the lower (65.2, 60.8, 57.6%); its close and beside stills raise it (69.1, 68.0%).
- The 7.0% of real strangers it accepts is a cut-off set too low (0.11 to 0.17), not a weakness for look-alikes.
- Averaged runs take back 5 of the 7 points.
- Missing: the wearer at 200 to 550 px, the wearer close and from behind, strangers in dark tops.

## What the training tests showed (2026-12-17)

Part A was run on the stills there are, 130 trainings: [[projects/drone/plan/training-tests|the training tests]], [[projects/drone/findings/finding-230-changing-the-training-recipe-on-version|finding 230]] (the recipe), [[projects/drone/findings/finding-231-version-3-6s-plain-stills-make-real|finding 231]] (the plain stills, picking on other versions), [[projects/drone/findings/finding-228-rendered-crops-are-told-from-real|finding 228]] (the gap to real crops, the camera look). T7 and T8 were still training at 10:17.

| Row | Result | What it changes in this version |
|---|---|---|
| A1 ([[projects/drone/problems/D16-what-in-version-3-6s-plain-stills-lowers|D16]]) | **The loss is in the strangers.** With version 3.6's plain stills the model scores real strangers as the wearer: 6.4% of them over its cut-off against 0.9%. The back stills win back +5.0 on the averaged models (1 to 9; single runs 0.0); the brighter half of the wearer crops +3.9, look-alikes from behind "can't tell" +2.8, fewer blue strangers +0.2, none proven | rows 1 and 4 are aimed at the right thing: the wearer from every side, and strangers who do not look like the wearer's rendered shirt. `base` keeps version 3.6's back stills. The plain stills keep their labels (the relabel did not pass) |
| A2 | not tested again; today's results mostly repeat it (averages 2 to 8 points over single runs on the real photos), except for the recipes at a reduced rate (−3 and −7), where the runs drift too far apart to average. On the node's whole chain averaged models answer flatter and find the wearer less (42 to 61% as trained or stretched, against today's single run 67.7%; [[projects/drone/findings/finding-235-on-the-drones-whole-chain-no|finding 235]]) | averaged models for scoring and comparing; a single run goes on the drone ("For the owner", 7) |
| A3 | **Where the cut-off comes from does not fix the real strangers:** with version 3.6.2's stills every rendered source (own validation, never-trained-on generators) lets 5 to 9% of real strangers through; averaging steadies it ([[projects/drone/findings/finding-234-no-rendered-source-gives-a-cut|finding 234]]). On the node's whole chain, answers shifted to today's scale (`tools/audit/one_scale.py`) let strangers in: 129 to 230 s against today's 29; unshifted, no model trained with version 3.6.2's stills beats today's model ([[projects/drone/findings/finding-235-on-the-drones-whole-chain-no|finding 235]]) | no change to the validation; rows 1 and 4 change the strangers. Answers stay as trained; every new model goes through the chain (mark 3) |
| A4 | 12 epochs against 25, ten runs a side: −0.1 on the fixed tests, +3.0 on the real photos (−1 to 7); averaged −0.2 and +0.5 | **no change:** 25 epochs, patience 8 stay |
| A6 | last layer alone −17.7 and −29.4; last layer then all at a tenth −2.9 and −0.5; first 4 layers held +3.1 on the real photos in five runs, gone in five more; a third and a tenth of the rate no gain | **no change:** every layer trained, the library's rate |
| A7 | AutoAugment +5.2 on the fixed tests and **−16.3 on the real photos**; AugMix +5.1 and −6.2; RandAugment +3.0 and −0.9; erasing 0.4 −0.2 and −3.9 (averaged) | **no change:** ready-made augmentation stays off, erasing 0.2. It is also the clearest case for mark 2: the rendered tests alone would have picked AutoAugment |
| A8 | picked and cut off on versions 3.5 and 3.3 (182 targets): −3.3 on the fixed tests, −3.4 on the real photos, twice the spread between runs | **no change:** validation as now |
| A5 (T8) | the camera look costs 5 to 12 points on the rendered tests. Trained through it ([[projects/drone/findings/finding-232-brighter-shirt-in-training-lifts-the|finding 232]]): +2 to +8 on renders seen through the look, −5.3 on the phone photos as they are (−1.2 through the look) | in step 6 beside a model without it; kept only on the owner's call of which real pictures stand for the drone's camera |
| A9 | rendered crops told from real ones 93 to 98% of the time (chance 49 to 52%); version 3.6 a little nearer than 3.2 | reported for every batch from now; the paired stills of row 7 are measured with it |
| A10 (T7) | the cloth brighter: the brightest real third 62 to 67%, no loss on the fixed tests; the pictures darker: the darkest real third worse, 57 to 53% ([[projects/drone/findings/finding-232-brighter-shirt-in-training-lifts-the|finding 232]]) | row 7 keeps the cloth's brightness and drops the dim stills; the cloth step (aimed at the real range) goes into step 6 |

**In short:** the training recipe is not where the real-photo gap is; four kinds of change to it gave nothing, and the one kind that raised the rendered scores most lowered the real ones. What moved the real score was what the stills show and how they are labelled, and the one thing that passed was the wearer seen from behind. The version therefore changes the stills (Part B), not the recipe.

## Part A: before any render (trainings and measurements on what there is)

The tests of this part, with recipes, order and commands: [[projects/drone/plan/training-tests|the training tests]] (run 2026-12-17; results above).

Re-ordered 2026-12-17 after [[projects/drone/findings/finding-226-four-data-versions-since-3-2-added|finding 226]]: since version 3.2 four versions added variation and none raised the real-photo score, while the training recipe stayed the same. So the recipe and the way a model is picked come first (A2 to A8, minutes a run), the stills after.

| # | Change | Expected to improve | Evidence | Judged by |
|---|---|---|---|---|
| A1 | **Find what in version 3.6's plain stills lowers the real score.** Four recipes on the stills there are ([[projects/drone/problems/D16-what-in-version-3-6s-plain-stills-lowers|D16]]) | names the cause, so rows 1 and 4 change the right thing | finding 225: 65.2, 60.8, 57.6% as plain stills are added; look, shape and hard cases ruled out | one recipe 5 points over `cls_p_core` on the real photos, range clear of zero, no loss on the fixed tests |
| A2 | **The averaged model scores the version.** Five runs, their weights averaged into one (`tools/audit/soup.py`); it is what is scored and compared. The model that goes on the drone is one of the single runs, picked by mark 3 | steadier comparisons; the averaged model itself locks poorly on the node's chain (finding 235) | [[projects/drone/findings/finding-223-longer-training-does-not-help-the|finding 223]]: +5.2 and +10.7 on the real photos; between runs 69 to 71% against 61 to 70% | every mark below is read on the averaged model; single runs beside it |
| A3 | **The cut-off from crops the model's generator did not make**, and answers brought to one scale before a model is put through the lock | wrong accepts on real pictures near the 2% asked for; a fair comparison in the chain | finding 224: cut-offs 0.13 to 0.89 over 44 models, 0.5 to 7.0% of real strangers above them; [[projects/drone/problems/D2-too-few-training-targets-and-thresholds-picked|D2]] | cut-off's spread over five runs under 0.05; real strangers above it within 1 point of the rendered 2% |
| A4 | **Training length tried again with ten runs a side:** 12 against 25 epochs, each averaged | a steadier model | finding 225: 12 epochs 68.9% on the real photos (68 to 70), 25 epochs 65.2% (61 to 70); a close call by the rule (+3.7, -1 to 8) | the rule of `tools/chain_epochs.sh`, ten runs as `compare_rules.json` allows for a close call |
| A5 | **The drone camera's look in training** (softness, contrast, noise by gain: `tools/camera_look.py`), and every test scored a second time through it ([[projects/drone/problems/D13-the-measured-camera-look-is-not-in|D13]]) | pictures as the AI Camera gives them: edges 2.76 px wide against 1.58 px in the renders | [[projects/drone/findings/finding-156-the-real-cameras-look-measured-and|finding 156]]; the real photos are a phone's, three times as sharp as the renders (finding 224) | through the filter: no loss on the fixed tests, and the real photos through it not worse |
| A6 | **A training recipe that keeps what the model knew before:** on the stills there are, (a) the last layer alone first, then every layer; (b) the early layers held still; (c) a tenth of the learning rate. Each against today's recipe, five runs, averaged | a model less bent towards rendered pictures. Today every layer is trained from the first step for 25 epochs, and shorter training already does better on the real photos | [[projects/drone/findings/finding-226-four-data-versions-since-3-2-added|finding 226]]: [Kumar and others, 2022](https://arxiv.org/abs/2202.10054), about 10 points off the training kind; 12 epochs 68.9% against 65.2% at 25 | fixed tests no loss; the fixed test of the version left out of training (A8) better with the range clear of zero; the real photos beside it |
| A7 | **The library's ready-made augmentation switched on** (`auto_augment`: three kinds tried), and erasing raised from 0.2 to 0.4 | covering, odd light and odd colour learnt without rendering them: the "cover" stills gave no gain | [[projects/drone/findings/finding-226-four-data-versions-since-3-2-added|finding 226]]: it is switched off in `tools/audit/scoreboard.py`; "cover" +3.7 (-4 to 11) | as A6 |
| A8 | **Stop, pick and cut off on a version the model was not trained on:** with five generators, one is held out each time (trained on 3.2, picked on 3.3's crops, and so on) | a model picked for pictures unlike its own, which is what the drone's are | [[projects/drone/findings/finding-226-four-data-versions-since-3-2-added|finding 226]]: [Gulrajani and Lopez-Paz, 2021](https://arxiv.org/abs/2007.01434); finding 224: cut-offs 0.13 to 0.89 | real strangers above the cut-off within 1 point of 2%; the real photos not worse than picking as now |
| A9 | **A number for how far rendered crops are from real ones,** before a batch is rendered: a small model trained to tell the two apart; the nearer to chance, the smaller the gap. Real crops are read, not copied | each change to the look measured on 150 stills, not on a trained version | finding 224: the cloth came half way, the contrast not at all, and it took a whole version to see | the number falls with row 7's paired stills; it is reported for every batch |
| A10 | **The stills there are, brighter and darker in training:** a tone step when a recipe's view is built (the cloth up to the real range, whole crops down to the darkest real third); the pools untouched | the brightest and the darkest real pictures, without a render | [[projects/drone/findings/finding-227-real-misses-go-with-bright-cloth|finding 227]] | test T7 of [[projects/drone/plan/training-tests|the training tests]] |

## Part B: the stills (2,500 in the first batch)

Kept from version 3.6 as rendered again: one job a still, tall and wide stills in halves, the 30 px rule for the wearer's backs, the shared-crop rule, level heads, sleeve lettering at its real length, the new cloth look in half of the stills. Its back, cover and pose stills stay in the base and are not rendered again.

| # | Change | Expected to improve | Evidence | Judged by |
|---|---|---|---|---|
| 1 | **Plain stills that show the wearer from every side**, about a third from behind, and one rule for a back view whoever it is: firm only with 30 px in view of what tells them apart, "can't tell" otherwise ([[projects/drone/problems/C29-the-plain-stills-never-show-the-wearer|C29]]) | the real photos back to version 3.2's level and over; no lesson that a blue top from behind is never the wearer | finding 225: the wearer from behind 0 of 440 in version 3.6's plain stills (35% in version 3.2), look-alikes from behind "not target" 28 to 46% (11 to 15%); back labels moved the real score 6 to 16 points in versions 3.5 and 3.6's pilot; [[projects/drone/findings/finding-231-version-3-6s-plain-stills-make-real|finding 231]]: version 3.6's back stills added to the plain ones win back +5.0 (1 to 9) on the averaged models, the one change that passed | base + 700 new plain stills against base + 700 of version 3.6's: real photos at least +5, fixed tests no loss |
| 2 | **A job for the follow's own view: close and from behind** (1.5 to 3.5 m, the camera 1.5 to 2.6 m up, looking down 15 to 35 degrees, the wearer walking away) ([[projects/drone/problems/C26-no-close-views-of-the-wearer-from|C26]]) | the lock while the drone follows 2.5 m behind, where it sees the back at about 535 px | finding 224: 1 such crop in 1,425, none with a firm label; back views with a firm label are 111 px | its own test part +7 against the same number of plain stills; in Gazebo no drop of the lock while the wearer walks straight on |
| 3 | **Sizes as real pictures have them:** the plain stills' camera places spread so the wearer is even from 100 to 650 px; fewer under 100 px ([[projects/drone/problems/C27-wearer-crops-between-200-and-550-px|C27]]) | the wearer at 3.5 to 9 m, where the new model loses most (51% against 60%) | finding 224: 200 to 550 px is 50% of the real wearer crops, 17% of version 3.6's; under 100 px 6% of the real ones, 28% of the rendered | a count before training: at least 35% of firm crops at 200 to 550 px, at most 15% under 100 px. **Tested before any render and failed** ([[projects/drone/findings/finding-236-leaving-the-small-crops-out-of|finding 236]]): without the small crops the real middle sizes do not move (60% to 59%) and the fixed tests lose 4.3; proposed dropped ("For the owner", 10) |
| 4 | **Strangers dressed as real ones:** plain strangers added, half in dark tops, until blue is under a quarter of the other people; no look-alike taken out ([[projects/drone/problems/C28-other-people-in-the-stills-wear-blue|C28]]) | wrong accepts of ordinary people | finding 224: blue 42% of rendered strangers, 3% of real; dark 18% against 44%; dark-topped real strangers let in 2.3% against 1.4%; finding 231: with version 3.6's plain stills 6.4% of real strangers score over the cut-off against 0.9%, and fewer blue strangers alone lowers that (3.6%) without raising the found share, so the strangers have to change in kind, not only in number | wrong accepts on the real crops by top: dark no worse than 1.4%, blue no worse than version 3.6's |
| 5 | **More close stills** of version 3.6's close job (350 more) | the print's detail, which carries to every size | finding 225: 69.1% on the real photos against 60.8% for the same number of plain stills; under 150 px 58% against 43% | growth: real photos and its test part not lower with 600 close stills than with 250 |
| 6 | **More beside stills** (280 more), overlapped crops kept as now | whoever stands beside the wearer, a quarter of real sightings | finding 225: 68.0% on the real photos against 60.8%; [[projects/drone/findings/finding-205-in-the-real-footage-another-person|finding 205]]: 23% of real sightings overlapped, 3% of rendered crops | the same growth check as row 5 |
| 7 | **The cloth as bright as the real one, and some pictures as dark:** the cloth's brightness from 28-47% to 31-51% and beyond in sun, light to dark inside it from 21% to 28-31%; the dim stills dropped after training test T7 (darker pictures made the darkest real third worse). The hue is left as it is ([[projects/drone/problems/C25-the-rendered-shirt-is-a-third-darker|C25]], [[projects/drone/problems/C16-targets-in-direct-sun-are-called-not|C16]]) | the two strongest signs of a real miss | [[projects/drone/findings/finding-227-real-misses-go-with-bright-cloth|finding 227]]: found 72 / 67 / 62% by thirds of cloth brightness, 57 / 73 / 72% by crop brightness; the hue shows no effect | T7 showed the cloth's brightness matters ([[projects/drone/findings/finding-232-brighter-shirt-in-training-lifts-the|finding 232]]: the brightest real third 62 to 67%); paired stills measured by `tools/audit/version_mix.py` and the render gap (A9) |
| 8 | **A test of 150 firm targets for each new job**, rendered once | results that decide: a job's range is 10 points either way on 40 to 60 targets | version 3.6's `MANIFEST.md`; "cover" could not be judged on 81 crops | counts in the test batch before any training |

### The deck and what it should yield

Yields measured in version 3.6's first batch, firm crops of the wearer for each 100 stills: plain 64, close 62, back 39, beside 36.

| Part | Stills | Firm wearer crops expected | Wanted |
|---|---|---|---|
| Training: plain, every side, even sizes (rows 1, 3, 4) | 700 | about 385 | the control and the new core |
| Training: close from behind (row 2) | 420 | about 165 (at the back job's yield; the calibration batch measures it) | 100 |
| Training: close (row 5) | 350 | about 215 | 100 |
| Training: beside (row 6) | 280 | about 100 | 100 |
| Test: close from behind | 400 | about 155 | 150 |
| Test: plain at 200 to 550 px, every side | 350 | about 190 | 150 |
| **All** | **2,500** | | |

In cards for 50 training stills: plain 20, close from behind 12, close 10, beside 8.

### Trainings (five runs each, averaged)

- `base`: versions 3.2 and 3.6 together, version 3.6's back stills in (A1), the plain stills with their labels as now, today's training recipe (A4, A6, A7), validation as now (A8).
- `core`: base + the 700 plain stills; against base + 700 of version 3.6's plain stills (row 1).
- `follow`, `close`, `beside`: base + that job; each against base + the same number of the new plain stills.
- `all`: base + the whole batch; at a quarter, a half and all of it.

## Part C: pass marks (to be fixed before the render)

1. **The version** (`all` against `base`, averaged models): fixed rendered tests no loss of 3 points or more with the range clear of zero; the old module test no loss; each new test part +7 with the range clear of zero.
2. **The real photos as a guard** (agreed by the owner 2026-12-18): no clear loss of `all` against `base`, nor against version 3.2 (averaged 70.4%); clear means the whole range below zero. Read on the single runs and on the averaged models; a clear loss on either blocks. Version 3.6 is why: −6.9 (−14 to −1) on its single runs, but −1.4 (−7 to 4) averaged, and a single run is what flies.
3. **To go on the drone:** the five single runs through the node's whole chain on the real clips, answers as trained (A3): the run sent to the drone on the wearer at least today's 67.7% of the time and on others at most today's 29 s plus the chain's spread of about 6 s (finding 235); video test set 2; the look-alike crossings in Gazebo ([[projects/drone/problems/L13-a-walk-in-takeover-during-the-print|L13]]).
4. **The mix, counted before training:** rows 3 and 4's counts; the wearer from behind in 30 to 40% of the plain stills; 100 firm crops for each job; at least half of the wearer's firm crops plain.
5. **Steadiness:** the spread between runs on the real photos reported, and not wider than the base's.

## Order of work

1. Part A, on the stills there are (A1 to A9), the training recipe first (A2, A4, A6, A7, A8). Exit: the cause in the plain stills named, or shown to be none of the four. **Done 2026-12-17 except T7 and T8 (training) and A3:** the recipe stays; the cause is real strangers scored as the wearer; the back stills pass.
2. The owner's yes on this table; then the table into the new version's `MANIFEST.md`, the marks fixed.
3. The generator: rows 1 to 4 and 7. Paired stills for rows 1, 2 and 7 (same body, place and seed, one change), shown to the owner. A smoke test in every place.
4. A calibration batch (150 stills, test only): what the label rule gives for backs and for the new job. Exit: the yields of the deck above confirmed or the deck changed.
5. The count (`tools/audit/mix_check.py`, `version_mix.py`). A miss stops here.
6. The first batch, 2,500 stills. `distance_report.py` on it.
7. The trainings; averaged models; the scores of Part C, with the video test set.
8. Results into the `MANIFEST.md`; what joins the base; the candidates closed or kept.

**Where it stands (2026-12-18, 12:17):** steps 1 to 5 done, and the training half of step 6: the paired stills, the smoke test (26 of 26), the calibration batch, which led to three corrections (fewer blue strangers, one more stranger in a plain group, the cloth's brightness held where it turns pale), and the 1,748 training stills, with every mark of their count met. The 750 test stills are rendering after a stop of the PC; the training and the scoring follow by themselves if the test's count passes. Numbers: the version's `MANIFEST.md`.

- The generator's switches: `--v37 --jobs plain,follow,close,beside`. Renders: `bash tools/chain_v37.sh smoke`, `calib`, `first`; the count: `tools/audit/mix_v37.py`; training and scores: `tools/chain_v37_train.sh`; the node's chain on the real clips (mark 3): `tools/audit/chain_v37_node.sh`.
- Row 1's comparison changed: the base already holds all 522 plain stills of version 3.6.2, so "base + as many of version 3.6's" could not be made. In its place 3.6.2's plain stills are taken out and as many of 3.7's put in (`cls_q_swap`), against the base.

## Not in this version, and where it goes

- Trees and snow ([[projects/drone/problems/C17-targets-among-trees-are-called-not-target|C17]], [[projects/drone/problems/C18-in-snow-other-people-are-accepted-as|C18]]): rendered faults with no sign on the real photos. A later version. Direct sun is now in row 7.
- More things in front, people beside or people cut by the frame as a cure for real misses: none of the three goes with a miss on the real photos ([[projects/drone/findings/finding-227-real-misses-go-with-bright-cloth|finding 227]]). Rows 5 and 6 stay because those stills measurably helped; they are not widened further.
- A wider draw of the shade of blue in training ([[projects/drone/problems/C14-more-variation-in-the-shade-of-blue|C14]]): tried twice, 2 to 4 points on renders and no clear gain on version 3.5 ([[projects/drone/findings/finding-170-wide-hue-jitter-did-not-improve|finding 170]]). Row 7 moves the cloth's own hue instead.
- "Cover" and "pose": version 3.6's stills stay in the base; no more of them until row 8's larger tests can judge them.
- The look-alike with another print at close range ([[projects/drone/problems/C22-a-blue-long-sleeve-with-another-print|C22]]): its test in Gazebo with version 3.6's models comes first (L13).
- The real photos are two days and a phone. Nothing here asks for more footage.

## For the owner

**2026-12-18, the owner: "Approve version 3.7"**, asked with the six changes and without the sizes row. Settled by it: 1 (rows 1, 2, 4 to 8), 7 (averaged models for scoring, a single run for the drone), 9 and 10 (the shade of blue and the sizes dropped), 11 (today's model stays). Left as written, not allowed: 4 and 5 (real pictures). Item 8 (the cloth step in training): not taken up, and **unproven rather than shown bad**: on the chain it ran only with shifted answers, which let strangers in by themselves; it was worse than `all` shifted the same way (46.6% and 230 s against 54.5% and 129 s), and was never run as trained. **2 settled the same day, the owner: "Yes, let it block":** a clear loss (the whole 95% range below zero) stops the version; the real photos never pass, pick or tune anything (`compare_rules.json`, `real_photos_block`). Nothing here is open any more.

1. **The table:** every row, or which.
2. **The real photos as a guard (mark 2).** `sim/shirt_render/compare_rules.json` says they decide nothing; this would let them stop a version, never pass one. A change to that file needs the owner's word.
3. **The base.** If A1 names the cause, version 3.6's plain stills would be used with other labels, or in part, by recipe (the pool itself untouched). The process says nothing in the base is replaced or thinned.
4. **Real pictures in training.** Published work finds that a few real pictures in the last step of training close much of the gap. The project's rules keep real footage for testing only, and nothing is planned on more footage. Left as it is unless the owner says otherwise.
5. **The model's inner averages worked out again on unlabelled real pictures** (or on the drone camera's own frames): published, cheap, no labels; it puts real pictures inside the model. Left out unless the owner allows it.
6. **Part A** was run on the owner's word of 2026-12-17 ("run the training tests"); its results are above.
7. **The averaged model for scoring, a single run for the drone** (row A2): five runs averaged into one model is what is scored and compared. It steadies the cut-off (0.03 to 0.08 between runs against up to 0.42, [[projects/drone/findings/finding-234-no-rendered-source-gives-a-cut|finding 234]]) and adds 2 to 8 points on the real photos. On the node's chain it answers too flat and finds the wearer less, as trained, shifted or stretched ([[projects/drone/findings/finding-235-on-the-drones-whole-chain-no|finding 235]]), so the drone gets the single run that passes mark 3. It closes [[projects/drone/problems/D16-what-in-version-3-6s-plain-stills-lowers|D16]] and [[projects/drone/problems/D2-too-few-training-targets-and-thresholds-picked|D2]].
8. **The cloth step in training** ([[projects/drone/findings/finding-233-on-the-full-training-set-the|finding 233]]): the shirt's cloth brought to the real brightness on the training pictures, no render: +6.0 on the real photos in single runs (1 to 12), +1.7 averaged, no loss on the renders; but on the node's whole chain the same model is the worst of those tried (46.6% on the wearer, 230 s on others, [[projects/drone/findings/finding-235-on-the-drones-whole-chain-no|finding 235]]). Proposed: not taken up; row 7 renders the cloth at the real brightness instead, and the step is tried again only on version 3.7's stills, through mark 3.
9. **Dropping the shade of blue** ([[projects/drone/problems/C14-more-variation-in-the-shade-of-blue|C14]]): tried twice with no gain, and the hue shows no effect on real misses.
10. **Dropping row 3, the sizes** ([[projects/drone/problems/C27-wearer-crops-between-200-and-550-px|C27]]): its test before any render failed ([[projects/drone/findings/finding-236-leaving-the-small-crops-out-of|finding 236]]); the real middle sizes did not move and the fixed tests lost 4.3. The plain stills keep version 3.6's camera places, and row 1's back views take their share.
11. **The model on the drone stays today's** (version 3.2, run 1, 128 px; `node/config/sim.conf`): nothing tried today beats it on the node's whole chain ([[projects/drone/findings/finding-235-on-the-drones-whole-chain-no|finding 235]]). Version 3.2's run 1 at 192 px is level with it (70.8%, 34 s), and its time on the Pi was measured on 2026-12-18 ([[projects/drone/findings/finding-238-the-whole-chain-runs-over-the|finding 238]]): 40 ms a picture with one person against 27, and two people would not fit between pictures. **The node stays at 128 px** ([[projects/drone/problems/D5-the-node-cuts-crops-differently-from-training|D5]]). Version 3.7 is trained at 192 px to compare with the versions before it; the run meant for the drone is trained and put through the chain at 128 px.
