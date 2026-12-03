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
updated: 2026-12-02T00:00:00Z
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
