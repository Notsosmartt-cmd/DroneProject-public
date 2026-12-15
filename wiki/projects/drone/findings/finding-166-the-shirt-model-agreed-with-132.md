---
title: >-
  Finding 166: The shirt model agreed with 132 of 202 visually reviewed crops from the new recordings
category: projects
tags: [drone, finding, audit]
node: finding
id: 166
number: 166
status: corrected
when: 2026-12-12
sources:
  - "conversation"
created: 2026-12-13T02:53:28Z
updated: 2026-12-15T20:28:42Z
summary: >-
  The shirt model agreed with 132 of 202 visually reviewed crops from the new recordings
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-13
---

# Finding 166: The shirt model agreed with 132 of 202 visually reviewed crops from the new recordings

## What was found

On December 12 local time, the assistant visually labelled a selected sample of 202 person crops. The highest scoring class of v3.2 batch a, seed 2, 192 px agreed on 132 (65.3%). These are provisional judgements of visible shirt evidence. The reviewer had access to model summaries. Repeated people, unequal sampling, and no second reviewer limit interpretation.

| Visual label | Model target | Model not target | Model uncertain | Agreement |
|---|---:|---:|---:|---:|
| Target | 45 | 19 | 5 | 45/69 |
| Not target | 1 | 77 | 2 | 77/80 |
| Can't tell | 2 | 41 | 10 | 10/53 |

The sole reviewed negative called target was `IMG_2642_0225_0`. Inspect it alongside ambiguous views before drawing conclusions. This test used top class without a decision threshold, torso fallback or tracker. It measures neither detector recall nor identity switches. No training, threshold selection, simulation or flight test occurred.

## Record

Start at `sources/downloads/real_review_2642/index.html` from the repository root. The private files stay local. `RawRealFootage/` holds the seven MOVs (1,210.92 s) and two ZIPs. Archive CRCs matched the loose files. SHA-256 identified 2575 as a copy of `NearbyForest.MOV`. Count it once. 973 of 1,215 sampled frames had a proposal.

| IMG | Scene | Frames | Boxes | Reviewed target / other / unclear | Target correct | All correct |
|---|---|---:|---:|---|---:|---:|
| 2575 | Forest | 53 | 0 | 0 / 0 / 0 | — | — |
| 2642 | Park and woods | 581 | 762 | 16 / 20 / 7 | 12/16 | 32/43 |
| 2643 | Playground | 228 | 278 | 15 / 12 / 5 | 3/15 | 18/32 |
| 2645 | Parking lot | 67 | 59 | 22 / 0 / 6 | 20/22 | 22/28 |
| 2646 | Mall escalator | 120 | 1,161 | 11 / 15 / 15 | 5/11 | 21/41 |
| 2647 | Mall overhead | 100 | 1,212 | 3 / 14 / 13 | 3/3 | 17/30 |
| 2648 | Mall railing | 66 | 1,223 | 2 / 19 / 7 | 2/2 | 22/28 |

1. `extract.py` used FFmpeg at 1 Hz. See `sources.json` for checksums and video metadata. Frame numbers are nominal seconds. For 2642 from sample 0004 inclusive, rotate the extracted JPEG another 90° counterclockwise before overlaying coordinates. Crops already include that turn. Ignore `unused_first_pass/`.
2. `detect.py` used YOLO11n at 1280, class person, confidence ≥0.25. `frames.csv` indexes samples and `boxes.csv` indexes 4,695 proposals, with scores, edge flag, height and sharpness. `crops/` holds grey-padded squares. Scores used in-memory crops before JPEG reload. Weights under `sim/shirt_render/runs/audit/scoreboard/cls_v3.2_a_192/seed2/weights/best.pt` were selected by synthetic validation accuracy.
3. `review.py` took the first eligible frame per interval, height ≥80 px and confidence ≥0.40. Intervals for 42, 43, 45, 46, 47, 48 were 15, 8, 2, 5, 5, 3 seconds. Panels kept up to two tallest people for 42/43 and three elsewhere. Some mixed or unclear panels were skipped. `finish.py` relies on the original panel order. Preserve `panel*.txt` and use stable crop IDs for further review.
4. Use `reviewed.csv` and `reviewed/<label>/` for reference. A read-only recount matched all 202 SHA-256 values, found 202 distinct file hashes, reconciled predictions by ID and reproduced the table. Similar frames remain. The remaining 4,493 proposals are unreviewed. A frame without a box is unverified.

## Leads to

Capture-day verification on December 12 used the offset-qualified phone tag `com.apple.quicktime.creationdate`. All six clips with reviewed crops were recorded on December 12. The seventh clip, the earlier copy of `NearbyForest.MOV`, carries December 10 and contributes no reviewed crops. The generic container timestamps differ from the phone capture timestamps. At capture-day granularity all 202 labels therefore form one reference group, including the related mall clips.

`tools/audit/real_capture_sessions.py` verified SHA-256 against all seven original MOVs and joined the labels. Output: `sources/downloads/real_coverage_r031/capture_days.json`. The probe requested only duration and the two timestamp tags. Do not make independent training and evaluation splits out of the clip or venue groups from this day.

[[references/drone-real-footage-blender-review|Blender comparisons and limits]]. Keep this sample as development reference. The December 3 identity-only importer would mislabel other people here. Keep related clips together by capture day and location, verify dates before splitting, and use fresh sessions for independent evaluation. No training recipe or pool registration changed.

**Corrected 2026-12-15.** All 4,695 crops are now labelled by two passes and a third look ([[projects/drone/findings/finding-204-the-real-footage-is-labelled-4|finding 204]]). Of the 202 labels here, 162 stand and 40 changed (39 of the 53 "can't tell", and 1 that was not a person). On the full set the same model finds 371 of 729 targets ([[projects/drone/findings/finding-205-in-the-real-footage-another-person|finding 205]]).
