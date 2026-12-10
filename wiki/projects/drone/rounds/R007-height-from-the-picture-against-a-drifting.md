---
title: >-
  R007: Height from the picture against a drifting height reading
category: projects
tags: [drone, round, logic]
node: round
id: R007
seq: 7
kind: logic
status: done
prev: "[[projects/drone/rounds/R006-braking-room-and-a-later-fade-second]]"
when: 2026-12-10 00:01-00:16
call: adopted: height held from the picture
next: "[[projects/drone/rounds/R008-the-node-cuts-the-classifiers-crop-as]]"
sources:
  - "conversation"
created: 2026-12-10T05:00:26Z
updated: 2026-12-10T05:44:57Z
summary: >-
  Height from the picture against a drifting height reading
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# R007: Height from the picture against a drifting height reading

← [[projects/drone/rounds/R006-braking-room-and-a-later-fade-second|R006]] · [[projects/drone/rounds/rounds|all rounds]] · [[projects/drone/rounds/R008-the-node-cuts-the-classifiers-crop-as|R008]] →

**Kind:** logic · **Status:** done · **Call:** adopted: the drone holds its height from the picture

## What changes and why

At 2 m up the props are 0.2-0.3 m above the wearer's head, and the height the autopilot reports can wander by about that much ([[projects/drone/problems/F4-at-2-m-up-the-height-rests|F4]]; the close-follow research page). The node now reads the camera's height over the person's feet from the picture (the rows of the head and the feet of a whole box, and the person's height), keeps a slow estimate of how far the autopilot's height is from it, and uses the corrected height for both the height hold and the feet-row range (`visual_height = true`; `node/src/control/altitude_hold.cpp`). Unit test `height_from_the_picture`.

To test it the node is given a wrong height on purpose (`sim_alt_drift_m_s = 0.01`, up to 0.8 m): what it reads from PX4 climbs by 1 cm a second, as a drifting barometer would, so a node that trusts it sinks.

## How it is judged

The follow at 2.5 m behind and 2 m up with R006's settings, 2 runs of 100 s a set, with the drift: once without the picture's height and once with it. Mark: the true height (PX4's own, which in simulation is the truth) within 0.3 m of 2 m for the whole run, and the distance marks no worse than R006. `tools/audit/height_report.py`.

## Results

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

## Call

**Adopted.** With the height taken from the picture the drone stayed within 0.3 m of its 2 m in all three runs that tracked (lowest 1.82 m) while its height reading was pushed up to 0.8 m wrong; without it the drone sank to 1.22 m and nearly touched the person. `visual_height = true` is now in the profile's close-follow settings.

Not shown yet:

- 5 runs of 3 minutes, and the height error presets of the simulated GPS (S8) in place of the node's own test error;
- a person who is not upright (crouching or bending makes the box shorter), uneven ground, and a wearer whose height is set wrong in the profile (a 5% error in their height is a 5% error in the drone's);
- the real drone: its own height wander is not measured ([[projects/drone/problems/H9-the-autopilots-height-settings-are-not-set|H9]], hardware).

## Problems touched

[[projects/drone/problems/F4-at-2-m-up-the-height-rests|F4]]

## Outputs

- Record: [[projects/drone/findings/finding-084-with-its-height-taken-from-the|finding 84]]
- Chain folders `~/node_logs/chain_20261210_r007/`, `~/node_logs/chain_20261210_r007b/` (the corrected case flown again)
- `tools/audit/results/2026-12-10/chain_r007/`, `chain_r007b/` (with `*_height.txt`)
