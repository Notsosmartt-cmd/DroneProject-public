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
6. **One label scheme per recipe.** Version 1 and 2 crops are labelled by identity (target / other); version 3 by what shows (target / not target / can't tell). They are not combined without a written class map in the recipe, reviewed by eye first.
7. **Every pool gets an audit before training** (`data_audit.py`, `cleanlab_crops.py`, `fiftyone_crops.py`, `cleanlab_frames.py`), with results in the version's MANIFEST.md and the wiki.

- **Withdrawn batches and deprecated versions.** A batch found faulty is listed under its pool's `withdrawn_batches` with the reason; a version whose every batch is faulty is marked `deprecated` (with `allowed` emptied). `pools.py` refuses both in any role. The folders stay as a record. Version 3 is deprecated (identification-pass material fault, `wiki/references/drone-render-idpass-material-bug.md`); version 3.1 replaces it.
- **Check the labels against the picture before cutting a batch:** look at a sample of target crops by facing direction (front, side, back), and run `check_id_pass.py` in Blender after any change to `people.py` or `env_common.py`.

## Video test sets
Rendered clips for the simulated video test (`docs/VIDEO_TEST_PLAN.md`) are pools of kind `video`, allowed for test only, one folder per set (`synthetic_data/videotest_v<N>_<date>_<what>/clips/<clip>/` with `scenario.json`, `frames/`, `id/`, `truth.json`, `clip.mp4`, `clip.json`). Scored clips use test-only scenes and held-out skies. A clip is never split between roles, and video frames never go into a classifier or detector training split unless a separate training clip set is made in training scenes, sampled at most one frame per second, in a pool of its own. A changed clip generator makes a new set; old sets stay so model results remain comparable.

## For agents adding realism or rendering new scenes
Render into a new batch folder (or a new version folder if the generator changed), register it, record the settings in `batch.json`, keep test-only scenes and held-out skies out of training splits, and train from a recipe. Render version 3 batches with `sim/shirt_render/render_queue.py` (several Blender processes at once, 15-20 stills each; each process keeps its own `meta_part_<start>.json` and rewrites the scene's `meta.json` as the union), not one long Blender process per scene: each still is mostly single-core work, and a long process grows in memory until Blender crashes. Never point a training run at a raw folder, never merge folders "for convenience", and never overwrite an existing batch.
