---
title: >-
  LingBot-Map checkpoints, the community ports (GGUF with CPU and Vulkan, MLX, int4 and fp16), how good the models are, and what testing them on this PC would take
category: references
tags: [drone, lingbot-map, 3d-reconstruction, quantization, onnx, gguf, vulkan, ggml, local-testing, research]
sources:
  - conversation:2026-12-10
  - https://huggingface.co/robbyant/lingbot-map
  - https://huggingface.co/robbyant/lingbot-map-v2-base-streaming
  - https://huggingface.co/Asher-1/lingbot-map-gguf
  - https://github.com/Asher-1/lingbot-map-ggml
  - https://huggingface.co/shuinb/Quantized-LingBot-Map
  - https://huggingface.co/fastforks/lingbot-map-fp16
  - https://huggingface.co/uqer1244/mlx_lingbot-map
  - https://huggingface.co/milchstrasse/SURE-Map
  - https://github.com/Robbyant/lingbot-map/issues/80
created: 2026-12-10T00:00:00Z
updated: 2026-12-10T00:00:00Z
summary: >-
  What each LingBot-Map file is (balanced, long, stage-1, v2 base streaming, the sky-mask ONNX that causes the ONNX tag), the community ports found (a validated GGML C++ runtime with CUDA and Vulkan backends, Apple MLX, fp16, int8 and 4-bit versions), the authors' accuracy numbers, and what a local test on this PC's 16 GB NVIDIA card would involve. Nothing was downloaded or run.
provenance:
  extracted: 0.65
  inferred: 0.3
  ambiguous: 0.05
base_confidence: 0.5
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# LingBot-Map checkpoints, ports, quality and local testing

> Checked 2026-12-10 from model cards, READMEs, the Hugging Face API, the v1 paper (in-repo PDF, crude text extraction) and GitHub issues. **Every accuracy and speed figure is the authors' or the porter's own; nothing was downloaded, built or run.** Size, memory and Pi fit: [[references/drone-lingbot-map-requirements-memory-and-pi-fit]]. How it is trained: [[concepts/drone-3d-reconstruction-model-training-explained]].

## What each official file is

| File | What it is |
|---|---|
| `lingbot-map.pt` (v1) | the **balanced** checkpoint, used in the paper, the benchmarks and the offline demo: all-round across short and long sequences |
| `lingbot-map-long.pt` (v1) | better for **long sequences and large scenes**. Same architecture as the balanced one (the same 1,342 tensors by name and shape, with 1,341 holding different values, per the GGUF porter), so it is the same network trained to a different recipe |
| `lingbot-map-stage1.pt` (v1) | the **stage 1 base**: the offline model trained on short clips with global attention, before the streaming stage; the README says it can be loaded into the VGGT model for bidirectional inference |
| `skyseg_batch.onnx` (v1, 176 MB) | a **sky-segmentation network** used to drop sky points from outdoor point clouds. **This is what gives the Hugging Face page its "ONNX" tag;** the reconstruction model itself is not an ONNX file |
| v2 `base-streaming` | the **2.0 streaming base model**: a newer encoder, 512 by 288 input, lower drift on long drives. The authors' fuller 2.0 model, which revises past estimates ("reconsolidation"), was not released |

All of them do the same job: RGB frames in, a camera pose, intrinsics, depth and depth confidence out, one frame at a time, with arbitrary scale.

## The derivatives (the model tree in your screenshot)

| Model | What it is | Notes |
|---|---|---|
| **Asher-1/lingbot-map-gguf** with the C++ runtime `Asher-1/lingbot-map-ggml` | GGUF files (f32 4.6 GB, f16 2.3 GB, q8 1.26 GB, q4 0.70 GB, long variants, a quantised sky mask) plus a **GGML C++ engine with CPU, CUDA and Vulkan backends**; no PyTorch needed | the validated backends are **CUDA and Vulkan** (tested on an RTX 4090); CPU is in the code but not validated; 2,094 downloads, 1 star on the code repository, one author |
| shuinb/Quantized-LingBot-Map | **4-bit weights and activations** (W4A4, "DSFQ"), a 1.91 GB checkpoint, CUDA | on a TUM sequence its trajectory error was 3.39 cm against 3.31 cm for BF16 (direct W4A4: 8.8 cm); the author notes these were development sequences, not blind tests |
| fastforks/lingbot-map-fp16 | the balanced checkpoint rounded to float16, 2.75 GB, no retraining | the camera head stays float32 |
| uqer1244/mlx_lingbot-map | **Apple MLX** weights (fp32, bf16, fp16, int8 1.24 GB, int4 0.72 GB) for Apple silicon GPUs | a separate GitHub MLX port exists (3 stars) |
| milchstrasse/SURE-Map | a fine-tune that adds cross-view uncertainty and self-correction (arXiv 2609.15795) | separate paper and code |
| DanyCZ22/lingbot-map-mobile | a 1.27 GB quantised PyTorch Lite file at 378 by 518 | no model card |

## Can it be ported to CPU or Vulkan? Already, in part

- **Vulkan:** yes. The GGML port runs the full streaming network (attention, rotary encoding, persistent caches, camera and depth heads) through Vulkan and CUDA without cuDNN. Its report: on the official 286-frame test scene the f16 weights match the official checkpoint to within about 1.7e-4 (pose) and 4.7e-4 (depth) RMSE, and q8 within about 1.3e-3 and 3.2e-3, which it says accumulates through the cache, so q8 is not the full-alignment format.
- **Speed (the porter's test, RTX 4090, 286 frames, whole run):** CUDA fast mode 2 min 11 s, Vulkan fast mode 2 min 39 s, against 2 min 14 s for the official PyTorch with FlashInfer: **the port is about as fast as PyTorch on that run, and Vulkan is about 20% slower than CUDA.** That is about 2 FPS averaged over the run, whereas the paper claims 12 FPS on an RTX 4090; the settings and the inclusion of loading differ, which I could not reconcile.
- **Memory is not smaller:** the default profile reserves about 21 to 22 GiB (q8 and f16); steady state is 14.3 GiB at 518 by 378; 12 GiB cards use a bounded profile (scale frames 1, window 4). A 4-bit file does not shrink the graph, because the cache and attention buffers dominate.
- **CPU:** the engine has a CPU backend (GGML's) but no validation or timing was found. With the arithmetic on the requirements page (about 3.5 to 4 TFLOPs a frame), an i9-13900K-class CPU at a few hundred GFLOPS would be about 10 to 20 seconds a frame (my estimate); a Pi 4 is minutes.
- **ONNX of the whole model:** none found; the streaming cache and paged attention make a static ONNX graph awkward (my reasoning). A repo issue asks for NVIDIA Orin support; an issue reports it running on an AMD MI300X with the plain-attention fallback.

## How good are the models? (authors' numbers)

- **v1, Oxford Spires, 320 frames:** trajectory error (ATE) **5.37 m** against 18 to 33 m for the other streaming methods and about 10 to 35 m for offline ones; pose accuracy (AUC@30) 76.5 against under 26 for the other streaming methods and up to 57 for offline ones. On 3,840 frames it stays 5.60 m while competitors fall to 25 to 34 m.
- **v2 against v1 (README, sequence-averaged over full trajectories):** KITTI 24.07 to 17.56 m, VBR 31.12 to 17.01 m, Oxford Spires 8.25 to 6.17 m.
- **Indoor, small scene:** the 4-bit port reports a 3.3 cm trajectory error for the BF16 model on a TUM sequence.
- **Limits the authors state:** scale is arbitrary; no state reset, so the usable range is bounded by the longest distance seen in training and long inputs need a keyframe interval or windowed mode; training used up to 320 views; one issue reports loop-closure drift on a circular path; a 32 GB card ran out of memory on a 6,000-frame video.
- Metres of error over hundreds of metres is good for a feed-forward model and not survey grade. No independent evaluation was found.

## Testing on this PC (inference, not done)

- **Hardware found:** an NVIDIA GeForce RTX 5060 Ti with **16 GB** (also visible inside WSL; no PyTorch there yet), an AMD Radeon RX 6700 XT (the system reports 4 GB; the card's spec is 12 GB), an Intel i9-13900K, 64 GB of RAM, 148 GB free on `G:`. WSL has cmake and gcc.
- **Official PyTorch route (v1, Apache-2.0):** about 4.6 GB of weights (plus the 176 MB sky mask), PyTorch 2.8 for CUDA 12.8, FlashInfer, the repository's example scenes (no own video needed). The maintainers say usage "can be kept under 15 GB", so 16 GB is tight; with FlashInfer missing the fallback keeps keys in float32 and reaches about 21 GB at the default profile, so a smaller profile (fewer scale frames, a smaller window) would be needed. The RTX 5060 Ti is a new architecture; PyTorch's CUDA 12.8 builds cover it, but FlashInfer on it was not checked.
- **GGML route:** build the C++ engine for CUDA or Vulkan and use the q8 or f16 file; the bounded profile fits 12 GB. Vulkan on the AMD card is unverified; the porter validated Vulkan on an NVIDIA card, and its fastest attention path uses cooperative matrices that this older AMD card may lack.
- **Without installing anything:** the authors' hosted demo for v2 (a Hugging Face Space), which means sending your images to a third party.
- **Project rule:** the PC crashes under combined heavy load, so any run goes through `tools/heavy_guard.py` and never beside Gazebo, Blender or training.
- **Downloads need the owner's yes** (weights about 4.6 GB, PyTorch several GB).

## Not found

An independent accuracy comparison; GGML CPU timings; any Vulkan result on an AMD card; a whole-model ONNX or TensorRT export; v2 in GGUF form.

## History

- 2026-12-10: page made on the owner's questions about the checkpoints, ports, quality and local testing.
