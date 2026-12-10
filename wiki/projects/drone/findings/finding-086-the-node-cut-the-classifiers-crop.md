---
title: >-
  Finding 86: The node cut the classifier's crop differently from training, and that is what called the target's back "not target"; with the same cut the back reads "can't tell" and the lock holds through it
category: projects
tags: [drone, finding, audit]
node: finding
id: 86
number: 86
status: recorded
when: 2026-12-10 00:30-00:55
sources:
  - "local: tools/audit/results/2026-12-10/crop_style_gazebo_r001.txt"
  - "local: tools/audit/results/2026-12-10/crop_style_node_replay.txt"
  - "local: tools/audit/results/2026-12-10/chain_r008/"
created: 2026-12-10T05:58:57Z
updated: 2026-12-10T05:58:57Z
summary: >-
  The node gave the classifier the middle third of the person; training gives it the whole person padded to a square. With the same cut the target's back reads can't tell (99%) instead of not target (74%), and the lock holds 78% of back-view time instead of 2%. Runs now end when a person crosses in fr
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 86: The node cut the classifier's crop differently from training, and that is what called the target's back "not target"; with the same cut the back reads "can't tell" and the lock holds through it

*Measured in [[projects/drone/rounds/R008-the-node-cuts-the-classifiers-crop-as|round R008]], 2026-12-10 00:30-00:55.*

## What was found

Training gives the classifier the detector's box padded with grey to a square, so the whole person is in the 128 px input. The node gave it the box plus a 10% margin, scaled so the shorter side was 128 px, and kept only the middle: about the middle third of a standing person, the hips and the bottom of the shirt, with no sleeves and no chest.

**On one saved recording** (round R001, Gazebo, 725 frames with the target, the same boxes and the same model):

| Target's view | Frames | Cut as training does: target / not target / can't tell | Cut as the node did |
|---|---|---|---|
| front | 159 | 97% / 0% / 3% | 97% / 1% / 1% |
| side | 325 | 85% / 15% / 0% | 79% / 21% / 0% |
| back | 241 | 3% / 0% / 97% | 5% / 54% / 41% |

(The node's own classifier through `vision_replay`; the training-side scorer on the same frames gives back views 4% / 0% / 96% and 4% / 50% / 46%.)

**Flown** (hover and turn at 2 m, profile camera, per-frame lock rule, 5 runs of 125 s with each cut):

| | Cut as training does | Cut as the node did |
|---|---|---|
| Classifier on the target's back | 1% / 0% / 99% | 0% / 74% / 26% |
| Lock on the target during back views | 78% of the time | 2% |
| Runs lasted | 20, 23, 25, 48, 80 s | 13, 17, 17, 19, 19 s |
| Lock drops for "not target" | 6, all while the second person crossed in front | 10, at the first back view |
| Wrong follows over 1 s | none | none |

- **This corrects findings 79 and 80(d).** The back views called "not target" on 62-85% of frames were put down to the classifier and to Gazebo's figure (its textures and materials). They came from the cut. With the same cut the Gazebo figure's back reads as the label rule intends.
- **No run passed yet.** What ends them now: the second person walks between the drone and the target and covers them for under a second; the target's crop shows the other person, reads "not target" at 0.8-1.0, and the per-frame rule drops the lock within two frames. The target comes out with their back turned, so nothing can lock again inside the 3 s limit unless they turn (lock back after 1.8 s and 4.9 s in the two cases that did).
- Side views read "not target" on 15% of frames on the recording with the matched cut (0% in the flown set at the profile camera's larger size).

## Record

- The check on the recording: 2026-12-10 00:30-00:45, `vision_replay` with `classifier_crop=padded` and `=centre`; the training-side scorer on the same frames.
- Flown 00:45-00:55; node build `~/build/shirt_node_chain` (79 unit tests, 725 checks pass); classifier `cls_v3.2_a_128` seed 1.
- Saved output: `tools/audit/results/2026-12-10/crop_style_gazebo_r001.txt`, `crop_style_node_replay.txt`, `chain_r008/`.
- The change: `ShirtClassifier::cut` in `node/src/vision/detector.cpp`; config key `classifier_crop = padded | centre`, default `padded`.
- Limits: one classifier seed in flight; one world; the unit tests do not cover the cut (the test program does not build the detector), so the check is the replay table above.

## Leads to

[[projects/drone/problems/D5-the-node-cuts-crops-differently-from-training|D5]] (the cut is matched; one shared cutting function and 192 px are left), [[projects/drone/problems/L1-the-lock-drains-on-the-targets-plain|L1]] and [[projects/drone/problems/C9-closed-loop-the-targets-plain-back-is|C9]] (their evidence came from the cut), [[projects/drone/problems/S2-the-classifier-reads-the-gazebo-figure-differently|S2]] (the figure's back is no longer the suspect), [[projects/drone/problems/L5-a-person-crossing-in-the-classifiers-crop|L5]] (a person crossing in front is now what drops the lock), [[projects/drone/problems/L2-after-a-drop-the-evidence-keeps-sinking|L2]] and [[projects/drone/problems/L3-the-node-stops-3-s-after-a|L3]] (no way back from behind).

## Links

- Index: [[projects/drone/findings/findings|all findings]]
