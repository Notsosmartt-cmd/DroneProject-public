---
title: >-
  Pi 4 bench metrics: power, detector speed and heat soak (measured 2026-12-04)
category: references
tags: [drone, raspberry-pi, benchmark, ncnn, yolo, power, thermal]
sources:
  - "local: sources/downloads/pi_bench_2026-12-04/ (per-frame CSVs, sensor CSVs, summaries, heat soak CSV; not in git)"
  - "local: tools/pi_bench/ (bench_detector.py, run_bench.sh, score_bench.py, heat_soak.sh, pi_power_watch.sh)"
  - "local: docs/SIM_SETUP.md (Phase 7)"
created: 2026-12-04T00:00:00Z
updated: 2026-12-05T00:00:00Z
summary: >-
  Every number measured on the owner's Raspberry Pi 4 on 2026-12-04: the power-supply test that found the first supply sagging, the YOLO11n and YOLOv8n NCNN benchmark at 320 and 416 px on the window video (gate passed), a rough detection check against hand labels, a 20-minute heat soak with no throttling, the CPU's instruction features, the oyster YOLO11n full precision vs ternary comparison (same speed), and INT8 versions of both detectors (1.15-1.21x faster; with KL calibration the oyster model needs a float head and the person model loses detections; with ACIQ calibration the person model's INT8 matches float).
provenance:
  extracted: 0.9
  inferred: 0.05
  ambiguous: 0.05
base_confidence: 0.85
lifecycle: draft
lifecycle_changed: 2026-12-04
---

# Pi 4 bench metrics (measured 2026-12-04)

All figures below were measured on the owner's Pi on 2026-12-04. How the Pi is reached and set up is in [[references/drone-simulation-and-pi-setup]]; commands are in `docs/SIM_SETUP.md` (Phase 7).

## Test setup
| Item | Value |
|---|---|
| Board | Raspberry Pi 4 Model B Rev 1.2, 4 GB (3.7 GB usable) |
| OS | Raspberry Pi OS Lite 64-bit (Debian 12 bookworm), kernel 6.12.119+rpt-rpi-v8 |
| Software | Python 3.11.2, torch 2.15.0 (CPU), ultralytics 8.4.227, ncnn 1.0.20261020, OpenCV 5.1.0 (headless), stress-ng 0.15.06 |
| Power (results) | Apple 20 W USB-C adapter |
| Cooling | Not recorded yet (owner to confirm) |
| Display | Headless for the timed runs (HDMI unplugged) |
| Link | Direct Ethernet to the PC, 1 Gbps |

## Power supply test
60 s of stress-ng on all four cores (`matrixprod`), flags and ARM clock read every 1-2 s.

| Supply | Under-voltage | ARM clock under load | Temperature | Flags |
|---|---|---|---|---|
| Black 5.1 V USB-C supply with inline on/off switch | Yes, within 2 s; 12 warnings that boot (installs, benchmark start, test) | 600 MHz | 47.7 °C at the end | `0x50005` during load (under-voltage and throttling now) |
| Apple 20 W USB-C adapter | None | 1,500 MHz in 61 of 61 samples | 36.0 → 49.1 °C | `0x0` before and after |

- The sag was electrical, not heat: under 50 °C throughout.
- Only the supply with its switch was tested; the switch and the supply were not tested apart.

## Detector benchmark
- **Video:** the person stretch of the 2026-12-03 window video v2416, scaled to 720 x 1280 (portrait), 30 fps. Same frames for every run.
- **Method:** 50 warm-up frames, then 1,000 frames handled one at a time (read, then detect). People only, confidence 0.25, NCNN with 4 threads, model exported on the Pi with ultralytics at the given input size. Detect time = preprocess + inference + postprocess. Temperature, ARM clock and throttle flags read once a second.

### Speed
| Model | Input | FPS (detect) | FPS (with video read) | Median | p95 | Max |
|---|---|---|---|---|---|---|
| YOLO11n | 320 | **9.18** | 8.85 | **106.9 ms** | **120.8 ms** | 180.0 ms |
| YOLO11n | 416 | 5.66 | 5.54 | 174.3 ms | 186.9 ms | 271.8 ms |
| YOLOv8n | 320 | 8.58 | 8.31 | 114.7 ms | 127.2 ms | 177.8 ms |
| YOLOv8n | 416 | 5.45 | 5.34 | 180.7 ms | 196.8 ms | 262.4 ms |

### Where the time goes (medians)
| Model | Input | Preprocess | Inference | Postprocess | Video read |
|---|---|---|---|---|---|
| YOLO11n | 320 | 5.2 ms | 96.4 ms | 2.2 ms | 3.5 ms |
| YOLO11n | 416 | 8.0 ms | 160.9 ms | 2.3 ms | 3.5 ms |
| YOLOv8n | 320 | 5.2 ms | 104.2 ms | 1.7 ms | 3.5 ms |
| YOLOv8n | 416 | 8.0 ms | 167.6 ms | 2.2 ms | 3.5 ms |

### Temperature and clock during the runs
| Model | Input | Run length | Temp at start | Peak temp | Lowest ARM clock | Throttle flags |
|---|---|---|---|---|---|---|
| YOLO11n | 320 | 125 s | 42.8 °C | 53.0 °C | 1,500 MHz | `0x0` |
| YOLO11n | 416 | 193 s | 47.7 °C | 54.5 °C | 1,500 MHz | `0x0` |
| YOLOv8n | 320 | 130 s | 49.6 °C | 54.5 °C | 1,500 MHz | `0x0` |
| YOLOv8n | 416 | 201 s | 48.2 °C | 55.0 °C | 1,500 MHz | `0x0` |

### Gate (from `docs/SIM_PLAN.md`, phase 7)
| Requirement at 320 px | YOLO11n | YOLOv8n |
|---|---|---|
| At least 5 FPS | 9.18: pass | 8.58: pass |
| Median at most 250 ms | 106.9 ms: pass | 114.7 ms: pass |
| p95 at most 400 ms | 120.8 ms: pass | 127.2 ms: pass |

Both pass at 416 px as well. Under the plan a pass points to Camera Module 3 rather than the AI Camera.

### Rough detection check
Benchmark frames matched to the hand-reviewed labels of the same video (one label every 0.5 s; the labels came from the stock detector at 1280 px, reviewed by eye).

| Model | Input | Frames with any person box (of 1,000) | Wearer found, labelled in view | Found where 1280 px missed | Boxes with nobody in view |
|---|---|---|---|---|---|
| YOLO11n | 320 | 383 | 26 of 31 (84%) | 1 of 3 | 0 of 32 |
| YOLO11n | 416 | 404 | 23 of 31 (74%) | 2 of 3 | 0 of 32 |
| YOLOv8n | 320 | 254 | 17 of 31 (55%) | 1 of 3 | 0 of 32 |
| YOLOv8n | 416 | 333 | 21 of 31 (68%) | 1 of 3 | 0 of 32 |

- 31 labelled frames is too few to choose between the models or sizes with confidence. The 320 vs 416 order for YOLO11n may be noise.
- Nobody else is in this footage, so wrong boxes on other people are not measured.

## Heat soak
`heat_soak.sh 20 5`: 30 s idle, 20 minutes of stress-ng on all four cores (`matrixprod`), 5 minutes of cool-down, a reading every 5 s (238 samples under load). Started after a 5-minute rest following the benchmark.

| Time | Temperature | ARM clock |
|---|---|---|
| Idle | 36.0-37.0 °C | 600-700 MHz (idle) |
| Load 1 min | 52.1 °C | 1,500 MHz |
| Load 2 min | 56.0 °C | 1,500 MHz |
| Load 5 min | 56.9 °C | 1,500 MHz |
| Load 10 min | 56.9 °C | 1,500 MHz |
| Load 15 min | 56.9 °C | 1,500 MHz |
| Load 20 min | 56.4 °C | 1,500 MHz |
| Peak | 58.9 °C at 12.6 min | 1,500 MHz |
| Cool 1 min | 42.8 °C | idle |
| Cool 2 min | 39.9 °C | idle |
| Cool 5 min | 37.4 °C | idle |

- The temperature levelled off at 56-59 °C from minute 2. The Pi starts limiting at about 80 °C.
- Under load the clock held 1,500 MHz in every sample after load started (the one lower reading was the first sample, before the load ramped). Throttle flags stayed `0x0` for the whole soak.

## CPU facts read from the board (2026-12-04)
- `lscpu` and `/proc/cpuinfo`: Cortex-A72 (part 0xd08, r0p3), 4 cores, 600-1,500 MHz. Feature flags `fp asimd evtstrm crc32 cpuid` only: 128-bit NEON, but **no `asimddp`** (no SDOT/UDOT 8-bit dot product), no FP16 arithmetic (`asimdhp`), no `i8mm`.
- Caches: 32 KB L1 data and 48 KB L1 instruction per core, 1 MB shared L2.
- This board (Rev 1.2) runs at 1.5 GHz; Raspberry Pi says newer Pi 4 boards default to 1.8 GHz.

## Oyster YOLO11n: full precision vs ternary (2026-12-04)
- **Models** (from the oyster repo, `ModelResearch/YoloTesting/oysterTrainedModels/`): `yolo11nMergedData960/weights/best.pt` (full precision) and `yolo11nTernaryAAbsmean/weights/best_baked.pt` (ternary QAT, baked). Checked on the PC after BN fusing: the ternary one has 62 of 88 conv layers with at most 3 values per output channel, 83.4% of the 2.57M conv weights, 38.3% of those zero; the full-precision one has none.
- **Method:** both exported to NCNN on the Pi at 320, 640 and 960 px (trained at 960), all three classes, confidence 0.25, 300 oyster test images (416 x 416, from `MergedData/test`) after 20 warm-up, one at a time, 4 threads. Same script as the person benchmark (`tools/pi_bench/run_oyster_ternary.sh`). Flags `0x0` throughout, 1,500 MHz, peak 56.4 °C.

| Model | Input | FPS | Median | p95 | Inference | CPU busy | CPU time per image | Peak memory | NCNN weights file | Images with a box | Boxes |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Full precision | 320 | 10.04 | 97.2 ms | 108.5 ms | 90.1 ms | 3.54 of 4 cores | 365 ms | 413 MB | 10.36 MB | 279/300 | 2,034 |
| Ternary | 320 | 10.01 | 97.5 ms | 109.6 ms | 90.5 ms | 3.54 of 4 cores | 366 ms | 413 MB | 10.36 MB | 215/300 | 764 |
| Full precision | 640 | 2.69 | 368.9 ms | 385.2 ms | 356.6 ms | 3.54 of 4 cores | 1,327 ms | 491 MB | 10.43 MB | 293/300 | 2,765 |
| Ternary | 640 | 2.69 | 370.5 ms | 385.5 ms | 357.6 ms | 3.54 of 4 cores | 1,330 ms | 493 MB | 10.43 MB | 263/300 | 1,749 |
| Full precision | 960 | 1.19 | 835.8 ms | 860.0 ms | 806.8 ms | 3.51 of 4 cores | 2,959 ms | 630 MB | 10.56 MB | 293/300 | 2,840 |
| Ternary | 960 | 1.18 | 845.9 ms | 866.0 ms | 816.8 ms | 3.51 of 4 cores | 2,994 ms | 630 MB | 10.56 MB | 274/300 | 1,853 |

- **Speed, CPU, memory and file size are the same** for both models at every size: NCNN stores and multiplies the ternary weights as ordinary 32-bit floats. The ternary model only finds fewer oysters, as its lower test recall (0.35 against 0.49 at 960 px, from the oyster repo's evaluation) predicts.
- **The detector alone keeps about 3.5 of the 4 cores busy** at any input size. Anything else on the Pi (tracker, classifier, MAVLink, logging) competes with it.
- Peak memory includes Python, PyTorch and Ultralytics; NCNN alone would use less.

## INT8 on the Pi 4 (2026-12-04)
- **How the models were made:** ncnn's `ncnn2table` (KL calibration) and `ncnn2int8`, built from ncnn's current source (commit b764ebb) in WSL; scripts `tools/pi_bench/build_ncnn_tools.sh`, `prep_calib.py` and `quantize_ncnn_int8.sh`. Calibration on 200 letterboxed images that are not in any test set: oyster training images for the oyster models, frames of the other window video (v2415) for the person model.
- **Two INT8 versions of each model:** "INT8" quantizes every conv layer; "INT8, float head" leaves the detection head (the last 25 conv layers: 3 scales x 8 convs plus the DFL decoder) in float.
- **Method:** same as above (person clip 1,000 frames, oyster 300 test images, 4 threads); oyster accuracy by Ultralytics validation on the same 300 labelled test images, through the NCNN models on the Pi. Flags `0x0`, 1,500 MHz throughout.

### Speed and size
| Model | Input | Float FPS (median) | INT8 FPS (median) | INT8, float head FPS (median) | Weights file: float / INT8 / INT8 float head |
|---|---|---|---|---|---|
| Person YOLO11n | 320 | 9.11 (106.9 ms) | 10.72 (90.6 ms) | 10.56 (92.6 ms) | 10.5 / 2.7 / 3.2 MB |
| Person YOLO11n | 416 | 5.65 (173.6 ms) | 6.50 (151.1 ms) | 6.50 (150.5 ms) | 10.5 / 2.7 / 3.2 MB |
| Oyster YOLO11n, full precision | 320 | 10.07 (97.1 ms) | 12.12 (81.0 ms) | 11.77 (82.8 ms) | 10.4 / 2.7 / 3.1 MB |
| Oyster YOLO11n, full precision | 640 | 2.70 (367.5 ms) | 3.15 (314.8 ms) | 3.16 (313.6 ms) | 10.4 / 2.7 / 3.2 MB |
| Oyster YOLO11n, ternary | 320 | 10.05 (97.5 ms) | 12.14 (80.5 ms) | 11.74 (83.0 ms) | 10.4 / 2.7 / 3.1 MB |
| Oyster YOLO11n, ternary | 640 | 2.67 (372.1 ms) | 3.15 (313.8 ms) | 3.16 (314.9 ms) | 10.4 / 2.7 / 3.2 MB |

- INT8 is **1.15-1.21x faster** than float here, inside the 1.1-1.8x range of ncnn's own Pi 4 benchmark. CPU use stays at about 3.5 of 4 cores; CPU time per frame drops by the same 15-17%.
- The ternary model gains exactly what the full-precision one gains: INT8 treats its weights as ordinary 8-bit numbers.

### Accuracy
Oyster, 300 labelled test images (the oyster repo's own test split at 960 px gave other figures; these are for the Pi models at the sizes shown):

| Model | Input | Float mAP50 / mAP50-95 | INT8 | INT8, float head |
|---|---|---|---|---|
| Full precision | 320 | 0.479 / 0.300 | 0.384 / 0.152 | **0.473 / 0.290** |
| Full precision | 640 | 0.751 / 0.576 | 0.650 / 0.254 | **0.747 / 0.564** |
| Ternary | 320 | 0.284 / 0.147 | 0.179 / 0.063 | 0.255 / 0.121 |
| Ternary | 640 | 0.517 / 0.303 | 0.328 / 0.127 | 0.471 / 0.260 |

Person, wearer found in the 31 hand-labelled frames of the benchmark clip:

| Input | Float | INT8 | INT8, float head |
|---|---|---|---|
| 320 | 26 (84%) | 14 (45%) | 16 (52%) |
| 416 | 23 (74%) | 17 (55%) | 17 (55%) |

- **Quantizing the head is what breaks the oyster boxes:** with every layer INT8, mAP50-95 halves (0.576 to 0.254 at 640 px), mostly box placement; keeping the head in float brings it back to within 0.012 at the same speed.
- **The person model still loses detections with a float head** (16 of 31 against 26). Fixed on 2026-12-05 by ACIQ calibration instead of KL: see the next section. The oyster models above used KL; ACIQ is untested on them.
- No run boxed anything in the 32 labelled empty frames.

## Person INT8: calibration fixed (2026-12-05)
- **Test set:** every labelled frame of the benchmark video v2416 (`tools/pi_bench/make_person_testset.py`), scaled to 720 x 1280: 173 frames with the wearer's reviewed box, 7 with the wearer in view but no box, 79 with nobody in view. Scored on the Pi by `score_person_testset.py`: "found" = a person box overlapping the labelled box by IoU 0.5 or more.
- **Calibration variants** (all 200-600 images, none from v2416): v2415 frames (the first INT8 models); "mixed" = those plus 400 rendered training scenes (v1 pool, parts 0-2, read only); "renders" = the 400 renders alone. Methods: ncnn2table KL (default) or ACIQ. "Float head" and "float first layer" as above.

| Model at 320 px | Found (of 173), conf 0.25 | Found, conf 0.15 | Boxes on empty frames (of 79) |
|---|---|---|---|
| Float | 90 (52.0%) | 110 (63.6%) | 0 |
| INT8, v2415 KL (first try) | 51 (29.5%) | 75 | 0 |
| INT8 float head, v2415 KL | 70 (40.5%) | 85 | 0 |
| INT8, mixed KL | 54 (31.2%) | 74 | 0 |
| INT8 float head, mixed KL | 71 (41.0%) | 85 | 0 |
| INT8, renders KL | 79 (45.7%) | 92 | 0 |
| **INT8, mixed ACIQ** | **88 (50.9%)** | **106 (61.3%)** | 0 |
| INT8 float head, mixed ACIQ | 84 (48.6%) | 107 | 0 |

| Model at 416 px | Found (of 173), conf 0.25 | Found, conf 0.15 | Boxes on empty frames (of 79) |
|---|---|---|---|
| Float | 102 (59.0%) | 110 (63.6%) | 0 |
| INT8, v2415 KL (first try) | 70 (40.5%) | 89 | 0 |
| INT8 float head, mixed KL | 82 (47.4%) | 102 | 0 |
| INT8 float head and first layer, mixed KL | 90 (52.0%) | 110 | 0 |
| INT8 float head, renders KL | 85 (49.1%) | 108 | 0 |
| **INT8, mixed ACIQ** | **105 (60.7%)** | **113 (65.3%)** | 0 |
| INT8 float head, mixed ACIQ | 106 (61.3%) | 115 (66.5%) | 0 |

- **The calibration method was the problem, not the images.** KL picks clipping limits that cut off the strong activations a small, distant person produces; ACIQ keeps them. With ACIQ the plain INT8 model matches float (88 vs 90 at 320 px, 105 vs 102 at 416 px), with no need for a float head. More varied images helped KL somewhat (renders alone: 79) but not enough.
- **Speed of the ACIQ INT8 models** (1,000 frames of the clip, measured): 320 px 10.69 FPS, median 90.8 ms, p95 108.5 ms; 416 px 6.47 FPS, median 151.0 ms, p95 168.1 ms. Same as the KL INT8 models; flags `0x0`.
- **Confidence 0.15 instead of 0.25** finds the wearer in 11-23 more frames with no boxes on the 79 empty frames. Nobody else is in this footage, so boxes on other people at the lower threshold are not measured.
- The wearer is small in this footage (shot from a window): even float YOLO11n at 416 px finds only 59% at IoU 0.5. A drone camera a few metres from the person will see a larger figure.

## Recording video in flight: what encoding costs (2026-12-05)
Measured with `tools/pi_bench/encode_cost.sh` and `detect_while_encoding.sh`: raw frames decoded beforehand from the recorded Gazebo hover video into memory (`/dev/shm`), fed at 30 frames a second, output thrown away (card writes not included). No camera was fitted, so frames reach the encoder through the CPU; with the camera they go from its processor to the encoder without that copy, so these are upper bounds for the hardware path.

| Recording 30 fps | Encoder process (share of one core) | Whole Pi (4 cores) | Kept 30 fps |
|---|---|---|---|
| Hardware H.264 (`h264_v4l2m2m`), 1280 x 960 | 11% | 3.1% | yes |
| Hardware H.264, 1920 x 1080 | 17% | 4.6% | yes |
| Software x264, fastest preset, 1280 x 960 | 90% | 22% | yes |
| Software x264, fastest preset, 1920 x 1080 | 150% | 37% | yes |

The node's vision pipeline (`vision_replay`, INT8 ACIQ YOLO11n at 320 px, colour identity) on a 600-frame clip, with 1080p30 recording beside it:

| Detector threads | Alone | With hardware H.264 | With software x264 |
|---|---|---|---|
| 4 (two runs) | 9.70 / 9.83 FPS | 6.30 / 6.69 FPS | 4.37 / 4.40 FPS |
| 3 | 9.35 FPS | 7.09 FPS | 4.56 FPS |

- Software encoding beside the detector is out: it falls under the 5 FPS gate.
- Hardware encoding costs little CPU on its own, yet still cost the detector 24-35% in this test, and leaving it a core (3 detector threads) only partly helped. The likely cause is memory traffic: here the CPU streams about 93 MB of raw 1080p a second into the encoder, crowding the detector's data out of the 1 MB shared cache. The camera's own path avoids that copy, so the real cost should be smaller; to be measured with the camera, and at the recording size actually needed (1280 x 960 or smaller moves less data).
- Throttle flags 0x0 throughout, 53 °C at the end.

### The recording setting chosen: H.264, 1280 x 960, 30 fps, 4 Mbit/s (2026-12-09)
Same script (`detect_while_encoding.sh`, now with `REC_SIZE`, `REC_RATE`, `REC_DIR` and `RUNS` options), source `p6_check.avi` (Gazebo, 600 frames), 4 detector threads, hardware encoder `h264_v4l2m2m` asked for 4 Mbit/s:

| Run | Detector | Median / p95 detect time |
|---|---|---|
| Alone | 9.79 FPS | 100.5 / 108.5 ms |
| Recording, output thrown away | 7.76 FPS | 128.3 / 137.8 ms |
| Recording written to the SD card | 7.78 / 7.73 FPS (two runs) | 128.0-128.7 / 137.4-138.5 ms |

- Cost to the detector: 21% (9.79 to 7.7-7.8 FPS), against 24-35% for 1080p. Still above the 5 FPS gate. Writing to the card costs nothing extra.
- The encoder kept 30 fps (2,401 frames in 80 s). It came in under the 4 Mbit/s asked for: 2.49 Mbit/s, 24.9 MB in 80 s, about 1.1 GB an hour, on this plain simulated scene. Real footage with grass and trees will use more of the 4 Mbit/s (up to about 1.8 GB an hour; estimate). With 21 GB free on the card that is at least 10 hours.
- Written as MPEG-TS: an MP4 from this encoder had no usable stream headers and would not play. MPEG-TS carries them in the stream, and a file cut off by a power loss still plays up to the cut. The recording decoded with no errors; a frame looked the same as the source by eye.
- 45-47 °C, throttle flags 0x0.
- Still an upper bound: frames reach the encoder through the CPU here. With the AI Camera they go from the camera's processor to the encoder directly, so the real cost should be smaller. To be measured once the camera is fitted.

### How much of the Pi the detector takes (2026-12-09)
`vision_replay` alone (INT8 ACIQ YOLO11n at 320 px, 4 threads, colour identity, 600 Gazebo frames from `/dev/shm`), CPU read from `/proc` over the run: 64.1 s, the Pi 72% busy (2.88 of 4 cores), the process itself 2.76 cores, peak memory 111 MB. The figure includes decoding the test video, which a camera feed would not need. Everything in all the tests above runs the detector on the Pi's CPU; none used the AI Camera's on-sensor inference.

## What these numbers do not cover
- The full loop: camera capture, tracker, shirt classifier and MAVLink on top of the detector. (The tracker, colour check and lock were measured since: 0.16 ms a frame in C++; see `docs/SIM_SETUP.md`, phase 6.)
- Temperatures inside the airframe, in sun, or with the Pi in an enclosure.
- The real camera's frame size and image path (no camera fitted yet).
- Power from the drone's PM02 V3 module instead of a wall adapter.

## Related
- [[references/drone-simulation-and-pi-setup]]: how the Pi is set up and reached, and the power-supply finding.
- [[references/drone-onboard-ai-and-companion-computers]]: published Pi 4 and Pi 5 detector speeds to compare with.
- [[projects/drone/drone-project-overview]]
