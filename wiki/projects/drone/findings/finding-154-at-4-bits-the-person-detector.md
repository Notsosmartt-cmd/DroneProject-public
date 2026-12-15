---
title: >-
  Finding 154: At 4 bits the person detector falls apart without retraining
category: projects
tags: [drone, finding, audit]
node: finding
id: 154
number: 154
status: recorded
sources:
  - "conversation"
created: 2026-12-12T15:32:38Z
updated: 2026-12-12T15:32:38Z
summary: >-
  At 4 bits the person detector falls apart without retraining
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-12
---

# Finding 154: At 4 bits the person detector falls apart without retraining

*2026-12-12 10:27, `tools/imx500/weight_bits.py`: stock YOLO11n with its weights rounded per channel, nothing retrained, everything else in float; video test set 2 (the close follow, test only), upright, 624 frames, the camera's way (squeezed to 640). Problem D11.*

## What was found

| Weights | wearer found (score 0.1) | (0.25) | (0.5) |
|---|---|---|---|
| float | 99.7% | 99.5% | 98.7% |
| **8 bit** | 99.7% | 99.5% | 98.9% |
| 6 bit | 99.7% | 99.2% | 97.3% |
| 4 bit, first and last layers 8 | 77.1% | 37.2% | 3.0% |
| 4 bit throughout | 45.8% | 11.9% | 0.0% |
| 3 or 2 bit, first and last layers 8 | 0% | 0% | 0% |

- **A floor, not a forecast:** a real 4-bit model is retrained with the rounding in it, or keeps the sensitive layers at 8. Published figures found (2026-12-12) are for other models: YOLOv5 at 4 bits loses 3.8 points on a small benchmark, 1.7 with that paper's method (arXiv 2511.05898). Nothing for YOLO11n, and nothing for 4 bits on this camera.
- **There is little to gain here:** the 8-bit model fits (7.17 of 8 MB), and no source says the chip is faster at 4 bits. It would matter for a larger model.
- Weights only: the camera also rounds the values between layers to 8 bits, which cost 1-4 points in most rows of the earlier test (`docs/SIM_SETUP.md`).

## Record

- `tools/audit/results/2026-12-12/weight_bits.json`.

## Leads to

[[projects/drone/problems/D11-the-cameras-own-detector-sees-people-sideways|D11]]: stay at 8 bits.
