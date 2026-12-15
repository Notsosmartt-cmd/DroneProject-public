---
title: >-
  Finding 155: Turning the detector's filters gives a sideways detector without training
category: projects
tags: [drone, finding, audit]
node: finding
id: 155
number: 155
status: recorded
sources:
  - "conversation"
created: 2026-12-12T16:17:32Z
updated: 2026-12-12T16:17:32Z
summary: >-
  Turning the detector's filters gives a sideways detector without training
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-12
---

# Finding 155: Turning the detector's filters gives a sideways detector without training

*2026-12-12 11:14, after the owner asked whether the camera's frames could be turned and fed back into its chip (they cannot: the chip takes its picture from the sensor only). `tools/imx500/turn_model.py`. Problem D11.*

## What was found

A convolution of a turned picture with a turned filter is the turned result of the upright one. So YOLO11n with every filter turned 90 degrees clockwise sees the mounted camera's sideways picture as the stock model sees an upright one. Two more things have to turn with it: the padding of the step-2 layers (one side only) and the order of the four box distances. Nothing is trained and nothing is added to the network.

The close-follow clips (video test set 2, test only, 624 frames), each picture cut to the mounted camera's tall shape round the wearer and squeezed to 640 as the camera does; full precision:

| Detector, picture | wearer found (score 0.25) | from behind at 2.5 m | walking away to 9 m | false boxes per 100 |
|---|---|---|---|---|
| stock, upright | 99.8% | 100% | 99% | 5.9 |
| stock, sideways | 75.8% | 96% | 41% | 4.0 |
| **turned, sideways** | **99.8%** | **100%** | **99%** | **5.9** |

- On a random picture the two models' scores agree to 0.00001: it is the same detector, turned.
- The stock model's sideways figures here are better than in [[projects/drone/findings/finding-135-a-person-seen-sideways-is-found|finding 135]] (58% at 2.5-6 m): there the wide picture was turned whole, here it is cut to the tall shape first, which leaves the wearer larger and less stretched.
- **So the sideways mount needs no training for the detector.** Any later detector trained on upright pictures can be turned the same way.

## Not shown yet

The 8-bit conversion for the chip (running), its speed there, and the real camera with the owner in front of it.

## Record

- `tools/imx500/turn_model.py`; the model `sources/downloads/yolo/yolo11n_turned.pt` (git-ignored; made in seconds).

## Leads to

[[projects/drone/problems/D11-the-cameras-own-detector-sees-people-sideways|D11]]: a fourth option, better than the three on the page.
