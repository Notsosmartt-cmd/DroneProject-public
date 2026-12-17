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

## Results (2026-12-16, 14:44-15:10; five training runs a side, the wearer's crops found when 2% of other people's are accepted)

| Added to version 3.2's stills | Module test, 414 crops | Fixed rendered tests, 409 | Real photos, 963 (decide nothing) |
|---|---|---|---|
| nothing (`cls_p_base`) | 76.6% | 84.4% | 65.2% |
| the whole batch (`cls_p_all`) | **92.6%, +16.0** (11 to 23) | **89.5%, +5.1** (1 to 9) | **58.3%, -6.9 (-14 to -1)** |
| half of it | 88.9%, +12.3 (7 to 19) | 86.5%, +2.1 (-1 to 5) | 62.8%, -2.4 (-8 to 4) |
| a quarter | 87.3%, +10.7 (6 to 17) | 86.2%, +1.8 (-2 to 5) | 62.3%, -2.9 (-10 to 4) |
| the plain stills alone (`cls_p_core`) | 82.0%, +5.4 (1 to 12) | 88.3%, +3.9 (0 to 7) | 57.6%, -7.6 (-14 to -3) |

By job, the whole batch against none: from behind 39 to 68%, beside others 88 to 99, close 85 to 98, covered 83 to 96, bent or wearing things 80 to 95.

1. **The version passes its mark 1** (+7 on the module test, no loss on the fixed tests, both clear of zero): it becomes the base for the next version. Against version 3.3's pilot it is better on the fixed tests by 13.4 (8 to 19).
2. **More is still better on renders** (mark 3): a quarter, a half, all: 87, 89, 93%. Half of the gain came with the first 440 stills.
3. **On the real photos it is worse, and that is shown, not chance** (-6.9, -14 to -1). The marks say the real photos decide nothing: one day and a phone. They are the only real ones there are, so **the model does not go on the drone on this result.** With the cut-off each model sets itself the new one finds more of the wearer there (71% against 57%) and accepts far more other people (7.0% against 0.9%).
4. The plain stills alone lose as much (-7.6), so it is not the hard cases that do it. What all of them share against version 3.2 is the new cloth's look and contrast, the tall pictures and the camera places ^[inferred]. The old look against the new one, tested alone on version 3.6's pilot, went the other way on the real photos (+5.5, -4 to 14), so that is not settled either.

Next: both models through the node's whole chain on the real clips (`tools/audit/real_lock.sh`), which is nearer to what the drone does than single photos.

**Each job against the same number of plain stills** (`cls_p_control`; mark 2: +7 on its own part, clear of zero):

| Job | Its own part of the module test | Mark | Fixed tests | Real photos |
|---|---|---|---|---|
| close | 87.0 to 96.3%, +9.3 (3 to 17) | met | -0.1 | **+8.3 (2 to 15)** |
| back | 41.2 to 52.9%, +11.7 (1 to 23) | met | +1.9 | +1.3 |
| pose | 79.8 to 90.8%, +11.0 (4 to 20) | met | +1.5 | -2.6 |
| cover | 85.9 to 89.6%, +3.7 (-4 to 11) | not met | -2.3 | -1.8 |
| beside | 93.0 to 89.6%, -3.5 (-11 to 3) | not met | +1.3 | **+7.1 (1 to 14)** |

Close, back and pose earn their place. Beside had little left to gain (93%). Close and beside are also better on the real photos than plain stills of the same number.
