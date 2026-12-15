---
title: >-
  LingBot-Map 2.0 model page: every link, the base streaming checkpoint, the example scenes and demo video, the local copies on this PC, and the local test
category: references
tags: [drone, lingbot-map, 3d-reconstruction, model-page, local-test, research]
sources:
  - conversation:2026-12-10
  - https://github.com/Robbyant/lingbot-map-v2
  - https://huggingface.co/robbyant/lingbot-map-v2-base-streaming
  - https://huggingface.co/collections/robbyant/lingbot-map-v2
  - https://modelscope.cn/models/Robbyant/lingbot-map-v2
  - https://technology.robbyant.com/lingbot-map-v2
  - https://arxiv.org/abs/2611.36099
  - https://huggingface.co/datasets/robbyant/lingbot-map-v2-examples
  - https://huggingface.co/datasets/robbyant/lingbot-map-v2-demo
  - https://huggingface.co/spaces/robbyant/lingbot-v2-space
created: 2026-12-10T00:00:00Z
updated: 2026-12-10T00:00:00Z
summary: >-
  One page for LingBot-Map 2.0 (November 2026, CC BY-NC 4.0, base streaming model only): where everything is online, the checkpoint and its checksums, the six example scenes and the demo video, what was downloaded to this PC and where, and the result of the local test on the RTX 5060 Ti.
provenance:
  extracted: 0.7
  inferred: 0.25
  ambiguous: 0.05
base_confidence: 0.6
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# LingBot-Map 2.0 model page

> Written 2026-12-10. Background research, not a design input: it needs a desktop GPU and cannot run on the drone's Pi 4 ([[references/drone-lingbot-map-requirements-memory-and-pi-fit]]). The v1 model has its own page: [[references/drone-lingbot-map-v1-model]]. The MI300X speed-up pull request: [[references/drone-lingbot-map-v2-and-phone-scanning-apps]]. Index: [[references/drone-research-index-2026-12-10]].

## What it is

"Reconsolidatable Streaming 3D Reconstruction" (Robbyant, arXiv 2611.36099, November 2026). This repository releases only the **geometric streaming base model**: causal, frame by frame, RGB in; pose, intrinsics, depth and confidence out, arbitrary scale. The paper's fuller model, which revises past estimates ("geometric context reconsolidation"), is not released. About 1.16 billion parameters (float32 file), a ViT-L/16 encoder (`dinov3_vitl16_causal24` in the config, initialised from the team's own vision backbone per the paper), 512 by 288 input, a 64-frame window, 8 scale frames, 4 camera iterations, up to 1,024 committed frames, FlashInfer required. The authors report lower drift than v1 on long drives (KITTI 24.07 to 17.56 m, VBR 31.12 to 17.01 m, Oxford Spires 8.25 to 6.17 m). Licence: **CC BY-NC 4.0** (non-commercial) for the authors' code and weights; third-party parts keep their licences (DINOv3 licence, FAIR Noncommercial Research Licence, Apache-2.0).

## Links

| What | Where |
|---|---|
| Code | `https://github.com/Robbyant/lingbot-map-v2` (752 stars; cloned at commit `6d38be3`) |
| Weights | `https://huggingface.co/robbyant/lingbot-map-v2-base-streaming`; collection `https://huggingface.co/collections/robbyant/lingbot-map-v2`; mirror `https://modelscope.cn/models/Robbyant/lingbot-map-v2` |
| Paper | arXiv 2611.36099; also `docs/lingbot-map-v2_paper.pdf` in the repository (37.7 MB) |
| Project page | `https://technology.robbyant.com/lingbot-map-v2` |
| Example scenes | `https://huggingface.co/datasets/robbyant/lingbot-map-v2-examples` (1.65 GB) |
| Demo video | `https://huggingface.co/datasets/robbyant/lingbot-map-v2-demo` (`demo.mp4`, 251 MB) |
| Hosted demo | `https://huggingface.co/spaces/robbyant/lingbot-v2-space` (a Gradio app on shared A10G GPUs; uploading images sends them to a third party) |
| AMD MI300X profile | pull request 9 on the repository (unmerged): [[references/drone-lingbot-map-v2-and-phone-scanning-apps]] |

## The checkpoint (Hugging Face `robbyant/lingbot-map-v2-base-streaming`)

| File | Size | Notes |
|---|---|---|
| `model.safetensors` | 4.63 GB | 1,156,796,676 float32 parameters, 1,365 tensors; SHA-256 `9dcd47971f8915e731f19ff50cc42bbdbca97ffd50e3fa138d1e98f707732aeb` per `SHA256SUMS`, **matched by the local copy** (2026-12-10) |
| `model_weights.pt` | 4.63 GB | the same tensors as a PyTorch file; its SHA-256 (`d3ae62a0...`) is the one written in `config.json`. **Not downloaded** (the safetensors file is enough) |
| `config.json` | small | `dinov3_vitl16_causal24`, `spatial_rope: max`, 8 scale frames, window 64, 4 camera iterations, max 1,024 frames, 512 by 288 |
| `SHA256SUMS`, licence files, model card | small | downloaded |

## Example scenes and video

| Scene (`robbyant/lingbot-map-v2-examples`) | Size | Notes |
|---|---|---|
| `courthouse.tar` | 72 MB | 286 frames (the same scene as v1's example) |
| `university.tar` | 96 MB | 324 frames |
| `bund.tar` | 319 MB | 480 frames, the sequence in the LinkedIn post |
| `apartment.tar` | 501 MB | indoor |
| `keble_college.tar`, `oxford_keble_college_05.tar` | 55 MB, 607 MB | 320 preselected keyframes from an 11,544-frame Oxford sequence |
| `prepare_kitti08.py`, `prepare_oxford_kc05.py`, `manifest.json` | small | KITTI 08 needs the official KITTI zip (not downloaded) |

`demo.mp4` (251 MB) is the authors' 1080p demonstration. The repository README also embeds clips; they were downloaded with the v1 clips.

## Local copies on this PC (WSL, `~/lingbot/`, not in git)

Code `~/lingbot/lingbot-map-v2/`; weights `~/lingbot/weights/v2/`; scenes `~/lingbot/data/v2-examples/` (tar files, extracted on first use); demo video `~/lingbot/data/videos/v2-demo/demo.mp4`; environment `~/lingbot/venv2/` (Python 3.12, PyTorch 2.8.0 for CUDA 12.8, the package with its viewer extras, FlashInfer). How to run the test: `tools/lingbot_test/README.md`.

## Local test

**Staged, and (against the owner's instruction to stage only) partly run on 2026-12-10.** No further runs without the owner's word.

- **Staged:** code, weights (checksum matched), the six example scenes, the demo video, `~/lingbot/venv2/`, the CUDA 12.8 compiler for FlashInfer's kernel builds, and `tools/lingbot_test/run_v2.py` with `run_tests.sh` (commands in `tools/lingbot_test/README.md`).
- **Courthouse (286 frames), default float32 backbone:** **6.08 FPS steady** (153 ms a frame), 10.27 GB peak GPU memory, a two-loop camera path matching v1's ([[projects/drone/findings/finding-103-lingbot-map-2-0-base-streaming-ran|finding 103]]).
- **BF16 backbone:** failed in FlashInfer's kernel build (a GCC internal compiler error); its retry was stopped ([[projects/drone/findings/finding-104-lingbot-map-v1-balanced-ran-the|finding 104]]).
- Outputs: `tools/lingbot_test/results/2026-12-10/v2-courthouse/`.

## History

- 2026-12-10: page made; downloads and environment staged on the owner's request.
