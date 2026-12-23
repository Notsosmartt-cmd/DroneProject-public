---
title: >-
  P12: The flight logs hold nothing of the Pi's own load, heat and power, nor the camera chip's timing
category: projects
tags: [drone, problem, records]
node: problem
id: P12
area: records
status: done
track: software
found_in: R044
sources:
  - "conversation"
created: 2026-12-20T21:43:06Z
updated: 2026-12-20T21:43:06Z
summary: >-
  The flight logs hold nothing of the Pi's own load, heat and power, nor the camera chip's timing
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-20
---

# P12: The flight logs hold nothing of the Pi's own load, heat and power, nor the camera chip's timing

## Problem and evidence

Until 2026-12-20 a flight's records held the vision's own times (pictures a second, picture to answer, the shirt check's time) but nothing of the Pi itself: no processor load, no temperature or clock in flight (`/var/log/pi-power.log` only when the throttling flags change), no memory, and none of what the camera chip says of itself (its detector's time, pictures it numbered but never delivered). In the second real follow ([[projects/drone/findings/finding-280-the-second-real-follow-a-feeder|finding 280]]) the pictures a second fell from 13.6 with the wearer alone to 10.9 with three people in view, the shirt check from 46 to 84 ms; whether the processor was the limit could not be shown.

## Fix

**Done 2026-12-20, about 16:45, the owner's word ("Add them"):**

- `node/src/log/system_stats.hpp`: a thread at the lowest priority reads, once a second, `/proc/stat` (all cores and each), `/sys/class/thermal/thermal_zone0/temp`, the clock (`scaling_cur_freq`), `/proc/meminfo`, the under-voltage alarm (`rpi_volt`'s `in0_lcrit_alarm`), and every 2 s `vcgencmd get_throttled` (2 ms).
- The camera (`camera_source.cpp`): `controls::rpi::CnnKpiInfo` per picture (the chip's detector and DSP time, µs) and the gaps in the frames' own numbering; `FrameSource::chip_stats()`, `VisionPipeline::chip_stats()`.
- `run_*_system.csv` beside the run log, a row a second: `t_s, cpu_pct, core0_pct..core3_pct, temp_c, arm_mhz, throttled, under_voltage, hot, mem_avail_mb, chip_dnn_ms, chip_dsp_ms, camera_dropped`.
- The video ([[projects/drone/problems/P11-the-flight-video-shows-words-where-numbers|P11]]): the first line gets `CPU 45%` in white and, only when it happens, `LOW V` or `HOT` in red.
- Off unless `system_log=true`; it is in the drone's `pi-follow.txt`. The fast simulator runs on one thread and does not get it.

## Test and pass mark

On the Pi, 60 s each, the same room, nothing else running: no loss of pictures a second, picture to answer as before.

| Run | Pictures a second | Picture to answer, middle | 95% | Over 20 ms |
|---|---|---|---|---|
| before, first order | 14.00 | 8 ms | 12 | 25 |
| with the log, first order | 14.00 | 8 | 29 | 61 |
| with the log, second order | 14.00 | 8 | 10 | 12 |
| before, second order | 14.00 | 8 | 50 | 97 |
| the new program, log off | 14.00 | 8 | 11 | 0 |

The slow tail moves from run to run with no sign of the log (the slow pictures fall at no steady point of its 2 s turn). Passed. On the bench the program uses about 30 to 67% of the processor in all, one core near 100%; 44 to 48 °C, 1,500 MHz, no flags, 3.4 GB free; the chip's detector 33 to 34 ms a picture, its DSP 33 ms, no pictures dropped.

## History

- 2026-12-20: asked for by the owner; built, tested and loaded the same hour. State `data/known-good-2026-12-20e`, save state `system-log-2026-12-20`.
- Not seen yet: the figures in flight, and with people in view.
