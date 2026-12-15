---
title: >-
  Finding 141: Reusable flight evidence timeline and vision comparison
category: projects
tags: [drone, finding, audit]
node: finding
id: 141
number: 141
status: recorded
sources:
  - "conversation"
created: 2026-12-12T03:21:31Z
updated: 2026-12-12T03:21:31Z
summary: >-
  Reusable flight evidence timeline and vision comparison
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-12
---

# Finding 141: Reusable flight evidence timeline and vision comparison

## What was found

A reusable, local video/ULog workflow now lives in `tools/flight_evidence/`. It imports the OpenClawStreamClipper motion detector from the configured local checkout and adapts its evidence-timeline and event-centered-frame ideas. The review is read-only: it does not connect to the Pixhawk or change settings. Input paths and SHA-256 are recorded. Outputs are `review.json`, `events.csv`, a timeline plot, extracted mono audio, and timestamp-labeled frame sheets. FFmpeg, ffprobe, OpenCV, NumPy, SciPy, Matplotlib, pyulog and the clipper checkout are required; a local `.venv` was prepared. Full setup and commands: `tools/flight_evidence/README.md`.

No video/log alignment is assumed by default. With an analyst-supplied `--offset`, the sign convention is video seconds = log-relative seconds + offset. Offset uncertainty controls nine sensitivity samples, not a probability. The optional `--qav250-corners` model must be enabled explicitly and is applicable only when the designated front, motor map and body attitude match the documented drone. It ranks idealized equal-arm rotor-center heights over a level floor; it does not detect blade contact, RPM, thrust or motor failure. Internal motor commands on the timeline are masked after kill/disarm if armed data are available. Motion peaks are review proposals, not impact diagnoses. ^[inferred]

The first flight was rerun into `data/first-flight-review/reusable-review-v2/` with candidate offset +7.7 s and sensitivity ±0.3 s. Seven original-video motion candidates include 19–21, 33.666, 40.096 and 41.148 s. At video 33.7 s the matched log shows roll/pitch about -27.2/-5.0°, commands approximately 0/1.00/0.19/0.48 and M3 lowest in 9/9 assumed offsets. At 40.3 s the angles are -30.4/-5.8°, commands 0/1.00/0.06/0.34, and the wider ±0.3 s sweep yields M3 in 8/9 and M2 in 1/9. These are sensitivity counts, not statistical confidence or physical contact. An unaligned test verified log events receive no video timestamps when the offset is omitted.

## Qwen and Gemma comparison

The local model `qwen/qwen4-35b-a3b` was run on 12 widely spaced frames covering the clip in three groups, and on the same five source timestamps/crop at 33 and 40 seconds previously given to `google/gemma-4-e4b`. The Qwen frames were 480×480 rather than Gemma's 900×900 because a 4,096-token model context left no output room at the larger size. This is a matched-event comparison, not an equal-resolution benchmark or continuous video input. Qwen completed with reasoning disabled and 1,200 max output tokens. Its 33-second description identified an image-left lean and recovery more distinctly than Gemma; both noted individual propeller detail could not be resolved. Qwen also asserted that particular arms bore weight on the carpet and gave conflicting left-side elevation/contact descriptions in the 40-second sequence. The image evidence does not establish those contact claims. The overview asserted stationary propellers in individual stills despite also admitting temporal aliasing; this is not a valid RPM observation. Gemma had previously asserted constant contact and suggested unverified dust. Both models are fallible narrative aids, not sensors, and neither identifies a confirmed contacting motor. ^[inferred]

The first Qwen attempts failed to load with the locally selected Prism runtime. A temporary switch to the already-installed standard CUDA runtime allowed the model to load; the original runtime selection was restored. The owner subsequently reloaded Qwen and it was left available. Five 900×900 images nearly filled its 4,096-token context; 480×480 images with `reasoning_effort=none` produced complete responses. `tools/flight_evidence/vision.py` supports this local-only image-model workflow. The Qwen/Gemma prompts and outputs are in the review data; no CLAP/PANNs sound model was run in this test.

## Record

- First-flight reproducible output: `data/first-flight-review/reusable-review-v2/review.json`, `events.csv`, `timeline.png`, `frames/`, `qwen-33.json`.
- Unaligned check: `data/first-flight-review/reusable-review-unaligned/review.json`.
- Matched-window responses: `data/first-flight-review/video-review/clipper-qwen35b-vlm-33s.json`, `clipper-qwen35b-vlm-40s.json`, `clipper-local-vlm-33s.json`, `clipper-local-vlm-40s.json`; overview responses `clipper-qwen35b-overview-{opening,middle,ending}.json`; scripts `qwen35b_compare.py`, `qwen35b_overview.py`.
- Code and agent instructions: `tools/flight_evidence/review.py`, `vision.py`, `README.md`, `requirements.txt`; OpenClawStreamClipper's MIT license remains in its checkout. The workflow imports rather than vendors the clipper motion module.

## Leads to

[[projects/drone/findings/finding-126-first-flight-motor-commands-and-yaw|Finding 126]] describes the original alignment and corner inference. [[projects/drone/problems/H10-first-manual-flight-tipped-and-did-not|H10]] tracks the unresolved flight problem.
