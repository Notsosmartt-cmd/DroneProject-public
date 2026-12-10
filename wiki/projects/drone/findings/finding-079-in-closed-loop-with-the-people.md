---
title: >-
  Finding 79: In closed loop with the people ported from the renders and the Pi's own models, every run loses the lock at the target's first back view; the ported people's forward lean is fixed
category: projects
tags: [drone, finding, audit]
node: finding
id: 79
number: 79
status: recorded
when: 2026-12-09 17:27-19:14, PC clock
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T06:06:33Z
summary: >-
  In closed loop with the people ported from the renders and the Pi's own models, every run loses the lock at the target's first back view; the ported people's forward lean is fixed
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 79: In closed loop with the people ported from the renders and the Pi's own models, every run loses the lock at the target's first back view; the ported people's forward lean is fixed

*Section of the audit: I. Lock rule, render speed and the Pi (added 22:10 the same day).*

*Corrected 2026-12-10 by [[projects/drone/findings/finding-086-the-node-cut-the-classifiers-crop|finding 86]]: the back views called "not target" here came from the node cutting the classifier's crop differently from training, not from the classifier or the people.*

## What was found

**In closed loop with the people ported from the renders and the Pi's own models, every run loses the lock at the target's first back view; the ported people's forward lean is fixed** (2026-12-09 17:27-19:14, PC clock; the test chain's Gazebo leg, roadmap step 13, run once as a baseline before the next data version; outputs `tools/audit/results/2026-12-09/chain_gazebo/` (one `.txt` and `.json` per set, `manifest.tsv` with each set's wall time), `figure_pose/`, `flown_viewpoints_*.json`; method and tables in `docs/SIM_SETUP.md`, "The test chain's Gazebo leg").

- (a) **Lean** (17:27-17:45): Blender 4.2's COLLADA exporter leaves out every bone whose pose never changes, and `Person.mocap` leaves four spine and neck bones with one constant bend, so Gazebo dropped those bends and the walkers leaned 32-40 degrees (hips to head) against 11-12 as keyed. With `keep_flat_curves` and the armature object's own constant animation removed (left in, it made the figures drift up to 1.5 m off their scripted path), all 39 joints match the glTF within 0.05 mm (`tools/figure_pose_check.py`), the figures walk upright (`docs/sim-reference/gazebo-mpfb-lean-fix.jpg`) and stay within 4-36 px of their truth.
- (b) **Baseline** (17:42-18:53; 60 runs in ten sets, 61 min of simulator time plus 9 min lost to a world-builder crash): 128 px shirt classifier (version 3.2 `a`, seed 1), the node's per-frame rule; stock YOLO11n at 640 squeezed (the camera's model), stock 320 at the Pi's speed (the fallback), the version 3.2 tuned detector the camera's way. **0 of 50 phase 6 runs and 0 of 10 follow runs passed.** Front and side views stayed locked 95-100% of the time; in Grass and trees the target's plain back was answered "not target" 62-85% of the time and "target" never, so every run dropped the lock at the first back view and stopped 9-21 s after Offboard. The detector was not the limit (target seen 97-100% of the time with all three). In Pine Ridge the same back read "can't tell" 94-95% (dark trunks behind it), the lock held 52-58% of back-view time, and still none of 7 long back views was held through. No wrong follows: the lock was on another figure 0.0-0.1% of the time and never for 1 s, the look-alike crosser included; 30 of 111 crossings had a "not target" drop while the crosser's box overlapped the target's and 11 a takeover by another track for under 1 s. The follow never got going: with the target's back to it the node could not lock; it locked when the target walked back toward it, followed for 0-31 s and dropped as the target turned away or passed 15 m (front views there "target" 51%, "not target" 39%, on 21 s). Camera noise added in the node (`sim_noise_sd`, new) at 6 levels of 255 doubled the drops (side views "not target" 38% against 14%); at 3 levels back views went from "can't tell" to "not target" (98%).
- (c) **Flown viewpoints** (`tools/flown_viewpoints.py`, new): on the 17 earlier follow runs (colour identity) 7.1-11.6 m (5-95%), camera 4.7-5.6 m up and the back 80% of the time. Finding 75's camera height of 2.5 m is wrong for those runs: it read `sim.conf`'s hold height, but `follow_test.sh` flies the follow at 5 m. The closed-loop runs with the classifier never followed long enough to add to the export.
- (d) **Comparison, not the baseline** (18:53-19:14): the camera-model sets again under the per-second rule proposed 2026-12-08 (`evidence_mode = per_second`, the settings of `gazebo_lock_check.sh`). Tracking: the back was held 84% of its time and 5 of 15 long back views right through, runs lasted 15-82 s instead of 12-21 s, no wrong follow over 1 s; still 0 of 10. Corrected 2026-12-09 21:30 (first written as the target coming out from behind a tree): all 11 drops came with the target in full view, its back straight to the camera at about 8.8 m; "can't tell" answers still carry a 0.1-0.4 "not target" share, so the evidence drained 1.2-1.7 a second to the drop level (8 "not target" drops, 3 "track lost" after a range-jump doubt); the same track was locked again only when the target turned side-on, 3.3-5.3 s later (the 7 gaps over 3 s), after the node's 3 s lost timer had stopped the run; the evidence fell to -10 to -12 after the drop, so the climb back took 1.5-2.1 s (`tools/audit/lock_drop_timeline.py`, `chain_gazebo/gt_cam640_ps_drops.txt`; under the per-frame rule the lock dropped within 0.5 s of the turn, `gt_cam640_drops.txt`). Follow: it engaged in all five runs and held 9.4-11.7 m, then dropped after about 20 s of back view (8-9 m flown each), 0 of 5. The failures are candidates 9-12 in `docs/DATA_POOLS.md`.
- (e) The times written for findings 75-78 are ahead of the files they cite: `side80.txt` was saved at 17:00 by the PC clock but says it finished at 20:35, and `flown_vs_rendered.txt` was saved at 16:22 but is labelled 18:10; candidate rows 4 and 5 carry those times.

## Record

| No. | Finding | Figure | Measured | Saved output | Judged against |
|---|---|---|---|---|---|
| 79 | Test chain Gazebo leg: 60 closed-loop runs with the MPFB people, the Pi's models, per-frame rule | 0 of 50 phase 6 and 0 of 10 follow runs; back views "not target" 62-85% (Grass and trees), "can't tell" 94-95% (Pine Ridge); no wrong follow over 1 s; lean fixed (39 of 39 joints, under 0.05 mm) | 2026-12-09 17:27-19:14; drop timelines 21:30 | `results/2026-12-09/chain_gazebo/` (with `*_drops.txt`), `figure_pose/`, `flown_viewpoints_*.json` | candidates 9-12 in `docs/DATA_POOLS.md` |

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
