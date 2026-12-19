# Data pools: how training data is stored, labelled and read without mixing

Every set of training or test data is a **pool**: one folder, one label scheme, one record of how it was made. Pools are never merged, copied into each other or rearranged. Training reads them through a **recipe**. Registry: `sim/shirt_render/data_pools.json`. Builder: `sim/shirt_render/pools.py`. What each version is: `wiki/references/drone-data-versions.md`. Quality bar: `docs/DATA_QUALITY_SPEC.md`.

## Layout
```
sim/shirt_render/synthetic_data/
  v1_2026-12-02_first_synthetic_set/      version 1 (identity labels), frozen
  v2_2026-12-02_shared_fabric/            version 2 (frames only), frozen
  v3_2026-12-04_evidence_labels/          version 3 (three-way labels)
    pool.json                             label rule, splits, scenes, skies (in git)
    MANIFEST.md                           what the version is and what was found (in git)
    batches/a/                            one render run
      batch.json                          settings, seed, counts, dates (in git)
      frames/<scene>/still_*.png, id_*.png, meta.json
      crops/<split>/<class>/*.jpg, index.csv
      det/<split>/images, det/<split>/labels   (detector frames, YOLO, visible-extent boxes)
    batches/b/ ...
sources/downloads/target_shirt_2026-12-03/   real footage pool (test only)
sim/environments/<scene>/grid/               solo test grid pool (test only)
sim/shirt_render/runs/<recipe>/              what a training run read (hard-link view, view.json) and its model
```
Images stay on this machine; `pool.json`, `batch.json` and `MANIFEST.md` go into git.

## Rules
1. **A new generation of data is a new version folder** (`vN_<date>_<short name>`), registered in `data_pools.json` with its label scheme. Changing the generator in a way that changes what images or labels mean (new label rule, new people, new lighting model, new camera) means a new version.
2. **A new render run of the same generator is a new batch** (`batches/<letter>`) with its own `batch.json`. Batches of one version share one label rule; a batch never writes into another batch's folder.
3. **Never write into a frozen pool** (versions 1 and 2, the real footage, the solo grid) and never move files between pools. Re-labelling an old pool makes a new pool.
4. **Splits are fixed at render time**, recorded per image: training scenes give train and val (val = every tenth still); test-only scenes (Summer Garden, Winter Forest, Desert Highway) and held-out skies (`sky_common.HELD_OUT`) give test only. Real footage is test only until there is more than one recording day; then split by day.
5. **Training reads recipes only** (`recipes/*.json`): which pools, splits and batches feed train, val and test. `pools.py` refuses a pool outside its allowed splits, one source in two roles, mixed label schemes without an explicit class map, and training crops from a test-only scene or held-out sky. The run's `view.json` records every image's pool, batch and split.
   - **Testing a label rule (added 2026-12-08):** a recipe may carry `relabel`, a stated row rule with its reason, which files some crops under another class of the same scheme in that run's view only. The pool's folders and index do not change, and `view.json` records the rule and the rows it moved. This is for testing a rule on an existing batch (first use: `recipes/cls_v3.1_a_backs_ct.json`). A rule that is adopted becomes a new version under rule 1; models from a `relabel` recipe are test results, not models for use.
6. **One label scheme per recipe.** Version 1 and 2 crops are labelled by identity (target / other); version 3 by what shows (target / not target / can't tell). They are not combined without a written class map in the recipe, reviewed by eye first.
7. **Every pool gets an audit before training** (`data_audit.py`, `cleanlab_crops.py`, `fiftyone_crops.py`, `cleanlab_frames.py`), with results in the version's MANIFEST.md and the wiki.

- **Withdrawn batches and deprecated versions.** A batch found faulty is listed under its pool's `withdrawn_batches` with the reason; a version whose every batch is faulty is marked `deprecated` (with `allowed` emptied). `pools.py` refuses both in any role. The folders stay as a record. Version 3 is deprecated (identification-pass material fault, `wiki/references/drone-render-idpass-material-bug.md`); version 3.1 replaces it.
- **Check the labels against the picture before cutting a batch:** look at a sample of target crops by facing direction (front, side, back), and run `check_id_pass.py` in Blender after any change to `people.py` or `env_common.py`.

## Video test sets
Rendered clips for the simulated video test (`docs/VIDEO_TEST_PLAN.md`) are pools of kind `video`, allowed for test only, one folder per set (`synthetic_data/videotest_v<N>_<date>_<what>/clips/<clip>/` with `scenario.json`, `frames/`, `id/`, `truth.json`, `clip.mp4`, `clip.json`). Scored clips use test-only scenes and held-out skies. A clip is never split between roles, and video frames never go into a classifier or detector training split unless a separate training clip set is made in training scenes, sampled at most one frame per second, in a pool of its own. A changed clip generator makes a new set; old sets stay so model results remain comparable.

## For agents adding realism or rendering new scenes
## When a new version is made (the owner's rule, 2026-12-09)
A data version is a larger bundle of improvements, agreed by the owner before anything of it is rendered beyond a smoke test. No version is started automatically, and none for a single small fix. Small fixes and findings are tested without rendering where that is possible (a relabel recipe on an existing pool, a scratch copy of the code, out-of-fold checks) and wait in the list below until the owner agrees the bundle is worth a version.

**Candidates for the next version.** Each candidate is a page of its own in the wiki: `wiki/projects/drone/problems/`, ids C1, C2, ... (index `problems.md`, section "Data candidates"; `python -I tools/wiki_nodes.py list --area data-candidate`). A page is added when a finding shows a fault or a gain (`python -I tools/wiki_nodes.py new problem C16 "Short title"`), with the finding behind it, what has been tested without rendering, and the version it is proposed for. When the owner agrees a bundle, its candidates are copied into that version's `MANIFEST.md` under "Proposed improvements", and each candidate's page records the version and, after scoring, the result. The test for C or D (the owner, 2026-12-17): a fix that needs a new render is a C page; one that software alone makes (a tool, a measurement, a training or scoring setting, a recipe's label rule on the stills there are, the node) is a D page, on the software work order (`wiki/AGENTS.md`, "C or D"). Problems of the node or the simulator are the other problem pages in the same folder. Nothing in a candidate page is rendered.

The folder `v3.4_2026-12-09_level_head_back_rule` was started before this rule and is on hold: 179 pilot stills, nothing trained from it.

**Version 3.5 was agreed by the owner on 2026-12-10, every row but row 6.** Its "Proposed improvements" table is in `sim/shirt_render/synthetic_data/v3.5_2026-12-09_near_follow_bundle/MANIFEST.md` (candidates C1, C2, C3, C5, C6, C10, C13 and C15; wiki page `wiki/projects/drone/plan/data-version-3-5.md`). Nothing is rendered and the pool is not registered; each step (smoke test, calibration batch, pilot) waits for the owner's yes on that table.

**Version 3.6 was approved by the owner on 2026-12-15, all nine rows.** The table is the wiki page `wiki/projects/drone/plan/data-version-3-6.md`, the order of work `wiki/projects/drone/plan/data-version-3-6-build.md`. Nothing is rendered or registered yet.

**Version 3.7 was approved by the owner on 2026-12-18,** every row but row 3 (the sizes). The table is the wiki page `wiki/projects/drone/plan/data-version-3-7.md`; pool and pass marks: `sim/shirt_render/synthetic_data/v3.7_2026-12-18_every_side_and_follow/`.

## Before a new version: write what it is expected to improve (the owner's rule, 2026-12-09)
Before anything of a new version is rendered beyond its smoke test, its `MANIFEST.md` gets a section "Proposed improvements over version <previous>": one row per change with what it is expected to improve, the evidence behind that (a measured fault with its audit finding, a plan step, or "assumption"), and how it will be judged (which test, against which numbers of the previous version). It also lists every known problem the version does not address, each with where it will be fixed (the next version, a roadmap step, a change outside the data such as the model's input size) or what stands in the way; a known problem is never listed without one of the two. After the pilot or batch is scored, a "Result" column is filled in beside each row, so each version shows what was expected and what happened.

## Camera distance against the follow (the owner's rule, 2026-12-10)
Every data version keeps a range of camera distances, weighted toward the follow's own geometry (2.5 m behind at 2 m up:
3.2 m from the camera), and reports how its stills sit against it. For each pilot, full and validation batch, run
`python -I tools/audit/distance_report.py OUT.txt <pool>/<batch> --model <scoreboard name> <size>` and put the table in
the version's `MANIFEST.md` results: the wearer's crops by distance from the camera beside the follow's time there, the
camera heights, the wearer's back views by distance, and each model's answers by distance on the test split. The
reasons and where it stands: wiki page `wiki/projects/drone/plan/data-camera-distance.md`.

## Render sizes (the standard, set by the owner 2026-12-09)
Every render uses one of these sizes; nothing is rendered at an ad hoc size. Choose it with `sim/shirt_render/batch_sizes.py VERSION SIZE BATCH` (it prints, or with `--run` runs, the
`render_queue.py` command, so a quick look and a training set are never confused). Times are this PC with two Blender processes (about
8 stills a minute; double when training shares the graphics card); about 2.1 MB a still on disk.

| Size | Question it answers | Stills | Time | Kept as |
|---|---|---|---|---|
| smoke | does every place render with this generator? | 2 a place | ~20 min | `runs/speed/` (git-ignored, never a pool) |
| calib | what does the label rule do on this version? | ~150 | ~25 min | batch `calib`, test only |
| pilot | does this change help a model, by a lot? | ~600 | ~1.2 h | batch `pilot<N>` |
| full | the training set for a version that won its pilot | ~2,000 | ~4 h | batch `a`, `b`, ... |
| **first** | the first batch of an idea or a version (the owner, 2026-12-16) | **2,500 in all**: ~1,750 training, ~750 for the test of each job | ~5.2 h | batches `first` and `modtest` |
| val | a validation split from runs of its own | ~540 | ~1.1 h | batch `val`, every still val |
| coverage | 30 target crops in every viewpoint grid cell | ~22,000 over several batches | ~45 h | batches `a`, `b`, ... |

- **How two versions are compared** (the owner, 2026-12-15): `python -I tools/audit/compare_versions.py OLD NEW`, no lane needed: it uses the card for seconds (`tools/audit/fast_answers.py`, wiki P8), and an entry already answered is read from its file; the rules are `sim/shirt_render/compare_rules.json`. The fixed tests of versions 3.1 to 3.3 together are the judge, at the same 2% of wrong accepts for both versions; every number has a 95% range; a pilot needs 7 points to count as better, anything less is "not proven"; a close call gets ten training runs a side; a small gain needs a full batch. The pass mark is written in the version's `MANIFEST.md` before it is trained. A version's own pilot test is too small (about 50 targets: plus or minus 11 points) to compare versions.
- **From 2026-12-16 a version or an idea starts with a first batch of 2,500 stills, not a pilot** (the owner; the process: wiki page `wiki/projects/drone/plan/data-version-process.md`). Its stills are added to the best training set so far, each still carries one job (`env_render.py --jobs`), the mix is counted before training (`python -I tools/audit/mix_check.py RECIPE`), every recipe uses the same validation set, and an idea is compared with the same number of plain stills. No render quota. The pilot rows below are how versions 3.3 to 3.6 were judged.
- A pilot is compared over five seeds with the previous version's crops cut to the same number of stills: a recipe source may carry
  `"share": 0.3` (a fixed share of the batch's stills, chosen by a hash of each still's name). On ~130 target crops only large effects
  show (the seed spread is wide); a change that wins its pilot gets a full batch.
- Each batch's seeds come from its name, so two batches never repeat each other's stills.
- Order of use: smoke after any generator change; calib for a new version; pilot to test whether a change helps; full only for a version that won its pilot; val with each full batch; coverage only for a version the scoreboard has accepted, a batch at a time, with the learning curve redrawn after each batch and rendering stopped when it flattens.
- Old versions: the frames (PNG stills) are about 98% of a version's size; the crops a classifier trains on about 2%. The detector and a
  re-cut under a new label rule need the frames. Removing a frozen version's frames is the owner's decision.

Render into a new batch folder (or a new version folder if the generator changed), register it, record the settings in `batch.json`, keep test-only scenes and held-out skies out of training splits, and train from a recipe. Render version 3 batches with `sim/shirt_render/render_queue.py` (several Blender processes at once, 15-20 stills each; each process keeps its own `meta_part_<start>.json` and rewrites the scene's `meta.json` as the union), not one long Blender process per scene: each still is mostly single-core work, and a long process grows in memory until Blender crashes. Never point a training run at a raw folder, never merge folders "for convenience", and never overwrite an existing batch.

## Upright pictures, a turned detector (the owner's standard, 2026-12-12)

The camera is mounted on its side. Render, store, label and train upright as always; never make a sideways pool or a sideways recipe for it. The finished detector is turned instead, as the last step before the camera (`tools/imx500/turn_model.py`; `wiki/projects/drone/plan/turned-detector.md`).
