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
updated: 2026-12-04T00:00:00Z
summary: >-
  Every number measured on the owner's Raspberry Pi 4 on 2026-12-04: the power-supply test that found the first supply sagging, the YOLO11n and YOLOv8n NCNN benchmark at 320 and 416 px on the window video (gate passed), a rough detection check against hand labels, and a 20-minute heat soak with no throttling.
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

## What these numbers do not cover
- The full loop: camera capture, tracker, shirt classifier and MAVLink on top of the detector.
- Temperatures inside the airframe, in sun, or with the Pi in an enclosure.
- The real camera's frame size and image path (no camera fitted yet).
- Power from the drone's PM02 V3 module instead of a wall adapter.

## Related
- [[references/drone-simulation-and-pi-setup]]: how the Pi is set up and reached, and the power-supply finding.
- [[references/drone-onboard-ai-and-companion-computers]]: published Pi 4 and Pi 5 detector speeds to compare with.
- [[projects/drone/drone-project-overview]]
