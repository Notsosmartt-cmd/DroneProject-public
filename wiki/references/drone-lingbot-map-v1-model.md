---
title: >-
  LingBot-Map (v1) model page: every link, the three checkpoints, the assets and videos, the local copies on this PC, and the local test
category: references
tags: [drone, lingbot-map, 3d-reconstruction, model-page, local-test, research]
sources:
  - conversation:2026-12-10
  - https://github.com/Robbyant/lingbot-map
  - https://huggingface.co/robbyant/lingbot-map
  - https://www.modelscope.cn/models/Robbyant/lingbot-map
  - https://technology.robbyant.com/lingbot-map
  - https://arxiv.org/abs/2604.14141
  - https://huggingface.co/datasets/robbyant/lingbot-map-demo
created: 2026-12-10T00:00:00Z
updated: 2026-12-10T00:00:00Z
summary: >-
  One page for LingBot-Map v1 (the Geometric Context Transformer, April 2026, Apache-2.0): where everything is online, what the long, balanced and stage-1 checkpoints are, the example scenes and demo videos, what was downloaded to this PC and where, and the result of the local test on the RTX 5060 Ti.
provenance:
  extracted: 0.7
  inferred: 0.25
  ambiguous: 0.05
base_confidence: 0.6
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# LingBot-Map (v1) model page

> Written 2026-12-10. Background research, not a design input: the model needs a desktop GPU and cannot run on the drone's Pi 4 ([[references/drone-lingbot-map-requirements-memory-and-pi-fit]]). The 2.0 model has its own page: [[references/drone-lingbot-map-v2-model]]. Ports, quality and derivatives: [[references/drone-lingbot-map-models-ports-and-local-testing]]. Training: [[concepts/drone-3d-reconstruction-model-training-explained]]. Index: [[references/drone-research-index-2026-12-10]].

## What it is

"LingBot-Map: Geometric Context Transformer for Streaming 3D Reconstruction" (Robbyant, arXiv 2604.14141, April 2026). A feed-forward model: RGB frames in, one at a time; camera pose, intrinsics, depth and depth confidence out, with arbitrary scale. About 1.16 billion parameters, a DINOv2 ViT-L/14 encoder (with registers) and 24 alternating frame and cross-frame blocks, 518-pixel input (518 by 378 by default), a 64-frame window, 8 scale frames, a paged key-value cache through FlashInfer. The authors report about 20 FPS on an H800 and 12 FPS on an RTX 4090. Code and weights: **Apache-2.0**.

## Links

| What | Where |
|---|---|
| Code | `https://github.com/Robbyant/lingbot-map` (19.6k stars; cloned at commit `238d9d7`) |
| Weights | `https://huggingface.co/robbyant/lingbot-map`; mirror `https://www.modelscope.cn/models/Robbyant/lingbot-map` |
| Paper | arXiv 2604.14141; also `lingbot-map_paper.pdf` in the repository (17.8 MB) |
| Project page | `https://technology.robbyant.com/lingbot-map` |
| Demo sequences | `https://huggingface.co/datasets/robbyant/lingbot-map-demo` (12.8 GB) |
| Related | Map2SLAM, a real-time SLAM built on it: `https://github.com/robbyant-research/Map2SLAM`; the 2.0 model: [[references/drone-lingbot-map-v2-model]] |
| Useful issues | memory: 6, 71, 73, 80; very long video: 66; AMD MI300X with plain attention: 4; NVIDIA Orin: 48; sky-mask file: 63, 113 |

## The checkpoints (Hugging Face `robbyant/lingbot-map`)

| File | Size | What it is |
|---|---|---|
| `lingbot-map-long.pt` | 4.63 GB | better for long sequences and large scenes; the README's example commands use it. Same architecture as the balanced file, different weights |
| `lingbot-map.pt` | 4.63 GB | the **balanced** checkpoint used in the paper, the benchmarks and the offline demo |
| `lingbot-map-stage1.pt` | 4.76 GB | the stage 1 (offline, global attention) base; loads into the VGGT model for bidirectional inference. **Not downloaded** (not needed to test streaming) |
| `skyseg_batch.onnx` | 176 MB | sky segmentation, used only to drop sky points from outdoor point clouds (`--mask_sky`); the source of the page's ONNX tag |
| `config.json` | small | image size 518, patch 14, embedding 1024, `dinov2_vitl14_reg`, window 64, 8 scale frames, 4 camera iterations |

Checksums (SHA-256), as published by two community ports and **matched by the local copies** (2026-12-10): `lingbot-map.pt` `ee665103348e07e6b826d529b8e61de8f413d5432a4f2e84970d6c8fd2e1cd72` (from the fastforks fp16 card), `lingbot-map-long.pt` `832bc82cbae0bc9bbe946ef5ee1f7226abd8c0e183ccf8beddbb3d133576f409` (from the GGUF card). The official repository publishes no checksum list for v1.

## Assets and videos

- **Example scenes in the repository:** `example/courthouse` (286 frames, 69 MB), `example/university` (324 frames, 93 MB), `example/loop` (237 frames, 42 MB, a loop-closure path).
- **Demo dataset** (`robbyant/lingbot-map-demo`): a 13-minute indoor walkthrough video, about 25,000 frames, stored twice under two names (5.6 GB each, **not downloaded**); `drive_frames.mp4` (128 MB), `lingbo_world_frames.mp4` (41 MB), `lingbo_world2_frames.mp4` (46 MB) (downloaded); a `dynamic/` folder of about 2,400 still frames (not downloaded).
- **README clips:** the GitHub attachment videos linked from the README (downloaded to the videos folder below).
- **Interactive viewer:** `python demo.py --model_path <checkpoint> --image_folder example/courthouse --mask_sky` opens a browser view at `http://localhost:8080`; an offline renderer, `demo_render/batch_demo.py`, makes fly-through videos of long runs (needs NVIDIA Kaolin).

## Local copies on this PC (WSL, `~/lingbot/`, not in git)

Code `~/lingbot/lingbot-map/`; weights `~/lingbot/weights/v1/` (long, balanced, sky mask, config, model card); demo clips `~/lingbot/data/videos/v1-demo/` and `~/lingbot/data/videos/readme/`; environment `~/lingbot/venv1/` (Python 3.12, PyTorch 2.8.0 for CUDA 12.8, the package with its viewer extras, FlashInfer). How to run the test: `tools/lingbot_test/README.md`.

## Local test

**Staged, and (against the owner's instruction to stage only) partly run on 2026-12-10.** No further runs without the owner's word.

- **Staged:** code, weights (long and balanced, checksums matched), the example scenes, `~/lingbot/venv1/`, the CUDA 12.8 compiler for FlashInfer's kernel builds, and `tools/lingbot_test/run_v1.py` with `run_tests.sh` (commands in `tools/lingbot_test/README.md`).
- **Balanced checkpoint, courthouse (286 frames):** 4.29 FPS averaged over the clip, 13.74 GB peak GPU memory, a clean two-loop camera path ([[projects/drone/findings/finding-104-lingbot-map-v1-balanced-ran-the|finding 104]]).
- **Long checkpoint:** failed twice in FlashInfer's kernel build (a GCC internal compiler error); not explained yet (finding 104).
- Outputs: `tools/lingbot_test/results/2026-12-10/v1-balanced-courthouse/`.

## History

- 2026-12-10: page made; downloads and environment staged on the owner's request.
