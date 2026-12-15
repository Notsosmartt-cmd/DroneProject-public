> **Deleted 2026-12-10 at the owner's request, to save space.** Version 3 was withdrawn on 2026-12-04 (the identification-pass material fault: the heart print showed on backs and sleeves, trousers rendered wrong, back-view labels wrong) and superseded by version 3.1; it was never allowed for training or testing after that. Removed: every still, identification image, crop, detector set and preview of batches `a` and `calib` (4.2 GB, about 12,000 files). Kept here: this MANIFEST, `pool.json`, each batch's `batch.json`, `prepare_summary.json` and logs, and 21 example stills (three per place from batch `a`) with their `meta.json` in `examples/`, as the record of the fault. The recipes `cls_v3_a`, `cls_v3_a_2class` and `det_v3_a` can no longer be built; the models trained from it stay in `runs/`.

# Synthetic data: v3_2026-12-04_evidence_labels

> **Deprecated 2026-12-04.** Every batch here (`calib`, `a`) was rendered with the identification-pass material fault: after a person's first identification pass the front panel, heart print included, covered the whole shirt, trousers rendered wrong, and back views were labelled as showing print. The label rule below was calibrated on that. Do not train or test on this version; `pools.py` refuses it. Kept for the record. Fault, fix and what it affected: `wiki/references/drone-render-idpass-material-bug.md`. Superseded by `v3.1_2026-12-04_fixed_weather`.

**Version 3: the downloaded scenes, Poly Haven skies, a ten-body cast and labels by what each crop shows. Started 2026-12-04** with Blender 5.3, MPFB 2.0.18 and Cycles on an RTX 5060 Ti. Nothing here is real footage. Shirt textures come from the owner's photos, so images stay on this machine and out of git; this file, `pool.json` and each batch's `batch.json` are in git.

Built to `docs/DATA_QUALITY_SPEC.md`; stored and read by the rules in `docs/DATA_POOLS.md` (registered as pool `v3` in `sim/shirt_render/data_pools.json`).

## What changed from versions 1 and 2
| | Versions 1 and 2 | Version 3 |
|---|---|---|
| Settings | six flat generated grounds, sun lamp and flat sky | the downloaded scenes (Pine Ridge, Grassland, City, Grass and trees for training; Summer Garden, Winter Forest, Desert Highway for test only) |
| Light | lamp sun / low sun / overcast | Poly Haven skies by kind (sun, low sun, overcast); held-out skies only in test; camera auto-exposure; AgX |
| People | 4-8 bodies, painted legs, cap hair, scripted walk | ten bodies (heights 1.58-1.85 m, both sexes, three builds, two short-sleeved), MPFB trousers, short hair or cap, relaxed motion capture |
| Shirt | hand-made textures, generic cut | textures from the owner's photos, cut fitted to the flat-lay outline |
| Roles | v1: target only wore the textured cloth | every top from the same cloth: target, same cloth without print, plain blues, navy, blue short sleeves, other colours |
| Scene mix | target in 92% of frames | 18% without the target, 12% target alone, the rest 2-6 people |
| Camera | 2.5-6 m up, 3.8-21.6 m, 1280 x 720 | 3-8 m up, 4-18 m, 66 degrees, 1536 x 864 |
| Labels | by identity (target / other); boxes over the whole body | by what shows (target / not target / can't tell) from an identification pass; crops with two people dropped; boxes over the visible extent |

## Batches
| Batch | Purpose | Scenes | Stills |
|---|---|---|---|
| `calib` | set the label rule's thresholds; not for training | Pine Ridge, City | 80 (40 each) |
| `a` | first training and test batch, rendered 2026-12-04 | all seven | 1,460: Pine Ridge 400, City 400, Grass and trees 200, Grassland 100 (training: 1,100); Desert Highway, Summer Garden, Winter Forest 120 each (test: 360) |

Batch `a` crops (`batches/a/crops`, labels by the pool's rule): train 708 target / 2,267 not target / 9 can't tell; val 83 / 260 / 0; test 281 / 871 / 3. Of 5,060 people, 437 were missed by the stock detector and 141 dropped as two people in one crop. Detector labels for every visible person are in `batches/a/det`. Measures and known gaps are in `batches/a/batch.json`; a labelled gallery of every still is in `batches/a/preview/index.html` (made by `preview_labels.py`, local only).

## Label rule
See `pool.json` ("label_rule"), set from the `calib` batch.
