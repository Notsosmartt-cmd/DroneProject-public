---
title: >-
  Finding 84: With its height taken from the picture the drone holds 2 m while its height reading drifts 0.8 m; without it the drone sinks to 1.2 m and nearly touches the person
category: projects
tags: [drone, finding, audit]
node: finding
id: 84
number: 84
status: recorded
when: 2026-12-10 00:01-00:16
sources:
  - "local: tools/audit/results/2026-12-10/chain_r007/"
  - "local: tools/audit/results/2026-12-10/chain_r007b/"
created: 2026-12-10T05:16:24Z
updated: 2026-12-10T05:16:24Z
summary: >-
  Height from the picture: with the node's height reading pushed up to 0.8 m wrong, the drone stayed within 0.3 m of 2 m in three runs; trusting the reading it sank to 1.22 m and came within 0.1 m of the person.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 84: With its height taken from the picture the drone holds 2 m while its height reading drifts 0.8 m; without it the drone sinks to 1.2 m and nearly touches the person

*Measured in [[projects/drone/rounds/R007-height-from-the-picture-against-a-drifting|round R007]], 2026-12-10 00:01-00:16.*

## What was found

The follow at 2.5 m behind and 2 m up with round R006's settings, the colour check as the identity. The node's height reading was made to climb by 1 cm a second, to 0.8 m too high at most, as a drifting barometer would.

| Case | Run | Height error given by the end | True height: lowest / median / highest | Within 0.3 m of 2 m | Nearest to the person | In band |
|---|---|---|---|---|---|---|
| drift, height from the autopilot only | 100 s | +0.80 m | 1.22 / 1.49 / 1.97 m | 26% | 0.1 m | 60% |
| drift, height from the autopilot only | 45 s | +0.42 m | 1.64 / 1.79 / 1.98 m | 78% | 0.4 m | 69% |
| drift, height from the picture | 46 s | +0.43 m | 2.02 / 2.05 / 2.09 m | 100% | 1.1 m | 83% |
| drift, height from the picture (flown again) | 100 s | +0.80 m | 1.82 / 2.02 / 2.09 m | 100% | 1.2 m | 74% |
| drift, height from the picture (flown again) | 45 s | +0.42 m | 1.99 / 2.03 / 2.05 m | 100% | 1.1 m | 83% |

- **Without the correction the wrong height breaks the distance too.** The feet-row range is worked out from the height the node believes; with the height 0.8 m wrong the range was off by 0.75 m (median) and the drone came within 0.1 m of the person while 0.8 m lower than it believed.
- **With the correction** the estimate followed the drift (+0.90 m found for +0.80 m given; +0.46 and +0.48 m for +0.42 and +0.43 m), so the drone flew about 5-10 cm higher than set. The camera's height read from the picture was 2.17-2.19 m (the true figure is 2.24 m).
- One run of the corrected case lost the person at the start, 36 m away (F8), and is not in the table.

## Record

- Flown 00:01-00:10 and 00:10-00:16 on 2026-12-10; node build `~/build/shirt_node_chain` (79 unit tests, 725 checks).
- Saved output: `tools/audit/results/2026-12-10/chain_r007/`, `chain_r007b/` (`lad_*_height.txt` from `tools/audit/height_report.py`, a table per set, `ladder_report.txt`).
- Judged against: the true height (PX4's own; in simulation the truth to a few centimetres) within 0.3 m of 2 m for the whole run.
- Limits: three corrected runs of 45-100 s; the error is the node's own test error, not the simulated GPS's; the person always upright, on flat ground.

## Leads to

[[projects/drone/problems/F4-at-2-m-up-the-height-rests|F4]] (the long runs and the harder cases are left), [[projects/drone/problems/H9-the-autopilots-height-settings-are-not-set|H9]] (the real drone's own height wander), [[projects/drone/problems/S8-gps-and-height-errors-are-not-in|S8]]

## Links

- Index: [[projects/drone/findings/findings|all findings]]
