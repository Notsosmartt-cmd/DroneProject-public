---
title: >-
  Synthetic training data for the blue shirt: feasibility and prior work
category: references
tags: [drone, computer-vision, synthetic-data, blender, sim-to-real]
sources:
  - conversation:2026-12-02
  - https://arxiv.org/abs/2204.02611
  - https://github.com/Yanan-Wang-cs/ClonedPerson
  - https://github.com/amanullah7x/uav-synthetic-aerial-detection
  - https://github.com/DLR-RM/BlenderProc
  - https://polyhaven.com/license
  - https://static.makehumancommunity.org/mpfb.html
  - https://link.springer.com/doi/10.1007/s11633-013-0740-y
created: 2026-12-02T00:00:00Z
updated: 2026-12-03T00:00:00Z
summary: >-
  Whether the shirt can be modeled in 3D and rendered into training images on the owner's PC instead of hand collection, what others have published, a proposed pipeline, and the experiment that would show whether it works.
provenance:
  extracted: 0.45
  inferred: 0.5
  ambiguous: 0.05
base_confidence: 0.55
lifecycle: draft
lifecycle_changed: 2026-12-02
---

# Synthetic training data for the blue shirt

> Written 2026-12-02. Test renders and a fixed human model were made the same day (below). Nothing has been trained. Effort and timing figures are estimates. The tracking design is in `docs/STAGED_PLAN.md`. Hub: [[projects/drone/drone-project-overview]].

## Verdict
Feasible on this PC. It can cut hand collection a lot but not remove it: real footage is still needed to test the result, and a little real training data is advisable. For a classifier that knows one shirt, filming it and cropping automatically is probably quicker than building the render pipeline, so the pipeline earns its place as an experiment and for conditions that are hard to film.

## First test render (2026-12-02)
Scripts: `sim/shirt_render/` (`prep_shirt.py`, `render_shirt.py`, `sheet.py`); photos and images stay out of git.
- Two flat-lay phone photos were enough for a rough cut-out model: each side puffed into a shell on a stand-in figure, in Blender 4.2 on the RTX 5060 Ti (Cycles, OptiX).
- About 4 s per 1920 x 1080 image at 64 samples, after a first-run setup of about 4 minutes. One simple scene, with about 12 GB of graphics memory already in use by other programs.
- Median blue hue in the renders: 222-223 in sun and overcast, 226 backlit (photos about 222). This shows the render keeps the photo color, not that it matches an outdoor camera.
- Shirt box labels were produced automatically.
- Not yet: a wearable 3D garment, side views, walking, varied backgrounds, lookalikes, camera effects. The photos' indoor shading is baked into the texture.

## Blender 5.3, MPFB and Blender MCP (2026-12-02)
- Blender 5.3.0 and 4.2.0 are both installed side by side.
- MPFB 2.0.18 (GPL-3.0-or-later, about 76 MB installed) was added to 5.3 from extensions.blender.org. `sim/shirt_render/mpfb_shirt.py` puts the photographed shirt on an MPFB human; front, back, side and 6 m renders work. Rough edges: ragged collar and hem, broken-up sleeve lettering, no hair or shoes, no walking pose.
- **Blender MCP servers:** there is an official Blender Lab server (needs Blender 5.1 or newer, per search results; its page refused the fetch) and a community one, MCP for Blender (https://github.com/ahujasid/mcp-for-blender). Both run model-written Python inside Blender. The community add-on's socket has no authentication and it sends a minimal usage record unless `DISABLE_TELEMETRY=true`. Developer comments are mixed: useful for scripting and simple scenes, weak on precise modeling and characters. None installed; command-line Python scripts do the job here and are repeatable.
- **Shirt identity:** text searches found no exact match; a Google Lens search (2026-12-02, with the owner's approval, using a shirt-only image) did. It is the boohooMAN Oversized Reverse Loopback Heart Print Long Sleeve Spray Wash T-Shirt, cobalt, SKU BMM99297-119-37: https://us.boohoo.com/product/boohooman-oversized-reverse-loopback-heart-print-long-sleeve-spray-wash-t-shirt_bmm99297?colour=cobalt
  - Product page, read 2026-12-02: $28.00 (shown against $54.00); sizes XS to XL offered only a "notify me" option; 60% cotton, 40% polyester; oversized fit; model is 6'1" and wears M.
  - Size guide gives chest to fit only, not garment measurements: XS 86.5, S 91.5, M 96.5, L 102.5, XL 108.5 cm. Measure the garment by hand for the model.
  - The owner's shirt is size L (reported 2026-12-02): chest to fit 102.5 cm. The garment's own measurements are still unknown.
  - Three model photos (front, back, front closer). The back is plain with sleeve lettering at the sides. The photos show a faded spray wash that looks stronger than on the owner's pictures. Downloaded 2026-12-02 with the owner's approval to `sources/downloads/boohoo-bmm99297/` (kept out of git). They are the retailer's photos: local reference only.
  - Blue pixels, median hue / saturation / brightness: product photos 224 / 66-67 / 52-60; owner's indoor phone photos 222 / 87 / 40. Hue agrees closely; saturation and brightness do not. Lighting, camera processing and wash could each account for it, and these photos cannot separate them.

## Fixed human model and inferred sizes (2026-12-02)
`make_textures.py` builds flat textures (heart from the owner's photo, sleeve lettering from the retailer's front photo, both kept out of git) and `mpfb_shirt.py` now cuts collar, hem and cuffs with flat planes, adds rib bands, loosens the fit and hangs the body as a tube below the hips. Ragged edges and broken lettering are gone. Still missing: walking poses, cloth motion, side lettering checked against a worn video, real shoes and varied faces.

Size L, **inferred, not measured**:

| Dimension | Estimate | Basis |
|---|---|---|
| Chest, laid flat | about 62 cm | Proportions in the owner's flat photo, anchored on length; an oversized chart seen in a search summary agrees (its page returned 404) |
| Length | about 75 cm | Product back photo scaled by the 6'1" model, who wears M, gives about 74 |
| Shoulder | about 57 cm | Same photos and chart; weak |
| Sleeve from the drop shoulder | about 58 cm | Photos; weak, plus or minus 5 |
| Heart print | about 46 x 40 cm | Proportions in the owner's flat photo. Larger than the earlier 30 cm guess |

**Fabric:** 60% cotton, 40% polyester reverse loopback knit. Modeled as matte (roughness 0.95), slight sheen, fine surface grain, broad soft folds. A 1 mm loop is about 0.15 pixel at 10 m in a 1920 px, 66 degree image, so weave matters far less than color, fade, outline and folds.

**Media for modeling:** enough for training renders. Useful extras: a slow 360 degree video of someone wearing it in overcast light, and each sleeve photographed flat with the lettering up.

## Training design (proposed, untested)
Two stages. A detector pretrained on a general set (it already knows "person") finds people; a small classifier, also started from pretrained weights, judges each person crop "target shirt" or "not". The combination happens by construction at run time, so no box intersection is needed. The classifier trains on crops of people **wearing** the shirt and people not wearing it, never on flat shirt photos. Rendered scenes should hold several people, pass through the same detector, and take their labels from the renderer.

Alternatives to compare later: one detector with "person" and "target" classes (one pass, but needs every person in every frame labeled and a full retrain for a new shirt); a separate full-frame shirt detector intersected with person boxes (two heavy passes, not worth it on a Pi 4).

## Data to collect (starting amounts, estimates)

| Set | Video | Crops after sampling about 1 frame per second |
|---|---|---|
| Training, shirt worn | about 24 clips of 45 s | about 1,000 |
| Training, not the shirt | about 20 clips of 45 s with other people and tops | 1,000 or more |
| Held-out test, separate day | about 8 worn and 6 not | 500 or more |
| Synthetic | renders | 5,000, growing to about 20,000 only while the real test score improves |

For detector fine-tuning, the Ultralytics YOLOv5 tips page (read 2026-12-02) recommends at least 1,500 images and 10,000 labeled instances per class, about 0-10% background images, every instance labeled, and starting from pretrained weights for small sets. VisDrone can supply much of that; add several hundred own frames.

Cover: sun, overcast, low evening sun, open shade, backlight; grass, pavement, tree line, building wall, parked cars; 3, 5, 8, 10 and 15 m; camera 3-6 m high (window, balcony); mostly back views (about half back, a third side, the rest front); walking, turning, bending, partly hidden, a second person crossing. Negatives: blue T-shirts, blue long sleeves and hoodies, navy, jeans, blue objects. Film only people who agree. Add drone-camera footage after first flights.

## Walking-people test set (2026-12-02)
Scripts in `sim/shirt_render/`: `people.py` (skinned, procedurally walking people), `walk_scene.py` (random scenes, labels from the renderer), `make_dataset.py` (blur, exposure, noise, compression, crops). Output in `sim/shirt_render/dataset/`, kept out of git because it uses the retailer's sleeve lettering.

- Eight people: the target, a plain blue long sleeve lookalike, a blue short sleeve, navy, black, grey, red and white tops.
- 80 random stills and a 72-frame crossing sequence at 1280 x 720: 508 person boxes, 72 target crops and 218 other crops from the stills.
- Measured: building the people 7.5 s once; stills mean 1.63 s each (131 s), sequence frames 1.67 s (120 s). Blender used about 2 GB of memory, about 1 GB more graphics memory than before the run, and about 18 of 32 processor threads on average; graphics load was low in a few samples (3-39%). The processor is probably the limit (inferred).
- Estimate: 6,000 stills about 3 hours and about 8 GB; 20,000 about 9 hours.
- Seen by eye: from behind and at range, the target and the plain blue long sleeve look nearly the same; the sleeve lettering is often the only difference. This is the case to test first.
- Not yet: no detector has been run on these images, no model trained. Weak points: simple ground and trees, one body type per person, procedural walk, no cloth motion. Classes need balancing (about 3 other crops per target crop).

## Cost on the Pi 4: two models or one
- Ultralytics model table (read 2026-12-02): YOLO11n detector 6.5 B FLOPs at 640; YOLO11n-cls 0.4 B at 224.
- Q-engineering ncnn table (read 2026-12-02): YOLOv8n at 640 on a Pi 4, column marked 1950, 3.1 FPS inference only.
- Estimates, unmeasured: detector at 320 about 1.6 B and perhaps 100 ms; classifier at 128 about 0.13 B per person. Three people classified every frame adds roughly 25 ms; every fifth frame, about 5 ms on average.
- A combined two-class detector ("person", "target") costs about the same as the detector alone and is feasible with renderer labels, but sees the torso at about 12 x 15 pixels at 10 m with a 320 input, against about 74 x 90 for a crop from a 1920 wide frame. Preference: two stages; train both from the same renders and compare.
- Flow: frame, detector, tracker, classifier on crops, lock rule (exactly one match, else hold), controller, PX4.

## Render benchmark and stock detector test (2026-12-02)
Other programs' models were unloaded first (about 1.7 GB of graphics memory in use, against about 12 GB earlier). Blender used only the RTX 5060 Ti (OptiX). The bottleneck was denoising on the processor.

| Setting (1280 x 720, 32 samples) | Render per image | Processor threads busy | Images per second, whole run |
|---|---|---|---|
| Processor denoising (the earlier setting) | 1.43 s | 14.9 | 0.49 (24 images) |
| Graphics card denoising | 0.40 s | 1.6 | 1.45 (60 images) |
| Same, 2 Blender copies | 0.57 s | 3.1 | 2.24 |
| Same, 4 copies | 1.30 s | 5.3 | 2.38 |
| Same, 6 copies (about 7.6 GB graphics memory) | 1.79 s | 7.4 | 2.62 |

Whole-run rates include about 8 s of start-up and building. `walk_scene.py` now denoises on the graphics card by default. Two copies give most of the gain: 6,000 scenes in roughly 45 minutes (estimate from these rates).

**Stock YOLO11n** (official release file in `sources/downloads/yolo/`, not in git; `eval_detector.py`), on the 152 renders, confidence 0.25, IoU 0.5, people at least 45% visible and 30 px tall:

| Input size | People found | False boxes | Found at 10 m and over |
|---|---|---|---|
| 320 | 473 of 506 (93.5%) | 34 | 192 of 214 (89.7%) |
| 640 | 492 of 506 (97.2%) | 31 | 210 of 214 (98.1%) |

These are rendered images with simple backgrounds, so they say nothing yet about real footage or Pi speed. No classifier has been trained (`yolo11n-cls.pt` is downloaded).

**Two models first, combined later:** feasible. Keep one interface (boxes with a target score) so either can sit behind the tracker, and compare both on the same held-out footage: people found, wrong accepts and misses of the target by distance, wrong switches, time to reacquire, speed on the Pi.

## First shirt classifier (2026-12-02)
**Data.** 6,600 training scenes and 800 test scenes (1280 x 720), with appearance redrawn per scene and the shirt worn by three bodies. Crops: train 7,031 target and 7,919 other; validation 707 and 1,428; test 913 and 1,945 (913 of the others are the plain blue long sleeve). Crop preparation took 78 s. One render copy of two crashed after 1,500 scenes (access violation in Blender's Python layer, `VCRUNTIME140.dll`); the rest was re-rendered with `render_recover.py`.

**Model.** YOLO11n-cls from the official weights, 128 px, 142 s of training on the RTX 5060 Ti, 17 epochs, best at epoch 9. Weights in `sim/shirt_render/runs/shirt_cls/weights/best.pt` (not in git).

| Held-out renders, threshold set on validation | Classifier | Colour check |
|---|---|---|
| Target found | 95.5% | 99.1% |
| Others wrongly accepted | 1.6% | 65.3% |
| Plain blue long sleeve accepted (913) | 0.2% | 100% |
| Navy accepted (192) | 1.0% | 86.5% |
| Target found at 10 m and over (523) | 95.2% | 98.9% |

**Real photographs (far too few to mean much):** retailer model photos wearing the shirt, classifier 2 of 3 accepted, colour check 3 of 3. People in two Ultralytics sample pictures, classifier 0 of 6 accepted (two scored 0.86 and 0.54 against a 0.87 threshold), colour check 1 of 6. One retailer photo also supplied the lettering texture.

**Shortcut found.** The first 200 test scenes were re-rendered with the heart and lettering removed (`ablation.py`, 228 paired target crops): accepted 93.9% with the print, 41.7% blank. The print matters, but the classifier also accepts many blank targets while rejecting plain blue lookalikes, so it has learned something else that only the target's fabric textures have (grain, fade or shading range; inferred). Next: give the lookalikes the same cloth textures and retrain, then test on real footage.

## Why the AMD card was slower (measured 2026-12-02, `probe_gpu.py`)
Same scene of five walking people, 1280 x 720.

| | RTX 5060 Ti (OptiX) | RTX 5060 Ti (CUDA) | RX 6700 XT (HIP) |
|---|---|---|---|
| Added time per sample | 5.8 ms | 7.4 ms | 32 ms |
| 32 samples, no denoising | 0.22 s | 0.31 s | 0.63 s |
| 32 samples, "graphics card" denoising | 0.29 s | 0.39 s | 1.67 s |
| Processor time during that render | 0.3 s, 1 thread | 0.7 s | 29 s, about 17 threads |

- Light tracing is about 5.5 times slower per sample. NVIDIA's ray-tracing hardware explains only part (CUDA without it is still 4.3 times faster than the AMD card). AMD's HIP-RT option did not help per sample and added about 0.4 s per image.
- Denoising silently runs on the processor with the AMD card.
- PCIe is not the cause: AMD x16 gen 4, NVIDIA x8 gen 5.
- One NVIDIA copy alone: 2.7 images/s. Beside an AMD copy with denoising: 1.86 plus 0.54 (processor about 70% busy against 14%). Beside an AMD copy without denoising: 2.57 plus 1.36, about 48% more in total. Not measured: two NVIDIA copies plus AMD without denoising. AMD images made this way are noisier.
- **Correction:** an earlier result that AMD without denoising made things 16% slower was wrong. One NVIDIA copy crashed (15:20:10) a few seconds after that AMD job started, so the rate then counted one NVIDIA copy. The timing means the AMD start may have contributed to the crash; not established.

## AMD denoising, and a bug in the first classifier's training set (2026-12-02)
- Blender 5.3.0 reports no GPU denoiser for the RX 6700 XT (`has_oidn_gpu_devices` False; True for the RTX 5060 Ti), so denoising runs on the processor.
- Search summaries of Blender's 5.2 Cycles release notes say GPU denoising was turned off on RDNA 2 cards because of ROCm incompatibilities; the page itself refused the fetch (https://developer.blender.org/docs/release_notes/5.2/cycles/). Earlier support on RDNA 2 covered only Navi 21; the 6700 XT is a different chip (Navi 22, background knowledge). The Open Image Denoise library still lists RDNA 2 (https://github.com/RenderKit/oidn; changelog: "Navi 21 only" at first, "extended RDNA 2 support" in 2.4.0).
- HIP-RT: one user in a Blender 4.5 report found it slower than HIP on a 6700 XT, another could not reproduce it (https://projects.blender.org/blender/blender/issues/137809, search summary). Measured here: no gain per sample and about 0.4 s added per image.
- Ways to use the card (only the first measured): render without denoising; cap that copy's processor threads; turn HIP-RT off. Two NVIDIA copies remain the choice.
- Saved Blender preferences have no Cycles device selected; choose OptiX in Preferences for the viewport.

**Bug:** the crop balancing in `prepare_classifier.py` kept every blue "other" crop and, because there were more of those than target crops, dropped all other colours. The first classifier trained on 7,031 target crops against 7,919 others made only of plain blue long sleeves (6,586) and blue short sleeves (1,333). Navy and other colours were never in training, so their acceptance rates above are on unseen colours. Validation and test still held every colour. The balancing is fixed (two thirds blue, one third other); no retraining yet.

**Viewing a scene:** `walk_scene.py --save-blend` writes `sim/shirt_render/view/walk_view.blend`, a 72-frame crossing sequence to play in Blender 5.3 (not in git).

**Version 2 render stopped (2026-12-02):** it ended with the session at 16:51 with 1,800 of 3,300 scenes saved in each of `part0r` and `part1`; the test sets, crops and retraining have not run.

## Environments reviewed for later versions (2026-12-02)
Verdicts come from the BlendSwap pages and BlendKit's search data. BlendKit's add-on 3.21.8 (checksum matches its GitHub release) is installed in Blender 5.3 but not enabled, and Blender's online access was allowed at the owner's request.

**Downloaded 2026-12-02 at the owner's request.** `sim/shirt_render/fetch_scenes.py` took the six free BlendKit scenes from its public API without an account, into `sim/environments/` (not in git; each folder has a `source.json` with licence and checksum): Pine Ridge 127.8 MB (2K), Grassland 39.9 MB, City scene 479.2 MB, Summer Garden 452.0 MB, Winter Forest 28.1 MB (2K), Desert Highway 101.2 MB (2K). Kept as optional: Winter Forest, Desert Highway and Grass and trees. BlendSwap 16674 needs a signed-in account; the owner downloaded it on 2026-12-03 (53.9 MB zip, CC0, now in `sim/environments/grass_trees/`). Results of opening and testing them are below.

| Asset | Source, license | Size | Verdict |
|---|---|---|---|
| Pine Ridge (`ba439aad-ce28-4a2c-93df-64176a3d608e`) | BlendKit, royalty free (some parts CC0) | 128 MB at 2K; 174 MB full; 3.2 M faces; Blender 5.1.1 | Use, training |
| Summer Garden (`34e66d95-a05d-4adc-a0c5-f16c82b39021`) | BlendKit, royalty free | 452 MB; 14 M faces; 4.5.1 | Use, held out for testing; check graphics memory |
| City scene (`a1600774-b49a-4590-82f8-f663047f5c8d`) | BlendKit, royalty free | 479 MB; 3.3.0 | Use for streets and paved areas; saved at dusk, so daytime needs a replaced sky |
| Grass and trees system (blendswap.com/blend/16674) | CC0 | 51 MB; Cycles 2.7 | Use as a plain field, training; parts only, so the ground is built at run time |
| Neo Tokyo City Abstract (`d685fed5-68a7-4d58-9a98-fc21c186f311`) | royalty free | 34 MB | Skip: neon night with mist |
| Night Cafe in Japan town (`1c7219ab-5a73-406e-a11e-50574fd7c524`) | royalty free | 372 MB | Skip: rainy night |
| Low-poly foliage (blend/7131) | listed CC0 | 16 MB; Blender Internal | Skip: a comment questions where parts came from |
| 3 Realistic Trees (blend/13699) | CC0 | 36 MB; Blender Internal | Skip: old materials, a report of purple trees |
| Lowpoly man (blend/8012, listed twice) | CC0 | 2 MB | Skip: a character, not a place |
| Clothing and character kit (blend/28676) | CC0 | 192 MB; Eevee | Skip for now: not a place |

Two more BlendKit scenes, same author (listing data only, read 2026-12-02):

| Asset | Size | Verdict |
|---|---|---|
| Realistic Grassland by geo nodes (`2a0eb0e7-83fe-4763-9076-5b62e98e3f30`), royalty free | 40 MB; Blender 4.4.3; face count listed as 1, so real geometry unknown; one quality rating, 6 of 10 | Try for training: fills the plain-field gap. Check grass height around feet and memory |
| Winter Snow Forest Sunrise (`2e89ee62-f99b-40e4-ac79-eb050c072d25`), royalty free | 28 MB at 2K, 108 MB full; 181k render faces; Blender 5.2.0; two ratings, 9 of 10 | Optional, testing only: pink sunrise light and blue snow shadows stress a blue-shirt check; snow is unlikely at the flying site (assumption) |

Third scene (listing data only, read 2026-12-02): **Supercars on Wet Desert Highway** (`c3a7000f-7bd0-4c03-ab16-8204bacede46`), royalty free, Blender 5.2.0, 4.5 M render faces, 101 MB at 2K and 104 MB for the source file, one quality rating (8 of 10). Three cars on a rain-wet road at sunset. Verdict: optional, testing only, low priority. Cars give something to walk behind and an orange distractor, but sunset desert light and wet reflections are far from the likely flying site (assumption). It does not fill the daytime parking-lot gap.

Each scene will need: ground height found under each person, camera spots checked for clearance, a memory test, and a look at materials in 5.3. BlendKit's terms do not mention model training. Gap left: a plain field and a daytime parking lot.

## Scene test results (2026-12-02)
All six open in Blender 5.3 with embedded scripts disabled; none had scripted drivers. `env_test.py` (settings in `env_scenes.py`, run by `run_env_tests.py`, scored by `env_report.py`) puts four walking people in each scene (target, same cloth without print, two other tops) and renders ten 1280 x 720 stills at 32 samples on the RTX 5060 Ti, with the scene's own view transform. Images and label sheets are in each scene's `test/` folder.

| Scene (use) | Stock YOLO11n found | False boxes | Render / spot search, median s per image | Graphics memory rise | Notes |
|---|---|---|---|---|---|
| Pine Ridge (training) | 31 of 35 | 1 | 2.0 / 1.4 | 2.2 GB | Bright; a small terrain, so its edge and the void beyond show in some views |
| Grassland (training) | 40 of 40 | 0 | 46.0 / 5.9 | 5.2 GB | Slow and dark as authored |
| City (training) | 36 of 40 | 4 | 3.2 / 0.5 | 4.9 GB | Daytime sky and sun added at run time |
| Summer Garden (testing) | 37 of 37 | 2 | 6.5 / 13.4 | 4.3 GB | Dense grass and leaves |
| Winter Forest (testing) | 36 of 38 | 7 | 8.4 / 61.8 | 3.4 GB | Slow spot search |
| Desert Highway (testing) | 39 of 40 | 4 | 3.0 / 0.6 | 2.9 GB | Cars, wet reflections |

Scored people are at least 45% visible and 30 px tall. Every scored label had a person in a separate mask render. Memory is the rise on the whole card for one Blender copy. Times exclude the mask render, which adds about as much as a render. Grassland's render time did not fall with 16 samples or fewer bounces, so scene preparation is the likely cost (inferred).

**Faults found by the first run, and fixed:**
- Winter Forest and Grassland show fewer instances in the viewport than in the render (an "Is Viewport" node), so ray casts missed trees and hidden people were labelled visible (detector found 24 of 38). `match_render()` now evaluates the render version. Grassland keeps the viewport version, because ray casts against full density took 454 s an image; its labels rest on the mask check.
- People stood knee-deep in sand over the desert road surface.
- The city is saved at dusk.
- Cameras sat in leaves or looked past the edge of the terrain.

**First classifier (version 1) on these 60 images:** target accepted 48 of 56; others wrongly accepted 31 of 174, of which 19 of 57 were the same blue cloth without print. That fits its known fabric shortcut. Ten images a scene is far too few to rank scenes or score a model.

### Grass and trees (BlendSwap 16674, tested 2026-12-03)
The file is a set of parts saved in Blender 2.76: two 8 m grass patches, four tree objects in a row, no surrounding ground, a sky image of an indoor floor and ceiling lights, and grass switched off for rendering. `env_compose.py` builds a 56 m lawn from 49 copies of one patch, plants 25 trees, adds a plain ground to the horizon and a daytime sky and sun, all in memory.

| Scene (use) | Stock YOLO11n found | False boxes | Render / spot search, median s per image | Graphics memory rise | Notes |
|---|---|---|---|---|---|
| Grass and trees (training) | 37 of 39 | 1 | 21.8 / 0.4 | 2.9 GB | Short lawn; flat, plain land beyond it |

Ten images, no failed views, every scored label borne out by the mask render. Ray casts skip the grass tufts, so labels rest on the mask check. A two-image trial rendered at about 13.5 s an image; the cause of the difference was not measured. Version 1 classifier: target accepted 8 of 10, others 5 of 29, of which 3 of 10 were the same cloth without print.

## First real shirt data (2026-12-03)
The owner supplied 2 phone videos and 20 photos (iPhone, recorded 2026-12-03). Kept local, out of git: `sources/downloads/target_shirt_2026-12-03/`, with a MANIFEST.md listing every file. The originals carry GPS; the derived files were written without metadata.

- **Videos:** one wearer in the shirt on a lawn, filmed through a window, so the camera is a few metres up as planned for window footage. IMG_2415: 1080p, about 60 fps variable, 168 s. IMG_2416: 4K 30 fps, 217 s. Both H.264, SDR, portrait. Working copies are 1080 x 1920 at a constant 30 fps with no audio; clips cut to the stretches with the wearer in view (52-128 s and 53-177 s). Frames every 0.5 s: 153 and 249 in those stretches, plus 10 empty-scene frames from each video.
- **Stock YOLO11n person scan** (confidence 0.25), measured: at 1280 input, a person in 83 of the 153 and 173 of the 249 frames, with no frame holding two boxes. At 640 input, about the same count, plus 11 frames with two boxes and at least one false box.
- **Review, every frame (2026-12-03):** the wearer is in view in 265 frames. The detector boxed 256, all correct, no false boxes. Of the 9 missed, 3 show the wearer plainly (behind a reflection in the glass, small beside the building, behind bushes), 1 is half cut off by the edge and 5 are slivers at the edge. 3 boxes hold only legs. Labels are written as YOLO files (class 1 target, as in the rendered data), with empty files for the 157 frames with nobody in view (`sim/shirt_render/real_label.py`).
- **What it shows:** the print and sleeve lettering are clear on the worn shirt from this height. IMG_2416 is hazy, with glare bands from the glass.

**First classifier and colour check on the real crops** (`sim/shirt_render/real_score.py`; v1 model, thresholds 0.87 and 0.12 set on rendered validation crops, not retuned). 253 crops with the shirt in the box, all the target. View tagged by eye: front means the heart print is in view, even partly.

| Crops | Classifier | Colour check |
|---|---|---|
| All | 68.4% | 79.1% |
| IMG_2415, clear glass (81) | 71.6% | 97.5% |
| IMG_2416, hazy glass (172) | 66.9% | 70.3% |
| Front (94) | 98.9% | 74.5% |
| Side (65) | 76.9% | 87.7% |
| Back (69) | 20.3% | 89.9% |
| Bent or crouched (25) | 64.0% | 44.0% |

- On renders the same classifier found 95.5% of targets, and most rendered views are from behind. On real backs it finds 20%. So its rendered score on backs came from something renders have and the real shirt does not, which fits the fabric shortcut found by the blank-shirt check (inferred). On real footage it behaves mostly like a detector for the heart print.
- Shrinking each crop so the person is 110 px tall, near the smallest rendered training crops, changed the totals by 2 points or less.
- The colour check loses most in haze (97.5% against 70.3%) and on front views, where the white print covers much of the torso it measures.
- Wrong accepts are still unmeasured: nobody else is in this footage.
- **Shirt blue, measured 2026-12-03** (median hue / saturation / brightness of blue pixels): flat photos indoors, front 224 / 96 / 30, back 222 / 76 / 38; worn outdoors through clear glass (IMG_2415 crops) 218 / 70 / 33; through hazy glass (IMG_2416) 222 / 45 / 19. Hue holds within about 6; saturation and brightness move a lot with light and glass, so renders should vary those widely and keep hue near 218-224.
- For the design: a lock taken on a front view can be held through back views by the tracker, but recognising the wearer again from behind would fail with this model. The version 2 renders, where every top shares the same cloth, are meant to remove the shortcut. Score any new model on these crops.
- **Limits:** one day, one wearer, one outfit, nobody else in view, through glass, from a phone and not the drone camera. Consecutive frames are near-duplicates. It can measure targets found, by pose and lighting, but not wrong accepts.
- **Photos:** all flat on a tiled floor in indoor light. Front views (2417-2422, a dog in most; 2422 square on with both sleeves' lettering up), front with white paper sheets (2423, 2424), back views (2425-2428, 2433), fabric close-ups (2429-2431), seam (2432), heart print close-ups (2434, 2435), crumpled (2436). These are for the render model (textures, colour, cloth grain, and size if the paper is a known size), not for classifier training. The training design uses only crops of the shirt being worn.

## Shirt measured and textures rebuilt from the photos (2026-12-03)
**Measured** from the flat-lay photos, straightened on the square floor tiles (grout crossings picked by eye, fit within 1-4 px). One tile is 32.8 cm, from the top edge of a US Letter sheet (21.59 cm) lying flat in IMG_2423; that rests on one edge, so roughly plus or minus 4%. These replace the inferred sizes above.

| Dimension | Measured | Was inferred |
|---|---|---|
| Chest, laid flat (lower body) | 54.5 cm (IMG_2423), 55.7 (IMG_2422) | about 62 |
| Length, top of back collar to hem | 70.2 cm | about 75 |
| Front neckline seam to hem | about 61.5 cm | — |
| Sleeve, drop-shoulder seam to cuff | 51-54 cm (four views) | about 58 |
| Sleeve laid flat, width | 16-18 cm | — |
| Heart print | 44.3 x 38.0 cm, top 18.3 cm below the top of the back collar | 46 x 40 |

**Textures** (`sim/shirt_render/make_textures_real.py`, output `sim/shirt_render/out/real/`, not in git):
- Light: a smooth light field fitted to the floor tiles is divided out, and colours become reflectance by comparing with the tiles, whose reflectance comes from the white sheet (taken as 0.88). Folds stay in. Mean cloth colour after this, sRGB 4 / 26 / 76; the hand-set value used before was 14 / 45 / 112.
- Torso front from IMG_2422, back from IMG_2428, cut side seam to side seam in the layout `people.py` expects.
- **Sleeve lettering, rebuilt from all usable photos:** each flat sleeve face is lined up on a reference copy by SIFT feature matching (searching only the matching half of each photo, since both sleeves carry similar lettering), then combined by per-pixel median, which drops the dog, glare and fold shade where other views are clear. Faces used: wearer's left front 5 photos, right front 5, left back 3 (IMG_2425 had too few matches), right back 4. IMG_2417 and 2418 (dog on the sleeves) and 2433 (ultra-wide lens) were left out. The back face is then slid along the sleeve until lettering crossing the outer fold lines up with the front (match 0.57 left, 0.72 right). Result: `out/real/sleeves_unrolled.png`.
- Print-free versions for the "same cloth, no print" lookalike: the front is the real back panel, mirrored, so no heart-shaped wash is left; sleeve lettering is filled from surrounding cloth plus real grain.
- `people.py` now reads the cloth colour and print-free textures from the chosen texture folder (`SHIRT_TEXTURES`).
- Known flaw: a small light patch where one sleeve meets the shoulder seam, from floor showing at the edge of a flat sleeve.

## Window twin: renders of the real footage's setting (2026-12-03)
`sim/shirt_render/window_twin.py` renders the target alone on a lawn with a white rail fence, a white wall and trees casting shade, December early-afternoon sun (about 32 degrees, an estimate), camera 4-5 m up and 9-12 m back, portrait 1080 x 1920 with a 22 degree view (an estimate for the phone zoomed about 2x). The person walks, stands or holds the arms out, facing any way. 90 scenes in the first round, the same seed for each texture set. `twin_score.py` runs the stock detector (1280 input), cuts crops as for the real footage and scores them with the first classifier (threshold 0.87). A camera response (exposure, saturation) is fitted so the shirt's blue matches IMG_2415 (saturation 70, brightness 33), and a glass stand-in is fitted on top to match IMG_2416 (45, 19); both fits land within 1 point. After that fit the colour check is no longer an independent test.

| Back views accepted by the classifier | Clear glass | Hazy glass |
|---|---|---|
| Real footage (26 and 43 crops) | 38.5% | 9.3% |
| Renders, textures from the photos (29) | 69.0% | 65.5% |
| Renders, earlier hand-made textures (29) | 79.3% | 72.4% |

Front views: 100% in every case (real 100% and 98.4%). Side views: renders 91-97%, real 68% and 81%.

- The textures from the photos bring the renders closer to the real footage than the earlier textures in every condition, but a large gap is left on back views.
- **Colour is not the cause:** with the shirt's blue matched to the real footage, rendered backs are still accepted far more often than real ones.
- A first try with a 44 degree lens and the camera 2-4 m away looked down much more steeply than the real footage; rendered backs were then accepted 91%. Fixing the camera alone removed most of that gap.
- Differences still visible side by side: the wearer's long, full hair over the collar against a short bob; wide-leg trousers against close-fitting legs; arms down or hands in pockets in many real back views; renders cleaner and more evenly lit; the real hazy video is much softer than the glass stand-in.
- Round two (below) added MPFB hair, trousers and mocap poses.

### Second round: real hair, trousers and motion capture (2026-12-03)
Same scenes, 240 per set this time (same seed; camera, light and heading identical in all three), textures from the photos. Person: MPFB `punkduck_alpha7_curly` hair and `elvs_male_trouser` trousers, picked by eye as closest to the real back views; poses from the Bandai Namco motion clips (walk, walk-turn, standing). Sources and method: [[references/drone-people-models-and-mocap]]. Camera and glass were fitted again for each set (fits within 0.7 points).

| Back views accepted by the classifier | Clear glass | Hazy glass |
|---|---|---|
| Real footage (26 and 43 crops) | 38.5% | 9.3% |
| Renders, old person: short cap hair, close-fitting legs, scripted walk (86) | 72.1% | 69.8% |
| Renders, MPFB hair and trousers, scripted walk (85) | 61.2% | 56.5% |
| Renders, MPFB hair and trousers, mocap poses (85) | 57.6% | 58.8% |

Side views: real 68.2% and 81.4%; renders 97.5 / 96.3 / 92.5% (clear) and 98.7 / 98.8 / 93.8% (hazy) for the three sets. Front views 100% in every set.

- With about 85 back crops per set, one standard error is about 5 points.
- Hair and trousers lowered back-view acceptance by 11-13 points, the largest single step so far.
- Mocap poses made no clear further difference on backs (-3.6 and +2.3 points, inside the noise) and lowered side views by about 5 points.
- The clear-glass gap is now 19 points (57.6% against 38.5%), down from 31 at 90 scenes and 34 for the old person at 240.
- **Hazy glass is still far off** (59% against 9.3%). The real hazy video is soft and low in contrast, with glare bands; the stand-in fits colour only, not softness.
- Seen side by side: the rendered trousers come out almost white after the exposure fit, while the real ones are mid grey-khaki; the rendered sleeve lettering is crisper than in the real footage.
- Planned then: fit blur and contrast loss for the hazy glass to the real footage, darken the trouser colour to match, then score again. Only when renders and footage score alike is it worth generating overcast and other conditions in bulk.

### Third round: blur, trouser colour, no long hair (2026-12-03)
Long hair was then dropped from the rendered target (owner's call). `twin_score.py` gained two variants with blur fitted to the real footage: the shirt area's sharpness (edge strength over contrast, on the person crop scaled to 256 px tall) is 0.456 in the clear video and 0.305 in the hazy one; renders were already as sharp as the clear video (camera blur 0-0.25 px) and needed 0.75 px more blur after the glass stand-in to reach 0.33. Trousers were darkened from (150, 140, 124) to (77, 72, 64): rendered trousers measured 66% brightness against 34% real after the exposure fit.

| Back views accepted (85-86 crops per set) | Clear | Hazy, colour only | Hazy, colour and blur |
|---|---|---|---|
| Real footage | 38.5% | 9.3% | 9.3% |
| Old person | 72.1% | 69.8% | 72.1% |
| Long hair, light trousers, mocap | 57.6% | 58.8% | 57.6% |
| No long hair, light trousers, mocap | 66.3% | 57.0% | 61.6% |
| No long hair, dark trousers, mocap | 68.6% | 53.5% | 61.6% |

- **Blur is not the cause** of the hazy gap: matching the real softness left hazy backs at 58-72% against 9.3%.
- Long hair had been hiding part of the shirt back; without it, back acceptance rose about 9 points (clear). Trouser colour made no clear difference.
- What is left points at the setting: the hazy video (IMG_2416) shows mulch and patchy grass behind the person in its back views, with the person larger in frame (median box 729 px tall against 402 in IMG_2415), while the window twin copies the IMG_2415 lawn; and the lighting check ([[references/drone-render-assets-and-lighting]]) found the rendered lawn about twice too bright, flat and without texture, so the background around every crop is near white after exposure matching.


### Fourth round: shirt cut fitted to the flat-lay photos (2026-12-03)
The shirt's cut was fitted to the real outline (method and numbers: `docs/SHIRT_BUILD_SPEC.md`, [[references/drone-3d-model-methods-from-videos]]): boxier chest, hem hanging straight, longer sleeves tapering to the cuff. Same scenes and person as the last row above (no long hair, dark trousers, mocap). Scored with the faster `twin_score.py` (same results as before on a check set; about 2 minutes a set instead of 19).

| Back views accepted (86 crops) | Clear | Hazy, colour and blur |
|---|---|---|
| Real footage | 38.5% | 9.3% |
| Before the cut was fitted | 68.6% | 61.6% |
| Cut fitted to the photos | 51.2% | 41.9% |

Side views: 92.4% (clear) against 68.2% real. Fronts 100%. The fitted cut is the largest single step toward the real footage so far (17-20 points on backs); the clear-glass gap is now 13 points. The setting (lawn brightness, texture, shade, sky) is the next suspect.

### Fifth round: Poly Haven sky and lawn, sun from the left (2026-12-04)
`window_twin.py` gained `--sky` (lamp, sunny, overcast or one Poly Haven sky; the sky's own sun lights the scene, turned to the chosen azimuth and scaled to the same light on the ground), `--ground` (noise, lawn or one Poly Haven texture: colour tinted to the real lawn, roughness, normal, height as bump, large soft patches against tiling), `--sun-az`, `--styles` (motion styles) and `--save-blend` (builds one scene and saves it for opening in Blender). Sky and ground picks use their own random stream, so the scenes stay the same. The real clear-glass frames show the sun low from the camera's left (the building wall facing the camera in shade, the wearer's front lit), not behind the person as before; the sun now comes from 295-345 degrees (camera's left and slightly behind), which matched the shirt's shade share best in a 24-scene test (17% against 22% real; 320-360 degrees gave 6%).

| Measure (`light_check.py`) | Real IMG_2415 | Flat lawn, lamp | Poly Haven sky and lawn |
|---|---|---|---|
| Grass hue / saturation / brightness | 88 / 51% / 34% | 96 / 35% / 71% | 84 / 38% / 49% |
| Grass detail | 0.25 | 0.01 | 0.20 |
| Lawn sun-to-shade spread | 2.13 | 1.57 | 1.75 |
| Frame brightness p2 / p50 / p98 | 40 / 101 / 222 | 131 / 242 / 255 | 57 / 136 / 255 |
| Shirt in shade / shirt light spread | 22% / 2.57 | 14% / 2.36 | 13% / 2.21 |

A tone-curve camera fitted to both the shirt and the lawn (`twin_score.py --lawn-ref`) was tried and dropped: it hit the edge of its range and crushed the highlights (p98 121). The lawn's reflectance was lowered instead, toward real grass (about as dark on camera as the navy shirt).

| Accepted by the classifier (240 scenes) | Clear backs | Hazy backs (with blur) | Clear sides |
|---|---|---|---|
| Real footage | 38.5% | 9.3% | 68.2% |
| Fitted cut, sun behind the person, flat lawn (fourth round) | 51.2% | 41.9% | 92.4% |
| Same, sun from the left | 59.3% | 51.2% | 89.9% |
| Same, sun from the left, Poly Haven sky and lawn | 65.1% | 44.2% | 87.3% |

- Each step is near the ±5-point noise. The sun from the left lights the shirt's back better, and better-lit backs are accepted more often. The realistic sky and lawn brought the measured light closer to the footage and side views a little closer, but did not bring back views closer: **looking more like the footage has not, so far, made the classifier behave like it does on the footage.**
- Still unlike the footage, seen side by side (`out/window_twin_vs_real.jpg`): the building wall is a blank white slab that clips to white in sun (real: a textured wall in shade, a roof, shrubs and trees); no window frame or reflection in the foreground; real lawn mowing stripes and fallen leaves.
- The walking poses include the "active" and "youthful" motion styles, which swing the arms high; `--styles normal,feminine,masculine,masculinity` keeps relaxed walks only (492 walk, 1,146 turn, 3,392 stand poses).
- Which way to go next is open: more of the real setting (the wall, objects, window), or accept that the remaining back-view gap comes from the real crops themselves (real cloth folds and wear, the wearer's build) and move to training data with real crops in the mix.
## Prior work
No project was found, in a few searches, that does exactly this (one owner's shirt, rendered, to train a following drone).

- **ClonedPerson** (CVPR 2022) maps clothing from front-view photos onto 3D characters (UV textures, back side filled in by expansion) and renders them in Unity: 887,766 images of 5,621 identities. Trained on it, a re-identification model scored 59.9 mAP on Market-1501 and 18.5 on MSMT17. This is general re-identification across thousands of outfits, not recognition of one shirt. No license was visible on the code page.
- **A personal Isaac Sim experiment** (single run, not peer reviewed) tested on 548 real VisDrone images. Pedestrian AP50: synthetic only 0.114; real fine-tune 0.418; real plus 6,000 synthetic images 0.411. Synthetic added nothing measurable on top of real data there.
- **Following robots** have identified people by clothing pattern before, for example with SIFT features (2013 Springer paper, seen in a search summary).

## Proposed pipeline (untested)
1. Photograph the shirt flat, front and back and both sleeves, in even light, with a white sheet of paper in frame for color.
2. Project the photos onto a long-sleeve garment on a rigged human (MPFB in Blender; Blender 4.2 is installed).
3. Animate walking and turning.
4. Render from drone viewpoints, 5-15 m, camera tilted down, with Poly Haven environment lighting (CC0) and random backgrounds, sun angle, shade, blur and noise. BlenderProc (GPL-3.0) can script this and write labels.
5. Render lookalikes: other blue tops, blue long sleeves without print, navy, jeans.
6. Run the real person detector on the renders and use its crops, so training input matches what flies.

A 3D scan is not needed at first: a scan gives one rigid shape, and plain fabric is likely to scan poorly (background knowledge).

## Main risks
- **Color match:** the rendered blue must match what the drone camera records.
- **Looks:** cloth folds, skin and shadows that look artificial.
- **False confidence:** a good score on renders says nothing about real footage.

## The experiment
Train the same shirt classifier three ways and test all three on one real day of footage never used in training.

| Training data | What it answers |
|---|---|
| Real crops only | The baseline |
| Synthetic only | How far renders get alone |
| Synthetic plus a small real set | Whether renders reduce the real data needed |

Report wrong accepts and misses by distance and lighting, next to the plain color check.

## Cheap way to get real crops
Film clips where only the shirt wearer is visible, run the person detector, and save every crop as "target". Clips of other people become "not target". Little box drawing is needed; check the crops by eye.
