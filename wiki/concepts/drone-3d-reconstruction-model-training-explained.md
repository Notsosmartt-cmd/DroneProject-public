---
title: >-
  How a feed-forward streaming 3D reconstruction model (LingBot-Map) is trained: encoder, two stages, losses, data and compute
category: concepts
tags: [drone, lingbot-map, 3d-reconstruction, training, explainer, vggt, streaming]
sources:
  - conversation:2026-12-10
  - https://arxiv.org/abs/2604.14141
  - https://arxiv.org/abs/2611.36099
  - https://github.com/Robbyant/lingbot-map
  - https://github.com/Robbyant/lingbot-map-v2
created: 2026-12-10T00:00:00Z
updated: 2026-12-10T00:00:00Z
summary: >-
  A plain account of training a model that turns video frames into camera poses and depth in one forward pass: start from a pretrained image encoder, train offline on short multi-view clips with depth and pose losses, then switch to causal attention and grow the sequence length. LingBot-Map's first stage took about two weeks on 64 GPUs (about 21,500 GPU hours), its second about one week.
provenance:
  extracted: 0.7
  inferred: 0.25
  ambiguous: 0.05
base_confidence: 0.6
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# How a feed-forward streaming 3D reconstruction model is trained

> From the two LingBot-Map papers (the in-repo PDFs, text pulled out with a crude script; tables and figures not fully read). The first paper (arXiv 2604.14141) gives the compute and schedule; the second (arXiv 2611.36099) says little on compute. Where something is background knowledge or my reasoning, it is marked. The requirements, memory and size are on [[references/drone-lingbot-map-requirements-memory-and-pi-fit]]. Hub: [[projects/drone/drone-project-overview]].

## The idea

Classic methods (SLAM, photogrammetry) solve each scene by optimisation. A **feed-forward** model learns, from a very large number of examples, to map images straight to camera poses and depth in one pass, with no per-scene fitting. It is trained like other large networks: show it a clip with known answers, measure the error, adjust the weights, repeat. The paper compares its streaming cache to a language model's key-value cache: past frames' keys and values are kept, not recomputed.

## The pieces

1. **A pretrained image encoder** (a vision transformer, ViT-L). Version 1 starts from DINOv2-Large; version 2 from the same team's own vision backbone (LingBot-Vision-L), reported to beat DINOv3-L on strict pose thresholds. This gives the network a general understanding of images before any 3D training.
2. **A backbone of 24 alternating blocks:** frame attention (within one image) and cross-frame attention (across images), following VGGT's design (version 1's paper). A camera token per frame goes to a camera head (4 refinement steps in the released config) and the image tokens to a depth head.
3. **Outputs and loss.** Per frame: camera pose, camera intrinsics and a depth map with confidence. Version 1's loss has three parts: depth, absolute pose and relative pose between frames. Version 2's weights are depth 1, absolute pose 5, relative pose 50, with an L1 translation term and an SO(3) rotation-angle term over every consecutive pair, which suppresses step-to-step jitter as well as long drift. **Scale** is ambiguous from images, so each sequence's ground truth and predictions are normalised by a scale computed on the first frames.

## Stage 1: offline multi-view training

- Each training sample is **2 to 24 frames** of one scene, picked from unordered photo collections or short clips, with ground-truth poses and depth. Attention is global (no time order), so both kinds of data can be used.
- AdamW, base learning rate 2e-4, weight decay 0.05, a short warm-up then cosine decay, **160,000 iterations**; heavy colour, blur and scale augmentation, and a trick that applies one colour change to all frames of a scene so the model cannot lean on appearance.
- **About two weeks on 64 GPUs, about 21,500 GPU hours**, with sharded data parallelism, gradient checkpointing and BF16.

## Stage 2: streaming training

- Start from the stage 1 weights and **replace global attention with causal attention** (version 1: "geometric context attention": anchor frames, a window of recent frames, and compact memory of older keyframes). The same projections carry over, so the stage 1 weights transfer directly.
- **A curriculum on length:** the number of training frames grows from 24 to 320, and the local window is drawn at random between 16 and 64 frames. The paper's reasoning: errors in early frames compound along a trajectory, so training on hundreds of frames from the start does not converge.
- Memory is the limit, so frames are spread across **16 GPUs** (context parallelism). Another 160,000 iterations at 5e-5; **about one week on 64 GPUs**.
- Version 2 adds a further "mixed-mode" stage (Muon and AdamW optimisers) that teaches one checkpoint to revise earlier estimates; the checkpoint released on Hugging Face is the streaming base model **without** that stage.

## The data

Version 1 uses 31 dataset entries, version 2 uses 36. They mix photo collections (BlendedMVS, MegaDepth, CO3D), synthetic and game-engine video (TartanAir, Hypersim, Kubric, Matrix-City, an internal game dataset), indoor scans (ScanNet, ScanNet++, Habitat-rendered Matterport and Gibson scenes) and driving and aerial sets (Waymo, KITTI-360, Virtual KITTI, MidAir). Stage 2 favours long continuous trajectories and samples them with a "foldback" sampler: a random start and stride that reverses at the end of a recording, so clips revisit places. Evaluation benchmarks are excluded from training. **My reasoning:** synthetic and game data are heavily used because they give exact depth and poses for free; real sets get theirs from scanners, lidar or structure-from-motion.

## At a glance

| | Stage 1 | Stage 2 |
|---|---|---|
| Frames per sample | 2 to 24 | 24 growing to 320 |
| Attention | global, no order | causal with a window and memory |
| Iterations | 160K | 160K |
| Compute (version 1) | about 2 weeks, 64 GPUs, about 21,500 GPU hours | about 1 week, 64 GPUs |

## What this means for the project (inference)

Training one of these from scratch is a data-centre job, far beyond a hobby budget. The realistic uses are running the released weights on a PC GPU, or, much later, fine-tuning; none of it runs on the Pi ([[references/drone-lingbot-map-requirements-memory-and-pi-fit]]). The same recipe (pretrained encoder, then task training with exact synthetic ground truth) is how the small depth and trunk networks in [[references/drone-monocular-depth-networks-on-small-hardware]] are made, and the sim-to-real drop reported there is the usual price of relying on synthetic data.

## Not found

Version 2's GPU hours or schedule; the released models' exact training data mix (the papers list it, but the released checkpoint's mix was not matched table by table).

## History

- 2026-12-10: page made on the owner's question "how is this kind of model trained".
