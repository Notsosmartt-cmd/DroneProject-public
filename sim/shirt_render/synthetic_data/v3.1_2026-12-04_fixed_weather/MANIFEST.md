# Synthetic data: v3.1_2026-12-04_fixed_weather

**Version 3.1: version 3's scenes, cast and three-way labels, with the identification-pass fault fixed, plus weather and camera effects. Started 2026-12-04** with Blender 5.3, MPFB 2.0.18 and Cycles on an RTX 5060 Ti. It replaces `v3_2026-12-04_evidence_labels`, which is deprecated. Nothing here is real footage. Shirt textures come from the owner's photos, so images stay on this machine and out of git; this file, `pool.json`, each batch's `batch.json` and `batches/a/excluded_stills.json` are in git.

Built to `docs/DATA_QUALITY_SPEC.md`; stored and read by the rules in `docs/DATA_POOLS.md` (registered as pool `v3.1` in `sim/shirt_render/data_pools.json`).

## What changed from version 3
- **Identification pass fixed:** materials are replaced slot by slot, so the print stays where it belongs. `check_id_pass.py` guards this.
- **Weather:** clear 45%, haze 15%, fog 8%, rain 10%, snow 7%, dawn or dusk 8%, high sun 7%.
  - Fog follows a distance model (Koschmieder) applied in the compositor.
  - Rain and snow add streaks and flakes, wet surfaces and settled snow.
  - Eight more Poly Haven skies: misty, sunrise and sunset, cloudy. misty_farm_road and golf_course_sunrise are kept for testing only.
- **Camera effects baked into the stills:** motion blur of 2–10 px on 40% of stills, sensor noise on 50%, JPEG quality 35–85 on 50%.
- **More stills without the target:** 25% (version 3: 18%).
- **Label rule:** the target's print is scaled by fog transmittance and blur before the print threshold.

## Batches
| Batch | Purpose | Scenes | Stills |
|---|---|---|---|
| `calib` | set the label rule; test only | Pine Ridge, City | 100 (50 each) |
| `a` | first training and test batch, rendered 2026-12-04 to 2026-12-05 | all seven | 1,460: Pine Ridge 400, City 400, Grass and trees 200, Grassland 100 (train 990, val 110); Desert Highway, Summer Garden, Winter Forest 120 each (test 360, of which 94 are excluded, see below) |

Batch `a` crops (`batches/a/crops`, labels by the pool's rule):

| Split | Target | Not target | Can't tell |
|---|---|---|---|
| Train | 431 | 1,986 | 452 |
| Val | 44 | 226 | 51 |
| Test | 107 | 561 | 159 |

Of 4,615 people in the stills that were kept, 489 were missed by the stock detector and 109 were dropped as two people in one crop. Target crops by facing direction: fronts are almost all target, sides mostly target, and backs mostly can't tell, because only the sleeve lettering shows from behind.

Detector labels for every visible person are in `batches/a/det`. The history and checks are in `batches/a/batch.json`. A labelled gallery of every still is in `batches/a/preview/index.html` (made by `preview_labels.py`, local only).

## Known fault: fog and the scenes' own haze boxes (batch `a`, test split only)
Summer Garden and Winter Forest each contain a haze volume. Cycles' depth pass takes one sample per pixel, and about a third of camera samples scatter inside the volume before reaching a surface. The fog model read those pixels as sky and painted them fog-coloured, which put bright speckle over the whole still.

- **Affected:** every still in those two scenes with fog strength above 0 (94 stills, all in the test split).
- **Handling:** they are listed in `batches/a/excluded_stills.json` and left out of crops and labels.
- **Training scenes:** they have no volume boxes, so they are unaffected.
- **Fix:** `weather.py` now hides the scene's volume boxes while fog is on. That is a generator change, so batches rendered with it belong to the next version.

## Audit of 2026-12-08 (batch `a`)
Full findings: `wiki/synthesis/drone-audit-2026-12-08.md` (findings 20 to 26 and its record table). Saved outputs with run times: `tools/audit/results/2026-12-08/`. Measured on 2026-12-08 between 16:37 and 16:41 local time (UTC-5) unless noted.

- **Splits (`data_splits.txt`):** 4,615 people rows. No train or val row from a test-only scene or held-out sky, no still in two splits, no crop missing, no identical crop in two splits. Crop counts match the table above.
- **Files (`render_integrity.txt`):** all 12,100 stills, identification images and video-test frames open.
- **Size against the standard:** 431 training target crops against 20,000-25,000 (`docs/DATA_QUALITY_SPEC.md`, step 1 table). Test targets by weather: clear 61, high sun 14, dawn or dusk 11, haze 9, snow 5, rain 4, fog 3.
- **Model trained from it (`classifier_spec_limits.txt`, `classifier_rescore.txt`):** not-target and can't-tell test crops called target 3.1% at the 0.30 threshold against the 2% limit (spec point 8); navy long sleeves 4 of 44. The target from behind on the test split: 54 can't tell, 20 target, 16 not target of 90. Real back views called "not target": 26 of 69.
- **Run-to-run spread (`earlier_runs/seed1.json` to `seed5.json`, trained 11:15-11:20):** real crops accepted 75.9-84.2%, threshold 0.07-0.30, can't-tell crops called target 6.3-24.5%.
- **Label rule and back views (`label_rule_backs.txt`, 16:59):** from behind, the target is labelled "can't tell" (196 of 273 training backs) and the same cloth without print "not target" (221 of 238), with about the same print-bearing area in view (451 and 464 px). Of the 669 training back views in blue long sleeves, 55% are "not target". The spec's point 8 lists a plain back as "can't tell" for everyone; `label_of` applies the readable-print test to the target only.
- **Label-rule test (`relabel_backs.txt`, 17:07-17:15; recipe `recipes/cls_v3.1_a_backs_ct.json`, this pool unchanged):** with the back views of the two blue long-sleeve look-alikes filed under "can't tell" (365 training rows), five seeds against the five baseline seeds: rendered target backs called "not target" 22 to 14 of 90; real backs called "not target" 23-41 to 21-27 of 69; targets found 89.1 to 84.1%. On the video test under the node's lock rule (`relabel_video.txt`, 17:59) the relabelled models locked in the look-alikes-only clip in 2 of 5 seeds and made wrong locks in 3 of 5, where the baseline made none: the heading stand-in is not adopted.
- **Input-size test (`input_size.txt`, trainings 17:29-17:59; recipe `cls_v3.1_a`, this pool unchanged):** the same view trained at 160, 192 and 224 px, five seeds each, against 128 px. At 192 px the test split's target backs called "not target" fall from 22 to 13 of 90 in every seed and targets found rise from 89.1 to 91.8%; not-target and can't-tell crops called target stay at 4.1% against the 2% limit. 160 px is no better; 224 px matches 192. On the video test under the node's lock rule (`size_video.txt`, 18:16) the 192 px models do the same as the 128 px ones: 4 of 5 marks in every seed, the back-view mark failed each time.
- **Real back views by video (`real_backs_breakdown.txt`, 17:16):** "not target" is 19% of answers through clear glass and 52% through hazy glass; with the torso twice as large in the input the saved model accepts 79% of the hazy back crops instead of 35%.
- **The checks `docs/DATA_POOLS.md` rule 7 asks for, run 2026-12-08 22:04-22:18 (`tools/audit/evidence3_checks.py`; saved in `tools/audit/results/2026-12-08/v31_*.json`):**
  - **Near copies (spec point 5): pass.** 256-bit difference hashes; 1.57% of test crops have a training crop of another still within 10 bits, against 1.60% of training crops among themselves.
  - **Label audit (spec point 9): fail.** Five-fold out-of-fold scores (folds by still) and confident learning (implemented in the script; cleanlab is not installed): 223 of 2,869 training crops flagged (7.8%, the spec asks under 1%); out-of-fold top-label accuracy 87.9%. Most flags sit on the can't-tell boundary: 86 "not target" crops the models call "can't tell", 70 the other way, 33 targets called "can't tell". By eye (sheet of the 48 worst): plain backs of blue look-alikes (finding 32), small or blurred people in other colours labelled "can't tell" whose colour already shows they are not the target, and fogged targets labelled "target". The version 3.2 label rule addresses the first two (would-be print; a smaller area threshold for other colours).
  - **Learning curve (spec point 10): still rising, so more stills are worth rendering.** Trained on 25, 50 and 100% of the training stills (two seeds each): test top-label accuracy 79.2 / 83.7 / 86.5%, target back views called "not target" 42 / 34-35 / 17-19 of 90.
  - **Distance to the reference clips (spec point 6):** not run; it is a reference figure only (the owner's direction, 2026-12-08).
- **Second fault, kept in the pool (`pool.json`, found 2026-12-05):** fog comes out dark under skies whose horizon band is trees or ground, in 56 train and val stills and 107 test stills. Its effect on results has not been compared by sky.

## Label rule
See `pool.json` ("label_rule"), set from the `calib` batch.
