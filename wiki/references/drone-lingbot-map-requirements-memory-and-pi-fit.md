---
title: >-
  LingBot-Map v1 and v2: system requirements, memory, parameter count, and why neither fits a Raspberry Pi 4 (checked 2026-12-10)
category: references
tags: [drone, lingbot-map, 3d-reconstruction, requirements, memory, parameters, raspberry-pi-4, feasibility, research]
sources:
  - conversation:2026-12-10
  - https://github.com/Robbyant/lingbot-map
  - https://github.com/Robbyant/lingbot-map-v2
  - https://huggingface.co/robbyant/lingbot-map
  - https://huggingface.co/robbyant/lingbot-map-v2-base-streaming
  - https://arxiv.org/abs/2604.14141
  - https://arxiv.org/abs/2611.36099
  - https://github.com/Robbyant/lingbot-map/issues/80
created: 2026-12-10T00:00:00Z
updated: 2026-12-10T00:00:00Z
summary: >-
  Both models are about 1.16 billion parameters stored as 4.6 GB float32 files and need a BF16-capable CUDA GPU with FlashInfer; reported peak GPU memory runs from about 7 GB (community-trimmed, RTX 4060 laptop) to about 15 GB (maintainers' demo), driven mostly by the key-value cache. A Pi 4 lacks the GPU, the memory (4 GB) and the speed (minutes a frame against 21 ms), so neither fits it.
provenance:
  extracted: 0.6
  inferred: 0.35
  ambiguous: 0.05
base_confidence: 0.55
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# LingBot-Map v1 and v2: requirements, memory, size, and the Pi 4

> Checked 2026-12-10 through the GitHub and Hugging Face APIs, both READMEs and model cards, the two papers (in-repo PDFs, text pulled out with a crude script; tables and figures not fully read), and GitHub issues. **The issue reports are third-party and unverified.** No model was downloaded or run. Where the numbers are my arithmetic, they say so. Earlier notes on the v2 speed-up pull request: [[references/drone-lingbot-map-v2-and-phone-scanning-apps]]. How these models are trained: [[concepts/drone-3d-reconstruction-model-training-explained]].

## The two repositories

| | LingBot-Map (v1) | LingBot-Map 2.0 (v2) |
|---|---|---|
| Repository | `Robbyant/lingbot-map`, created 2026-04-15, 19.6k stars, 85 open issues, **Apache-2.0** | `Robbyant/lingbot-map-v2`, created 2026-11-26, 752 stars, 6 open issues; **CC BY-NC 4.0** (non-commercial) per its model card |
| What it is | feed-forward streaming reconstruction: poses, depth, confidence from RGB frames | the "geometric streaming base model" of v2 (no reconsolidation checkpoint released) |
| Backbone and input | DINOv2 ViT-L/14 with registers, 518 by 378 | ViT-L/16 (config name `dinov3_vitl16_causal24`), 512 by 288 |
| Streaming | sliding window 64, 8 scale frames, max 1,024 frames, 4 camera refinement steps | the same window and scale frames, 4 camera steps |
| Checkpoints | `lingbot-map.pt`, `lingbot-map-long.pt` (4.63 GB each), `lingbot-map-stage1.pt` (4.76 GB), a 176 MB sky-mask network | `model.safetensors` and `model_weights.pt` (4.63 GB each) |
| Reported speed | about 20 FPS at 518 by 378 over 1,000 frames with FlashInfer against 10.5 FPS for a plain PyTorch baseline; Table 9: 20 FPS on an H800 and 12 FPS on an RTX 4090 | 47.5 to 48.5 FPS on one MI300X with the pull request, 512 by 288 (author's figures) |

## System requirements

- **Both:** a **BF16-capable CUDA GPU**, PyTorch 2.8 or newer (v1 recommends 2.8.0 with CUDA 12.8), **FlashInfer** (a CUDA kernel library). v1 allows a slower fallback to PyTorch's own attention (`--use_sdpa`) but is still CUDA-only; v2's README says streaming inference requires the CUDA GPU. Python 3.10 (v1) or 3.11 (v2), conda.
- v2 also has an opt-in AMD MI300X path (pull request 9, unmerged).
- Neither README gives a minimum GPU or memory figure. v1 users asked for one in the issues.

## Are they only 1B parameters?

**About 1.16 billion.** The v2 model's Hugging Face metadata lists 1,156,796,676 parameters, all float32, which is why the file is 4.63 GB (4 bytes each). The v1 checkpoints are the same size, so they hold about the same count (my inference from file size; the `.pt` files carry no metadata). Rough split, from standard ViT-L sizes (my estimate): encoder about 0.3B, the 24 frame-attention and 24 cross-frame blocks about 0.6B, camera and depth heads about 0.25B. In BF16 the weights are about 2.3 GB; at 8-bit about 1.2 GB.

The count understates the work: every frame is about 581 tokens (576 patches plus 5 special tokens at 512 by 288) through all 48 blocks, with attention over the cached frames.

## Memory

| Source | What it says |
|---|---|
| v1 issue 6 (April) | a 16 GB GPU ran out of memory; a maintainer replied the demo's memory management was updated so usage "can now be kept under 15 GB" |
| v1 issue 73 | a 4 GB laptop GPU (RTX A500) ran out of memory (3.68 GiB total) |
| v1 issue 73, a user | Kaggle T4: about 14 GB, reducible to 8 GB with patches |
| v1 issue 71, community port | the long "indoor travel" sequence ran on **16 GB RAM plus 8 GB VRAM** with modifications |
| v1 issue 80, community RTX 4060 laptop (8 GB), baseline 320 first frames, 2 scale frames, window 48 | peak **7.13 GB at 3.6 FPS**; with key-value cache downsampling 4.4 GB at 5.4 FPS; the title claims a 2.05 GB minimum with all trims. Accuracy "slight change" per the poster |
| v1 issue 66 | an RTX 5090 (32 GB) ran out of memory on a 6,000-frame video |

**My arithmetic (v2, 512 by 288):** each frame caches 581 tokens x 16 heads x 64 values x 2 (keys and values) x 2 bytes (BF16) x 24 layers, about **57 MB a frame**. The 64-frame window plus 8 scale frames is 72 frames, **about 4.1 GB**, on top of **2.3 GB of weights**: about 6.4 GB before working memory, so roughly 7 to 8 GB. v1 at 518 by 378 has about 1,005 tokens a frame (99 MB a frame); a 50-frame working set plus weights comes to about 7.2 GB, which agrees with the community's 7.13 GB peak. The cache, not the weights, is what grows with the window and the sequence.

## Does it fit a Raspberry Pi 4? No

1. **No supported software.** The code needs a CUDA GPU and CUDA-only kernels; the Pi 4 has neither.
2. **Memory.** The float32 weights (4.6 GB) exceed a 4 GB Pi. In BF16 they are 2.3 GB, then add about 4 GB of cache for the default window. The Pi's CPU (ARMv8.0) has no BF16 arithmetic, so weights would be upcast.
3. **Speed (my arithmetic, assumptions stated).** A frame costs roughly 1 TFLOP in the linear layers plus about 2.4 TFLOPs of attention over the 72 cached frames: **about 3.5 to 4 TFLOPs**. At 48 FPS that is about 180 TFLOP/s, plausible for an MI300X. A Pi 4 sustains perhaps 10 to 15 GFLOPS in float32 (an estimate), so **about 5 minutes a frame, against 21 ms**, roughly 10,000 times slower. At a quarter of the image size and the window cut to a few frames it is still tens of seconds a frame.
4. **Quantising does not change the answer:** 8-bit weights (1.2 GB) would fit in memory, but not the speed or the missing CUDA path.

## What would work instead (inference)

- **A PC with an NVIDIA GPU, offline** on recorded video or simulation frames: the community reports say 8 GB of GPU memory is workable at a few frames a second. The owner's PC has an RTX 5060 Ti with 16 GB (see [[references/drone-lingbot-map-models-ports-and-local-testing]] for what a test would take). It cannot be the drone's online path under the build's one-Pi rule.
- **Small purpose-built networks on the Pi** for depth or obstacles: [[references/drone-monocular-depth-networks-on-small-hardware]].
- **A light visual-inertial system** for position: [[references/drone-slam-on-the-pi4-how-and-how-reliably]].
- v1's README also lists "Map2SLAM", a real-time SLAM built on LingBot-Map; not checked here.

## Could it be used on a drone at all? (inference, 2026-12-10)

Three ways, judged against the measured runs (findings 103 and 104: 6 FPS steady and 10.3 GB peak on the RTX 5060 Ti):

1. **Onboard a bigger computer, such as a Jetson:** memory, not just speed, is the problem.
   - Orin Nano (8 GB shared) is too small for the 10 GB peak.
   - Orin NX (16 GB shared with the system) would be very tight.
   - AGX Orin (32 or 64 GB) fits the memory. Its speed would be **an estimate of roughly 1 FPS**, unmeasured, and FlashInfer's support for that chip was not checked.
   - Its weight and power (tens of watts) need a larger airframe than a 250 mm quad, and the build is one Pi.
2. **On a ground PC from streamed video:**
   - The drone sends video over a link and the PC runs the model. The PC would give about 6 poses a second plus the link delay.
   - PX4 wants position at 30 to 50 Hz, and the scale is arbitrary, so this cannot steer the flight.
   - At most it would feed a slow map or a display.
   - Any link loss leaves the drone on its own estimate.
3. **After the flight, on the PC: the realistic use.**
   - Record the camera video and reconstruct the course (a 3D point cloud and the camera's path) afterwards.
   - Uses: check a flight, see what the follow saw, or build a rough model of the lawn or the trees to copy into Gazebo.
   - This is exactly what the local tests did with the example videos.

## Not found

A stated minimum GPU or memory in either README; a CPU or ARM build; v2 training compute (the v2 text I read gives none); the v1 checkpoints' exact parameter count.

## History

- 2026-12-10: page made on the owner's questions about requirements, memory, size and Pi fit.
