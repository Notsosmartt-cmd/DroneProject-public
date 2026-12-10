---
title: >-
  R008: The node cuts the classifier's crop as training does
category: projects
tags: [drone, round, logic]
node: round
id: R008
seq: 8
kind: logic
status: done
prev: "[[projects/drone/rounds/R007-height-from-the-picture-against-a-drifting]]"
when: 2026-12-10 00:45-00:55
call: adopted: back views no longer called not target
next: "[[projects/drone/rounds/R009-the-matched-crop-under-the-per-second]]"
sources:
  - "conversation"
created: 2026-12-10T05:44:57Z
updated: 2026-12-10T05:55:19Z
summary: >-
  The node cuts the classifier's crop as training does
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# R008: The node cuts the classifier's crop as training does

← [[projects/drone/rounds/R007-height-from-the-picture-against-a-drifting|R007]] · [[projects/drone/rounds/rounds|all rounds]] · [[projects/drone/rounds/R009-the-matched-crop-under-the-per-second|R009]] →

**Kind:** logic · **Status:** done · **Call:** adopted: the back is no longer called "not target"

## What changes and why

Training shows the classifier the detector's box padded with grey to a square, so the whole person is in the 128 px input. The node gave it the box plus a margin with the shorter side scaled to 128 and only the middle kept: the middle third of a standing person, hips and lower shirt ([[projects/drone/problems/D5-the-node-cuts-crops-differently-from-training|D5]]; first seen as finding 11). Checked on the saved recording of round R001 (798 frames, the same boxes, the same model, 2026-12-10 00:45):

| Target's view | Frames | Cut as training does: target / not target / can't tell | Cut as the node did |
|---|---|---|---|
| front | 159 | 97% / 0% / 3% | 97% / 2% / 1% |
| side | 325 | 83% / 17% / 0% | 82% / 18% / 0% |
| back | 241 | 4% / 0% / 96% | 4% / 50% / 46% |

The node's own classifier on the same recording (`vision_replay`): back views 3% / 0% / 97% with the new cut, 5% / 54% / 41% with the old one. So the back views called "not target", which ended every run of R001 ([[projects/drone/problems/L1-the-lock-drains-on-the-targets-plain|L1]], [[projects/drone/problems/C9-closed-loop-the-targets-plain-back-is|C9]]), came from the cut, not from the classifier and not from Gazebo's figure ([[projects/drone/problems/S2-the-classifier-reads-the-gazebo-figure-differently|S2]]).

The change: `ShirtClassifier::cut` in `node/src/vision/detector.cpp` cuts as `sim/shirt_render/effects.square` does (`classifier_crop = padded`, the default now; `centre` keeps the old cut for comparison).

## How it is judged

Closed loop in the Grass and trees copy with the people ported from the renders, the profile camera, the 128 px shirt classifier and the node's per-frame lock rule; 5 runs of 125 s with each cut. Marks as round R001's hover-and-turn sets: the run lasts, back views held, no wrong follow over 1 s.

## Results

Profile camera, hover at 2 m, the 128 px shirt classifier, the per-frame lock rule, 5 runs of 125 s with each cut (00:45-00:55).

| | Cut as training does (new) | Cut as the node did (old) |
|---|---|---|
| Classifier on the target's back: target / not target / can't tell | 1% / 0% / 99% | 0% / 74% / 26% |
| Lock on the target during back views | 78% of the time | 2% |
| Lock on the target, front / side | 100% / 100% | 98% / 100% |
| How long the runs lasted | 20, 23, 25, 48, 80 s | 13, 17, 17, 19, 19 s |
| Lock drops for "not target" | 6, all while the second person crossed in front (18 crossings) | 10, at the first back view |
| Wrong follows over 1 s | none | none |
| Runs passed (125 s) | 0 of 5 | 0 of 5 |

What ends the runs now, from the log: the second person walks between the drone and the target and covers them (84-100% covered) for under a second; the target's crop then shows the other person and reads "not target" at 0.8-1.0; the per-frame rule drops the lock within two frames; the target comes out with their back turned ("can't tell"), so the lock does not return within the 3 s limit unless they turn side-on (one run: back after 1.8 s).

## Call

**Adopted.** The back views called "not target", which ended every run since round R001, came from the node cutting the classifier's crop differently from training. With the same cut the back reads "can't tell", as the label rule intends, and the lock holds through it. `classifier_crop = padded` is the node's default.

- Closed: [[projects/drone/problems/D5-the-node-cuts-crops-differently-from-training|D5]] for the cut (192 px in the node is still open there).
- Changed: [[projects/drone/problems/L1-the-lock-drains-on-the-targets-plain|L1]] (the drain on the back came from the cut; what remains is the per-second rule's leak, to be re-measured), [[projects/drone/problems/C9-closed-loop-the-targets-plain-back-is|C9]], [[projects/drone/problems/S2-the-classifier-reads-the-gazebo-figure-differently|S2]] (the Gazebo figure's back is read like the renders' once the cut matches; the figure test is still worth making for fronts beyond 15 m).
- What ends runs now: a person crossing in front of the target ([[projects/drone/problems/L5-a-person-crossing-in-the-classifiers-crop|L5]]), and no way back to the lock from behind ([[projects/drone/problems/L2-after-a-drop-the-evidence-keeps-sinking|L2]], [[projects/drone/problems/L3-the-node-stops-3-s-after-a|L3]]).

## Problems touched

[[projects/drone/problems/D5-the-node-cuts-crops-differently-from-training|D5]], [[projects/drone/problems/L1-the-lock-drains-on-the-targets-plain|L1]], [[projects/drone/problems/C9-closed-loop-the-targets-plain-back-is|C9]], [[projects/drone/problems/S2-the-classifier-reads-the-gazebo-figure-differently|S2]]

## Outputs

- `tools/audit/results/2026-12-10/crop_style_gazebo_r001.txt`, `crop_style_node_replay.txt` (the check on the recording)
- Chain folder `~/node_logs/chain_20261210_r008/`
- `tools/audit/results/2026-12-10/chain_r008/`
