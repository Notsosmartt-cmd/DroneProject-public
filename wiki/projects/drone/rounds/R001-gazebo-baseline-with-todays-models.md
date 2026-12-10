---
title: >-
  R001: Gazebo baseline with today's models
category: projects
tags: [drone, round, measure]
node: round
id: R001
seq: 1
kind: measure
status: done
call: record kept; comparison replaced after R002
when: 2026-12-09 17:27-19:14
next: "[[projects/drone/rounds/R002-one-flight-profile-for-the-camera-the]]"
sources:
  - "local: docs/SIM_SETUP.md (moved 2026-12-09)"
  - "local: tools/audit/results/2026-12-09/chain_gazebo/"
created: 2026-12-10T04:06:10Z
updated: 2026-12-10T04:06:10Z
summary: >-
  Closed-loop Gazebo sets with the day's models before the camera sync: 0 of 60 runs passed, every run losing the lock at the target's first back view; no wrong follows.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# R001: Gazebo baseline with today's models

← (first round) · [[projects/drone/rounds/rounds|all rounds]] · [[projects/drone/rounds/R002-one-flight-profile-for-the-camera-the|R002]] →

**Kind:** measure · **Status:** done · **Call:** kept as the record of the lock's failure on back views; as a comparison it is replaced by a re-flight with the profile camera (see R002).

## What it was for

The Gazebo leg of [[projects/drone/plan/iteration-loop|the iteration loop]] run once with the models of that day, so the first full pass on the next data version has something to compare against: closed loop in two scene copies with the people ported from the renders, the 128 px shirt classifier (version 3.2 batch `a`, seed 1), the node's per-frame lock rule and the Pi's detectors. Flown with PX4's own camera (99.7 degrees, level) and the old heights, before R002.

## Call

0 of 50 hover-and-turn runs and 0 of 10 follow runs passed; every run lost the lock at the target's first back view; nothing was followed wrongly. Problems it opened: [[projects/drone/problems/L1-the-lock-drains-on-the-targets-plain|L1]], [[projects/drone/problems/L2-after-a-drop-the-evidence-keeps-sinking|L2]], [[projects/drone/problems/L3-the-node-stops-3-s-after-a|L3]], [[projects/drone/problems/L4-no-lock-at-the-start-when-the|L4]], [[projects/drone/problems/L5-a-person-crossing-in-the-classifiers-crop|L5]], [[projects/drone/problems/C9-closed-loop-the-targets-plain-back-is|C9]], [[projects/drone/problems/C10-a-person-crossing-in-front-of-the|C10]], [[projects/drone/problems/C11-far-front-views-in-the-follow-called|C11]], [[projects/drone/problems/C12-camera-noise-above-the-renders-range|C12]]. Record: [[projects/drone/findings/finding-079-in-closed-loop-with-the-people|finding 79]].

## The sets
Driver `tools/chain_gazebo_leg.sh`, chain folder `~/node_logs/chain_20261209_1742/`.
| Set | Course and people | Detector | Speed | Runs |
|---|---|---|---|---|
| gt_cam640 | Grass and trees copy, phase 6 paths; target in the shirt, red crosser | stock YOLO11n at 640, the 4:3 picture squeezed (the AI Camera's model, float) | PC | 10 x 125 s, run 1 recorded |
| gt_pi320 | the same | stock YOLO11n NCNN 320 letterboxed (the Pi's fallback) | the Pi's: one frame per 0.13 s, 0.2 s extra delay | 10 x 125 s |
| gt_tuned640 | the same | the version 3.2 fine-tuned detector, the camera's way | PC | 10 x 125 s |
| gt_look_cam640 | the same with the look-alike crosser (the shirt's cloth, no print) | camera model | PC | 10 x 125 s |
| gt_cam640_n3, _n6 | as gt_cam640, with `sim_noise_sd` 3 and 6 | camera model | PC | 5 x 125 s each |
| pr_cam640, pr_tuned640 | Pine Ridge copy, phase 6 paths, the MPFB people | camera model; tuned | PC | 5 x 125 s each |
| follow_cam640, follow_pi320 | slow follow, `shirt_follow_mpfb` (the follow course with the MPFB people), 5 m | camera model; Pi fallback at the Pi's speed | as above | 5 x 180 s each |

The PC runs the camera's detector in float at about 28-31 ms a frame (the camera itself runs it in 8 bits at a rate
not yet measured), so the camera-path sets run at the PC's speed; only the fallback has a measured Pi speed (phases
7-8). Every set held real time (real-time factor 1.000, camera 30 frames per real second, at the start and the end).

## Results
Scored 18:55 with `tools/chain_gazebo_score.sh`; outputs `tools/audit/results/2026-12-09/chain_gazebo/`.
Every run of every set ended early with "target lost for 3 s": **0 of 50 phase 6 runs and 0 of 10 follow runs passed.**
Shares are of the time with the target in view, from Offboard to the end of tracking, all runs of a set pooled.

| Set | Wall time | Runs | Tracking s | Target in view s | Seen | Lock on target: all / front / side / back | Lock on another | Classifier on target's back: target / not / can't tell | Drops (not target) | Crossings: drop / takeover |
|---|---|---|---|---|---|---|---|---|---|---|
| gt_cam640 | 6 min 31 s | 10 | 192 | 183 | 100% | 84% / 100% / 100% / 3% | 0.0% | 0% / 67% / 33% | 16 | 5 / 2 of 15 |
| gt_pi320 | 6 min 36 s | 10 | 196 | 186 | 100% | 85% / 100% / 100% / 8% | 0.0% | 0% / 85% / 15% | 10 | 2 / 0 of 16 |
| gt_tuned640 | 6 min 32 s | 10 | 190 | 181 | 100% | 81% / 95% / 99% / 3% | 0.0% | 0% / 69% / 31% | 16 | 6 / 2 of 15 |
| gt_look_cam640 | 6 min 38 s | 10 | 196 | 186 | 100% | 83% / 99% / 100% / 3% | 0.1% | 0% / 62% / 38% | 15 | 2 / 2 of 16 |
| gt_cam640_n3 | 3 min 55 s | 5 | 93 | 88 | 100% | 83% / 100% / 97% / 2% | 0.0% | 0% / 98% / 1% | 13 | 2 / 1 of 7 |
| gt_cam640_n6 | 3 min 55 s | 5 | 93 | 89 | 100% | 69% / 100% / 66% / 0% | 0.0% | 0% / 100% / 0% | 38 | 5 / 1 of 7 |
| pr_cam640 | 4 min 54 s | 5 | 131 | 112 | 97% | 86% / 96% / 99% / 58% | 0.0% | 2% / 3% / 95% | 9 | 1 / 2 of 18 |
| pr_tuned640 | 4 min 52 s | 5 | 130 | 112 | 100% | 83% / 98% / 100% / 52% | 0.0% | 3% / 2% / 94% | 16 | 7 / 1 of 17 |
| follow_cam640 | 6 min 17 s | 5 | 62 | 59 | 97% | 71% / 75% / 88% / 0% | 0.0% | 0% / 0% / 100% | 10 | - |
| follow_pi320 | 10 min 6 s | 5 | 55 | 54 | 99% | 72% / 100% / 85% / 8% | 0.0% | 0% / 8% / 92% | 5 | - |

- **The back view ends every Grass and trees run.** Front and side views stay locked (95-100%); on the target's plain
  back the classifier answers "not target" 62-85% of the time and "target" never, so the per-frame rule drops the lock
  at the first turnaround and the node stops 9-21 s after Offboard. The detector is not the limit: the target is seen
  in 97-100% of the time with all three detectors (the Grass and trees target is 6-10 m away). Picture of what the
  classifier gets: `docs/sim-reference/gazebo-shirt-views-classifier.jpg` (front 1.00 target; side 0.93 target; back
  0.65 not target, 0.35 can't tell).
- **The background changes the back-view answer.** In Pine Ridge, against dark trunks, the same back reads "can't
  tell" 94-95% of the time (the label rule's answer), so the lock held 52-58% of back-view time; it still dropped
  before any long back view ended (backs held 0 of 4 and 0 of 3).
- **No wrong follows.** The lock was on another figure 0.0-0.1% of the time and never for more than 1 s, the look-alike
  crosser included. Crossings: 30 of 111 had a "not target" drop while the crosser's box overlapped the target's (the
  crosser in the classifier's crop), 11 had the lock taken over by another track for under 1 s.
- **The follow never got going.** In the follow course the target starts with its back to the drone, so the node only
  locked when it walked back toward the drone near the end of its lap, followed for 0-31 s (the longest flew 18 m at a
  median 10 m) and lost it as the target turned away or drew past 15 m, where front views read "target" 51% and "not
  target" 39% (21 s of data). None flew far enough to add to the flown viewpoints.
- **Noise:** at sd 6 levels side views read "not target" 38% of the time against 14% without, and drops doubled (38 in
  5 runs against 16 in 10); at sd 3 the back views moved from "can't tell" to "not target" (98%). The renders' noise is
  about 1-2 levels at mid-grey in daylight (`camera_model.py`), so sd 6 is above most of the training data.
- **Pine Ridge with the MPFB people and the camera's detector:** seen 97-100% (the stock figure with the stock 320
  model was found 22% of the time there, phase 10A step 6).
- `make_world.py --layout pine_ridge --people mpfb` crashed (segmentation fault) in WSL's python at 18:33 and 18:38, so
  the first two Pine Ridge sets had no world; built with Windows `python -I` in 4 s and re-run (18:43-18:53).

## Comparison: the per-second lock rule
Flown 18:53-19:14; not the baseline, not adopted.
The camera-model sets again with `evidence_mode=per_second evidence_rate_hz=4 evidence_cap=20 evidence_clip_neg=1.5
lock_drop_at=-6` (the rule proposed 2026-12-08, as `tools/audit/gazebo_lock_check.sh` sets it; sets `gt_cam640_ps`,
`follow_cam640_ps` in the driver, named on the command line).

| Set | Wall time | Runs | Tracking s | Target in view s | Seen | Lock on target: all / front / side / back | Lock on another | Classifier on target's back: target / not / can't tell | Drops (not target) | Crossings: drop / takeover |
|---|---|---|---|---|---|---|---|---|---|---|
| gt_cam640_ps | 10 min 13 s | 10 | 383 | 365 | 100% | 92% / 100% / 95% / 84% | 0.0% | 1% / 25% / 75% | 8 | 2 / 1 of 33 |
| follow_cam640_ps | 10 min 30 s | 5 | 103 | 103 | 100% | 86% / 100% / 100% / 79% | 0.0% | 0% / 26% / 74% | 5 | - |

- Tracking: 0 of 10 still, but the runs lasted 15-82 s instead of 12-21 s and 5 of 15 long back views were held right
  through. No wrong follow over 1 s (on the crosser 0.1 s at most).
- **Why they ended (corrected 21:30; first written as the target coming out from behind a tree):** every one of the
  11 drops came with the target in full view, its back straight to the camera (facing 179-180 degrees, about 8.8 m),
  usually uncovered (`tools/audit/lock_drop_timeline.py`; output `chain_gazebo/gt_cam640_ps_drops.txt`). On that view
  the classifier gives "can't tell" about 0.6-0.9, "not target" 0.1-0.4 and "target" about 0.01. A "can't tell" answer
  still carries its "not target" share at the clipped log-odds (-1.5), so the evidence drained about 1.2-1.7 a second
  until it reached -6: 8 drops for "not target", 3 for "track lost" after a range-jump doubt had set it to -3. The
  tracker kept the same person on the same track throughout; the lock came back on that track only once the target
  turned side-on, 3.3-5.3 s after the drop (the 7 gaps over 3 s), by which time the node's 3 s lost timer had stopped
  the run. In the other runs the back view outlasted the log. After a drop the evidence kept falling, to -10 to -12,
  so the climb back to the lock-on level took 1.5-2.1 s of "target" answers after the turn.
- Under the per-frame rule (the baseline sets) the drop is immediate: the lock is at its cap (8) on the front view, the
  first frames after the scripted turn read "not target" at 0.7-0.99, and the lock drops within one 0.5 s sample of the
  turn (`chain_gazebo/gt_cam640_drops.txt`).
- Follow: it engaged in all five runs (when the target walked back toward the drone), held 9.4-11.7 m (all in the
  band, range error 0.06-0.10 m) and dropped after about 20 s of back view, 8-9 m flown each: 0 of 5 (the same drain,
  target in full view at 179-180 degrees; `chain_gazebo/follow_cam640_ps_drops.txt`). The flown
  viewpoints of these runs (`chain_gazebo/follow_cam640_ps_flown.json`) are too short to count as follow (20 m rule).

## Wall time of each step (PC clock)
| Step | Start-end | Wall time |
|---|---|---|
| Lean of the ported people: diagnosis, fix, re-export of four figures, two Gazebo views | 17:27-17:45 | 18 min (re-export about 1 s a figure, each Gazebo view 36 s) |
| Node build with `sim_noise_sd` | 17:40 | 31 s |
| Gazebo leg, baseline sets (ten, 60 runs) | 17:42-18:53 | 61 min of sets plus 9 min lost to the Pine Ridge world crash |
| Comparison sets (per-second rule) | 18:53-19:14 | 21 min |
| Scoring (`chain_gazebo_score.sh`, ten sets) | 18:55 | about 1 min |
| Flown-viewpoint export (17 earlier follow runs) | about 17:52 | under 10 s a folder |
| Noise check replay (three passes of 798 frames) | 18:26 | about 50 s |

## Outputs

- `tools/audit/results/2026-12-09/chain_gazebo/` (one table and one JSON per set, `manifest.tsv`, the drop timelines `*_drops.txt`)
- How to run the sets: `docs/SIM_SETUP.md`, "The Gazebo leg of the iteration loop: how to run it"
