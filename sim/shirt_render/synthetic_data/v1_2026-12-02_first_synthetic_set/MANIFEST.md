# Synthetic data: v1_2026-12-02_first_synthetic_set

**Version 1: the first synthetic data made for the blue-shirt project, rendered 2026-12-02** in Blender (4.2 for the first cut-out renders, 5.3 with MPFB 2.0.18 afterwards) on an RTX 5060 Ti. Nothing here is real footage. Textures use the owner's shirt photos and, for the sleeve lettering from the posable model on, a retailer's product photo, so the images stay on this machine and out of git.

## Contents
| Folder | What it is |
|---|---|
| `static_renders/` | First test renders: puffed cut-out shirt on a stand-in figure, then the shirt on a posed MPFB human |
| `walking_demo_152/` | First walking-people set: 80 random scenes and a 72-frame crossing sequence, with labels, crops and a stock-detector test |
| `scenes_7400/` | First classifier scenes: 6,600 for training and 800 held out, processed frames and labels (class 0 person, 1 target) |
| `crops/` | Person crops sorted into target and other, with `index.csv` |
| `model/` | First shirt classifier (YOLO11n-cls, 128 px), its scores, the blank-shirt check and the real-photo check |
| `scripts_snapshot/` | The scene scripts as they were just before version 2 |

## Known flaws (do not reuse for training without fixing)
1. **Training "other" crops were only blue tops** (plain long and short sleeves). A balancing bug in `prepare_classifier.py` dropped navy and all other colours. Validation and test crops still hold every colour.
2. **Shortcut:** only the target wore the textured cloth (grain and fade). The classifier accepted 41.7% of shirts with the print removed, against 93.9% with it.
3. In `walking_demo_152/` the target was always one body with the same trousers, shoes and skin.
4. People are rarely hidden: about 8% of target boxes in the training scenes were under 90% visible, 0.5% under 45%.
5. Simple ground, trees and walls; procedural walk; no cloth motion; no camera roll.

## Camera in the classifier scenes
Height 2.5 to 6 m; target distance 3.8 to 21.6 m (middle value 10.6 m, 90% between 6.0 and 17.4 m); 66 degree field of view, fixed; blur, noise, exposure, colour cast and compression added afterwards.

## Headline results (rendered test, same generator, so optimistic)
Classifier: target found 95.5%, others wrongly accepted 1.6%. Colour check: 99.1% and 65.3%.

## Totals

| Item | Value |
|---|---|
| version | v1_2026-12-02_first_synthetic_set |
| manifest written | 2026-12-02T16:27:35-05:00 |
| image files | 28916 |
| first image written | 2026-12-02T13:23:15-05:00 |
| last image written | 2026-12-02T16:27:32-05:00 |
| scenes | 7752 |
| person boxes | 27947 |
| target boxes | 9063 |

## Scene sets

| Set | Seed | Scenes | Person boxes | Target boxes | Render started | Render finished |
|---|---|---|---|---|---|---|
| scenes_7400/_ablation/test | 909 | 200 | 736 | 228 | 2026-12-02T16:02:38-05:00 | 2026-12-02T16:04:42-05:00 |
| scenes_7400/part0 | 101 | 3300 | 11927 | 3865 | 2026-12-02T15:00:36-05:00 | 2026-12-02T15:41:21-05:00 |
| scenes_7400/part1 | 202 | 1500 | 5459 | 1773 | 2026-12-02T15:00:36-05:00 | 2026-12-02T15:20:00-05:00 |
| scenes_7400/part2 | 303 | 1800 | 6447 | 2137 | 2026-12-02T15:22:51-05:00 | 2026-12-02T15:44:53-05:00 |
| scenes_7400/test | 909 | 400 | 1466 | 470 | 2026-12-02T15:41:31-05:00 | 2026-12-02T15:46:34-05:00 |
| scenes_7400/test2 | 910 | 400 | 1404 | 446 | 2026-12-02T15:44:53-05:00 | 2026-12-02T15:49:19-05:00 |
| walking_demo_152 | 1 | 152 | 508 | 144 | 2026-12-02T14:29:58-05:00 | 2026-12-02T14:35:27-05:00 |

## Image files by folder

| Folder | Files |
|---|---|
| crops/test/other | 1945 |
| crops/test/target | 913 |
| crops/train/other | 7919 |
| crops/train/target | 7031 |
| crops/val/other | 1428 |
| crops/val/target | 707 |
| model | 2 |
| model/shirt_cls | 15 |
| scenes_7400/_ablation/crops/test/other | 503 |
| scenes_7400/_ablation/crops/test/target | 228 |
| scenes_7400/_ablation/test/images | 200 |
| scenes_7400/part0/images | 3300 |
| scenes_7400/part1/images | 1500 |
| scenes_7400/part1/raw | 13 |
| scenes_7400/part2/images | 1800 |
| scenes_7400/test/images | 400 |
| scenes_7400/test2/images | 400 |
| static_renders | 15 |
| walking_demo_152 | 3 |
| walking_demo_152/crops/other | 218 |
| walking_demo_152/crops/target | 72 |
| walking_demo_152/images | 152 |
| walking_demo_152/raw | 152 |

Every image is listed with its time in `index.csv`; the same figures are in `manifest.json`.
