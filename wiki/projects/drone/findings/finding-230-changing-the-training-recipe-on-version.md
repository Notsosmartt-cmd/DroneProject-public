---
title: >-
  Finding 230: Changing the training recipe on version 3.2's stills: nothing passes; ready-made augmentation trades real photos for renders
category: projects
tags: [drone, finding, audit]
node: finding
id: 230
number: 230
status: recorded
sources:
  - "conversation"
created: 2026-12-17T12:02:23Z
updated: 2026-12-17T12:02:23Z
summary: >-
  Training tests step 1 (T2 to T4, 90 runs on version 3.2's stills): no change of length, held layers, rate or ready-made augmentation passes the marks; AutoAugment and AugMix raise the rendered tests by about 5 points and lower the real photos by 6 to 16; holding the first four layers is the only change a little ahead everywhere
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-17
---

# Finding 230: Changing the training recipe on version 3.2's stills: nothing passes; ready-made augmentation trades real photos for renders

## What was found

Step 1 of the [[projects/drone/plan/training-tests|training tests]]: thirteen changes to how the shirt classifier is trained, all on version 3.2's stills (`base32`), against today's recipe (25 epochs, patience 8, every layer trained, the library's AdamW at 0.001429). Ten runs a side for the epoch lengths, five for the rest; 192 px.

1. **No change passes the marks written before the run.** T2's rule (more found on the fixed rendered tests with the range clear of zero, and not less on the real photos) and T3/T4's (no loss of 3 points on the fixed tests, and the version left out of training better with the range clear of zero; for `base32` that is the module test, version 3.6) are met by none. Exit of step 1: today's recipe stays.
2. **Ready-made augmentation makes the rendered tests and the real photos part ways.** Averaged models, five runs a side: AutoAugment +5.2 points on the fixed rendered tests (2 to 8) and **−16.3 on the real photos (−23 to −11)**; AugMix +5.1 (1 to 8) and −6.2 (−10 to −3); RandAugment +3.0 and −0.9. The cut-off these models take from rendered validation lets 3.7 to 5.5% of real strangers through instead of about 1%. Judged on the renders alone, AutoAugment would have been taken up and the drone would have found the wearer less often.
3. **The last layer alone is far short** (`freeze` 10): −17.7 points on the fixed tests and −29.4 on the real photos. What the pretrained network already knows does not separate the wearer; the inner layers have to learn it. The two-step version (last layer first, then all at a tenth of the rate) loses 2.9 and 0.5; a third and a tenth of the rate lose 0.7 to 4.2 on the fixed tests and the tenth is worse when averaged (−10.6 and −14.1).
4. **Holding the first four layers (`fr4`) is the only change a little ahead on every measure**, none clear of zero: single runs −0.3 on the fixed tests, +3.1 on the real photos (−2 to 8), +3.1 on the module test (−1 to 8), close views +6.2 (1 to 13); averaged +0.7, +1.6, +1.3, back views +7.7 (−0 to 23). Holding six layers does not help (−1.3, −1.9, −4.3).
5. **Shorter training changes nothing proven.** Twelve epochs: −0.1 fixed, +3.0 real (−1 to 7) single; −0.2 and +0.5 averaged. Eight epochs loses (−2.7 fixed single, −4.2 averaged); sixteen −0.9 and −2.0.
6. **Erasing 0.4** leaves the fixed tests (+0.4 single, −0.2 averaged) and lowers the real photos (−3.3 single, −3.9 averaged, −7 to −1).

Why (inferred): the rendered tests are made by the same generator as the training stills, so augmentation that makes the model indifferent to colour and contrast shifts within renders scores well there; the real photos differ in ways the augmentation does not imitate (finding 228: renders are told from real crops 93 to 98% of the time), and the colour distortions of AutoAugment and AugMix also blur the shirt's own colour, which is the cue that carries to the real photos.

## Record

- Step 1 ran 02:10 to 06:53 (`bash tools/chain_training_tests.sh step1`, NVIDIA lane), all 90 runs exit 0. All variants on one measure: `tools/audit/results/2026-12-17/training_tests_step1.txt`; the full comparisons are in that run's output.
- **The averaged comparisons of the step-1 chain were lopsided:** today's recipe had ten runs, so each of its averages held nine models against the variants' four, and averages of more models score higher by themselves. A fair reference was made 06:54 to 07:01: `cls_t_ref5` (today's recipe seeds 1 to 5, copied), averaged, every five-run variant compared against it: `tools/audit/results/2026-12-17/training_tests_step1_fair_soups.txt`. The numbers in point 2 to 4 for averages are from it; the epoch lengths (ten runs each) are compared against the ten-run reference.
- Step 2 started about 07:03: `fr4` trained again with seeds 6 to 10, then all ten runs against today's ten (`tools/audit/results/2026-12-17/training_tests_step2.txt`). `fr4` is not a winner by the marks; it is run because it is the only change ahead on every measure and five runs cannot decide it. **It does not hold** (07:31): the new seeds alone −1.6 on the fixed tests and −1.0 on the real photos; ten runs a side −1.0, +1.0 and +2.0 on the module test (−1 to 6); averaged −0.2, +0.2, +2.1. Dropped; today's recipe stays for T5 to T8.

| change | single runs: fixed / real / module | averaged: fixed / real / module | verdict |
|---|---|---|---|
| 8 epochs (10 runs) | −2.7 / −1.6 / −3.2 | −4.2 / −3.5 / −5.0 | not proven |
| 12 epochs (10) | −0.1 / +3.0 / −0.9 | −0.2 / +0.5 / −2.0 | not proven |
| 16 epochs (10) | −0.9 / −0.3 / −0.7 | −2.0 / −1.7 / −1.6 | not proven |
| last layer alone | −17.7 / −29.4 / −22.3 | −20.8 / −36.9 / −26.9 | worse |
| last layer, then all at a tenth | −2.9 / −0.5 / −3.0 | −2.5 / −4.9 / −6.2 | not proven |
| first 4 layers held | −0.3 / +3.1 / +3.1 | +0.7 / +1.6 / +1.3 | not proven |
| first 6 layers held | −1.3 / −1.9 / −4.3 | +1.2 / −1.2 / −3.8 | not proven |
| a third of the rate | −0.7 / −0.5 / 0.0 | −4.4 / −6.4 / −1.3 | not proven, close call |
| a tenth of the rate | −4.2 / −3.5 / −1.6 | −10.6 / −14.1 / −7.2 | worse (averaged) |
| RandAugment | +0.1 / −6.3 / −1.6 | +3.0 / −0.9 / −0.7 | not proven |
| AugMix | −0.5 / −10.4 / −2.9 | +5.1 / −6.2 / −1.7 | not proven, close call |
| AutoAugment | +2.0 / −20.4 / +0.5 | +5.2 / −16.3 / +2.8 | not proven |
| erasing 0.4 | +0.4 / −3.3 / −0.2 | −0.2 / −3.9 / +0.2 | not proven |

## Leads to

- Supports rule 15 of [[projects/drone/plan/data-version-process|the process]] (real photos as a guard, the owner's word needed to change `compare_rules.json`): point 2 is a case where the rendered tests alone pick the worse model.
- [[projects/drone/plan/data-version-3-7|Data version 3.7]] rows A6 and A7: answered for `base32`; A7's ready-made augmentation is out.
- T7 (the tone step) is targeted, unlike AutoAugment's general distortion; it is still to be judged on its own marks.
- [[projects/drone/findings/finding-228-rendered-crops-are-told-from-real|finding 228]] · [[projects/drone/findings/finding-226-four-data-versions-since-3-2-added|finding 226]] · [[projects/drone/findings/finding-223-longer-training-does-not-help-the|finding 223]]
