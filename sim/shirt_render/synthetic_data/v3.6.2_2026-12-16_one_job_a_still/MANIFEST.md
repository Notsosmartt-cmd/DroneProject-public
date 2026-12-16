# Version 3.6.2: version 3.6 rendered again, one job a still

Asked for by the owner on 2026-12-16 after version 3.6's pilot failed (wiki findings 212 and 213): the first batch of a version is 2,500 stills, version 3.6 is rendered again with the improvements, no render quota. The process: wiki page `data-version-process`. A folder of its own because the generator changed; version 3.6 stays as rendered.

## Proposed improvements over version 3.6

| # | Change | Expected to improve | Evidence | Judged by | Result |
|---|---|---|---|---|---|
| 1 | One job a still, dealt from a shuffled deck (`--jobs`): core, close, back, beside, cover or pose | plain examples stay plain: about 23 for each 100 stills in the core against 5 | finding 213: independent draws multiply, 22% of version 3.6's target crops were plain | `tools/audit/mix_check.py` | |
| 2 | Added to version 3.2's stills, not in place of them | nothing version 3.2 learned is lost | finding 212: 78% against 57% at the same size; the two label rules agree on all 2,600 of version 3.2's training crops | `cls_p_all` against `cls_p_base` on the fixed rendered tests | |
| 3 | 2,498 stills: 1,748 for training, 750 for the test of each job | enough for five jobs | version 3.6 had 650 for nine ideas | target crops for each job: about 100 wanted in training, 150 in the test | |
| 4 | People, light and weather mixed as in version 3.2; camera places from the even grid, no flown table | far and front views, which version 3.6 lost most | finding 212, "where it loses" | `tools/audit/where_lost.py` | |
| 5 | Close stills really close: 1.5-3.2 m along the ground, the camera 1.5-2.6 m up | the follow at 2.5 m | the near test held 11 firm targets under 4 m: the near band reached 5.3 m in a straight line | distance of the close job's crops | |
| 6 | The wearer in 85% of the stills; no test part in a training batch | more target crops from the same time | version 3.6: 61%, and a third of the stills in a test of 52 | `mix_check.py` | |
| 7 | One validation set for every recipe: version 3.2 a's `val` and version 3.6's `val1`, 208 firm targets | cut-offs and stopping points that can be compared | each version used its own (48 to 160) | the cut-off's spread over five runs | |

Kept from version 3.6: tall and wide stills in halves, the cloth's look, the 30 px back rule, the shared-crop rule, sleeve lettering at its real length, level heads.

The deck: 15 core and 7 of each other job in 50 training stills; equal parts of the five jobs in the test. "Pose" is a bent or sitting body, or something worn, half and half.

## Pass marks (written 2026-12-16, before the render and any training)

Rules and ranges: `sim/shirt_render/compare_rules.json`. Five training runs each; everything is trained with the shared validation set.

1. **The version** (`cls_p_all` against `cls_p_base`, version 3.2 alone): on the module test at least +7 points with the range clear of zero, AND on the fixed rendered tests no loss of 3 points or more with the range clear of zero. Both: it becomes the base for the next version.
2. **Each job** (against `cls_p_control`, the same number of plain stills): at least +7 points on its own part of the module test, range clear of zero, and no loss on the fixed tests as above. A job that fails is looked at on the growth curve before it is dropped.
3. **More or better?** `cls_p_all` at a quarter, half and all of the new stills: still rising at the end means "needs more".
4. Beside it: the change against version 3.3's pilot and version 3.2's older models, and the real photos, which decide nothing.
5. The mix: at least 385 plain target crops and at least half of all target crops plain, or nothing is trained.

Known before the start: the module test holds about 750 stills for five jobs, so perhaps 40 to 60 firm targets a job, under the 150 wanted. A single job's result will be wide (about 10 points either way); the five together are what can be judged.

## Batches

| Batch | For | Stills |
|---|---|---|
| `smoke` | does it work; never trained or scored | 68 |
| `first` | training | 1,748 |
| `modtest` | the test of each job | 750 |

## Results

Not rendered yet.
