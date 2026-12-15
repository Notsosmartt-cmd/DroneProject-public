---
title: >-
  Building data version 3.6: the order of work
category: projects
tags: [drone, plan, data]
node: plan
id: data-version-3-6-build
status: current
sources:
  - "sim/shirt_render/env_render.py"
  - "sim/shirt_render/batch_sizes.py"
  - "sim/shirt_render/prepare_v3.py"
created: 2026-12-15T22:30:00Z
updated: 2026-12-15T22:30:00Z
summary: >-
  The order in which version 3.6's nine rows are built, rendered and judged, with the commands; each row's own steps are on its problem page.
provenance:
  extracted: 0.6
  inferred: 0.35
  ambiguous: 0.05
base_confidence: 0.6
lifecycle: draft
lifecycle_changed: 2026-12-15
---

# Building data version 3.6: the order of work

Part of [[projects/drone/plan/data-version-3-6|the version 3.6 proposal]]. The owner approved the version on 2026-12-15. Written from the code as it stood on 2026-12-15.

## Where each row's steps are

| Row | Steps |
|---|---|
| 1 keep version 3.5's mix | below |
| 2 back-view label | [[projects/drone/problems/C2-back-views-need-80-px-of-readable|C2]] |
| 3 close look-alikes | [[projects/drone/problems/C22-a-blue-long-sleeve-with-another-print|C22]] |
| 4 validation batch | [[projects/drone/problems/C3-a-validation-batch-from-runs-of-its|C3]] |
| 5 torso crops | below |
| 6 tall pictures | [[projects/drone/problems/C24-the-stills-are-landscape-the-mounted-cameras|C24]] |
| 7 cloth and contrast | [[projects/drone/problems/C25-the-rendered-shirt-is-a-third-darker|C25]] |
| 8 a second person | [[projects/drone/problems/C10-a-person-crossing-in-front-of-the|C10]] |
| 9 objects in front | [[projects/drone/problems/C19-people-cut-by-the-frame-or-half|C19]] |

## Order

1. **The version's folder and its entries.** `sim/shirt_render/synthetic_data/v3.6_DATE_NAME/` with `pool.json` (version 3.5's, changed by row 2 and the `shared_crop` entry of row 8) and `MANIFEST.md` (the proposal's table, copied). Add `v3.6` to `sim/shirt_render/data_pools.json`, to `GEN` and `HEAVY_BY_VERSION` in `sim/shirt_render/batch_sizes.py`, and its test split to `SPLITS` in `tools/audit/scoreboard.py`. A flag `--v36` in `sim/shirt_render/env_render.py` turns on version 3.5's options and the new ones.
2. **Row 2**, checked on version 3.5's own stills. No render.
3. **Rows 9, 8, 6 and 7 in code**, each with its paired stills in `sim/shirt_render/runs/pairs_v3.6/` (not a pool). Each row draws from a random stream of its own, so with its option off a seed gives exactly the still it gave before. *Check that first:* one version 3.5 still rendered again, pixel for pixel the same.
4. **Show the paired stills to the owner.** A row that fails stays out.
5. **Rows 3 and 4's options.**
6. **Smoke, then calibration** (about 150 stills). Look at 50 crops of each label by eye; set row 8's factor and rows 3 and 4's near share from it. Write the counts into the manifest.
7. **Pilot, `neartest1`, `val1`.** Then prepare them, run the audits of `docs/DATA_POOLS.md` and the distance report.
8. **The dry run** (`tools/chain_dry_run.sh`), then five seeds at 192 px.
9. **Take rows out by recipe:** 6, 8 and 9 (on `shape`, `beside`, `cover`), and row 2's two controls. Five seeds each.
10. **Row 5:** cut the torso crops. Then video test set 2 with the node's own pipeline, and Gazebo with the print look-alike: 15 crossings, no wrong follow over 1 s ([[projects/drone/problems/L13-a-walk-in-takeover-during-the-print|L13]], approved by the owner 2026-12-15).
11. **The call** in the manifest and a round page: adopted, rejected or needs data. A full batch only if the pilot wins.

## Rows 1 and 5

**Row 1** is a check, not a change: `--v36` keeps `--near --flown 0.5 --cutoff 0.15 --sun-weight 0.5 --snow 0.16 --states 0.35 --target-states 0.3 --prints 4`. *Check:* the distance report shows at least a quarter of the wearer's crops at 2-4 m.

**Row 5:** `sim/shirt_render/torso_cut.py` has version 3.5's 80 px back rule and its output pool written into the code. Take both from the source pool instead, and write to a new torso pool (one label rule a pool), registered before it is used. *Check:* version 3.2's torso crops made again by the changed script match the saved ones.

## Commands

From the repository root; `NAME` is any job name. Renders and training take the `rtx` lane.

```
python -I tools/heavy_guard.py run --lane rtx NAME -- python -I sim/shirt_render/batch_sizes.py v3.6 calib calib --run
python -I tools/heavy_guard.py run --lane rtx NAME -- python -I sim/shirt_render/batch_sizes.py v3.6 pilot pilot1 --run
python -I sim/shirt_render/prepare_v3.py BATCH_FOLDER sources/downloads/yolo/yolo11n.pt
python -I tools/audit/scoreboard.py train sim/shirt_render/recipes/cls_v3.6_pilot1.json --imgsz 192
python -I tools/audit/scoreboard.py score cls_v3.6_pilot1_192
```

## Cost

About 3 to 4 hours of rendering for the pilot and validation batch as version 3.5's took, plus `neartest1` (about 150 stills, 20 minutes at 8 a minute) and about 25 more one-minute starts for row 6's smaller chunks. Training: five seeds for the pilot and for each of the five take-outs. How long a seed takes was not looked up here.
