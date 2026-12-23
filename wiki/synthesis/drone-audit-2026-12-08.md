---
title: >-
  Project audit, 2026-12-08: simulations, shirt model, training data and flight code
category: synthesis
tags: [drone, audit, simulation, classifier, training-data, safety, video-test]
sources:
  - conversation:2026-12-08
  - "local: tools/audit/ (the check scripts)"
  - "local: tools/audit/results/2026-12-08/ (saved outputs with run times, in git)"
  - "local: sim/shirt_render/runs/audit/ and sim/flights/audit/ (full outputs, git-ignored)"
  - "local: sim/shirt_render/runs/compare_2026-12-05/, runs/video_eval_2026-12-05/"
  - "local: WSL ~/node_logs (phase 6-8 flight logs)"
created: 2026-12-08T00:00:00Z
updated: 2026-12-09T22:50:00Z
summary: >-
  An audit of the whole project on 2026-12-08. The data splits are clean and the reported numbers reproduce, but the three headline passes (Gazebo 10 of 10, video test 5 of 5, Pi in the loop 10 of 10) each rest on a softer measure than the flight will give, the trained shirt classifier has never run in a closed loop, the node crops for it differently from training, and most recent work has no backup.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.75
lifecycle: draft
lifecycle_changed: 2026-12-08
---

# Project audit, 2026-12-08

> Dated record of an audit run on 2026-12-08 against the working tree of that morning (last commit `895287b`, 2026-12-05). Every number below was measured that day by a script in `tools/audit/` unless it says otherwise: first between 11:12 and 11:25 local time (UTC-5), and the data and model checks again at 16:37-16:41 with each output saved under `tools/audit/results/2026-12-08/` with its run time. The same figures came out both times. The times and the saved file for each data and model finding are in [the record table](#record-of-the-data-and-model-findings). It is a list of findings, not a plan: the roadmap stays `docs/STAGED_PLAN.md` and the status `STATUS.md`. Hub: [[projects/drone/drone-project-overview]].

## Verdict
The process is careful and the records are honest: the data splits are clean, the reported classifier and simulation numbers reproduce from the files, and failed sets are written down. Three things weaken the picture the status gives:

1. **The headline passes rest on softer measures than the flight will give.** The video test scores a lock rule that differs from the node's; the Gazebo scorer leaves out the samples after each gap; the Pi's detector size was not the one scored.
2. **The two halves have never run together.** The Gazebo flights use a colour check on a figure with no shirt print. The trained shirt classifier has a 45-second smoke test in the node and no closed-loop result.
3. **The recent work has no backup.** No git remote, three days of uncommitted work, and a PC with a record of crashes.

Nothing has flown. The aircraft has passed passive meter checks only (Drone build tracker (live page)).

## How the audit was done
- **Read:** `STATUS.md`, the roadmap, the simulation plan and record, the data rules and quality spec, the data-version and video-test pages, the node source and tests, the scoring tools.
- **Run:** the checks in the last section. They read the pools in place and write only to git-ignored folders. Five extra trainings of the version 3.1 recipe read its view in place; no pool was copied or merged and the saved model was not touched.
- **Two independent code reviews** ran alongside, one of the C++ node and one of the simulation and its scoring. Their main findings were checked against the source, and the simulation recompute was run a second time from `tools/audit/` with the same counts.
- **Not checked:** the Pi 4 bench results (no artifact on the PC; the Pi was not logged in to), the PX4 `.ulg` logs of the simulated flights, and phases 4 and 5, whose logs were in `/tmp` and are gone.

## Headline claims against stricter readings

| Claim in the docs | Stricter reading | Measured with |
|---|---|---|
| Video test set 1, version 3.1 model, detector at 1280 px: 5 of 5 pass marks, lock held through every back view | 4 of 5; locked on the target 90.8% of visible frames instead of 99.3%; the orbit clip holds 18.6% of its back view | `lock_replay.py`: the saved runs replayed with the node's evidence cap |
| Gazebo phase 6: 10 of 10 two-minute runs in the central 40% | 3 of 10 if every tracked sample counts; 5 of 10 by the phase 5 rule (window opens once) | `sim_recheck.py`, `sim_recheck2.py` on the raw logs |
| Phase 8, node on the Pi: 10 of 10 | 0 of 10 if every tracked sample counts; 7 of 10 by the phase 5 rule | same |
| Video test "at the Pi's 416 px": 4 of 5 | At 320 px, the size the Pi flights used: 2 of 5, with perfect labels as well | `video_eval.py --imgsz 320` |
| Version 3.1 model accepts 80.2% of real target crops, 49.3% of real backs | Reproduces exactly. Over six trainings: 75.9-84.2% and 39.1-58.0% | `classifier_rescore.py` |
| Can't-tell crops called target: 6.9% | 6.3-24.5% over six trainings; the saved model is the second lowest | same |
| The Pi ran "about 7.7 frames a second" in the loop | 6.8-7.5, mean 7.2, over the ten flights | `sim_recheck2.py` |

## Findings

Each finding is a page of its own, by number: [[projects/drone/findings/findings|the findings index]] (`python -I tools/wiki_nodes.py path 79`). New findings are added there (`tools/wiki_nodes.py new finding`), not to this page. The sections below list the findings this audit and its follow-ups recorded.


### A. Work at risk
- [[projects/drone/findings/finding-001-no-backup|1]] No backup
- [[projects/drone/findings/finding-002-flight-logs-sit-outside-the-repo|2]] Flight logs sit outside the repo
- 3 Personal data one command from git

### B. The passes are softer than they read
- [[projects/drone/findings/finding-004-the-video-test-scores-a-different|4]] The video test scores a different lock rule from the node
- [[projects/drone/findings/finding-005-the-gazebo-scorer-reopens-its-window|5]] The Gazebo scorer reopens its window after every gap
- [[projects/drone/findings/finding-006-the-judged-runs-are-the-scenario|6]] The judged runs are the scenario the parameters were tuned on
- [[projects/drone/findings/finding-007-no-closed-loop-result-involves-the|7]] No closed-loop result involves the shirt classifier
- [[projects/drone/findings/finding-008-phases-7-and-8-ran-part|8]] Phases 7 and 8 ran part of the phase 6 test
- [[projects/drone/findings/finding-009-at-320-px-the-stock-detector|9]] At 320 px the stock detector loses the target
- [[projects/drone/findings/finding-010-latency-starts-at-frame-arrival|10]] Latency starts at frame arrival

### C. Flight code (`node/`)
- [[projects/drone/findings/finding-011-the-node-crops-for-the-classifier|11]] The node crops for the classifier differently from training
- [[projects/drone/findings/finding-012-a-stalled-control-loop-keeps-the|12]] A stalled control loop keeps the last command flying
- [[projects/drone/findings/finding-013-nothing-ties-auto-takeoff-and-start|13]] Nothing ties `auto_takeoff` and `start_offboard` to a simulation link
- [[projects/drone/findings/finding-014-one-missed-frame-hands-the-lock|14]] One missed frame hands the lock to a rival
- [[projects/drone/findings/finding-015-a-different-person-can-inherit-a|15]] A different person can inherit a lost track and its evidence
- [[projects/drone/findings/finding-016-height-target-without-standby-is-the|16]] Height target without standby is the config value
- [[projects/drone/findings/finding-017-smaller-items-from-the-review|17]] Smaller items from the review:
- [[projects/drone/findings/finding-018-the-shell-tests-assert-nothing|18]] The shell tests assert nothing
- [[projects/drone/findings/finding-019-not-yet-written-for-the-real|19]] Not yet written for the real aircraft:
The node's 46 unit tests (567 checks) pass on the current source. The review found no sign, unit or frame error and no data race, and confirmed that a dead camera, a hung detector and a lost lock all age out to "not seen", then coast, hover and stop.


### D. Model and data
- [[projects/drone/findings/finding-020-real-back-views-are-the-systematic|20]] Real back views are the systematic failure
- [[projects/drone/findings/finding-021-the-gain-over-version-1-is|21]] The gain over version 1 is real; its size is not settled
- [[projects/drone/findings/finding-022-wrong-accepts-are-unmeasured-on-real|22]] Wrong accepts are unmeasured on real footage and unstable on renders
- [[projects/drone/findings/finding-023-the-set-is-small-against-its|23]] The set is small against its own spec
- [[projects/drone/findings/finding-024-the-real-set-is-one-day|24]] The real set is one day and has been used for tuning
- [[projects/drone/findings/finding-025-no-audit-record-for-version-3-1|25]] No audit record for version 3.1
- [[projects/drone/findings/finding-026-known-render-faults-still-in-the|26]] Known render faults still in the pool

### E. Simulation against the real flight
- [[projects/drone/findings/finding-027-gazebos-camera-is-an-ideal-99-7|27]] Gazebo's camera is an ideal 99.7-degree pinhole
- [[projects/drone/findings/finding-028-nothing-has-moved-sideways-or-forward|28]] Nothing has moved sideways or forward
- [[projects/drone/findings/finding-029-versions-differ|29]] Versions differ
- [[projects/drone/findings/finding-030-the-vehicle-is-the-stock-x500|30]] The vehicle is the stock x500

### F. Project
- 31 Spend against the cap

### G. Label rule and real back views (added from 16:59 the same day)
- [[projects/drone/findings/finding-032-the-label-rule-gives-the-same|32]] The label rule gives the same plain blue back two labels
- [[projects/drone/findings/finding-033-relabelling-the-look-alike-backs-helps|33]] Relabelling the look-alike backs helps on crops, does not fix the real backs, and brings wrong locks on the video test
- [[projects/drone/findings/finding-034-most-real-back-view-failures-are|34]] Most real back-view failures are in the video filmed through hazy glass, and they fall when the print is larger in the input
- [[projects/drone/findings/finding-035-a-larger-classifier-input-helps-a|35]] A larger classifier input helps a little on crops and not at all on the video test; 192 px is the best of the sizes tried

### H. Simulation: start-up fix, slow follow and phase 6 again (added 21:30 the same day)
Flown 17:13-19:16 with node build `~/build/shirt_node_f` (`SIM_PLAN` phase 8A, written up in `docs/SIM_SETUP.md`, phase 8A); scored 21:23. Pi speed imitated on the PC (`vision_min_period_s=0.13 vision_extra_delay_s=0.2`) except the phase 6 re-run. Saved outputs: `tools/audit/results/2026-12-08/sim_*.txt`; raw logs in `sim/flights/phase8A_2026-12-08/` (git-ignored).

- [[projects/drone/findings/finding-036-start-ups-0-3-or-more-off|36]] Start-ups 0.3 or more off centre, without the turn correction
- [[projects/drone/findings/finding-037-the-same-with-the-turn-correction|37]] The same with the turn correction
- [[projects/drone/findings/finding-038-slow-follow-shirt-follow-5-runs|38]] Slow follow, `shirt_follow`, 5 runs of 3 minutes
- [[projects/drone/findings/finding-039-the-same-strict-centring-finding-5s|39]] The same, strict centring (finding 5's readings)
- [[projects/drone/findings/finding-040-follow-sets-before-the-last-fixes|40]] Follow sets before the last fixes
- [[projects/drone/findings/finding-041-phase-6-again-with-the-changes|41]] Phase 6 again with the changes, drawing on the card
- [[projects/drone/findings/finding-042-the-same-strict-centring|42]] The same, strict centring
- [[projects/drone/findings/finding-043-phase-6-with-software-drawing-server|43]] Phase 6 with software drawing (`--server-software`)

### I. Lock rule, render speed and the Pi (added 22:10 the same day)
- [[projects/drone/findings/finding-044-a-lock-rule-that-holds-back|44]] A lock rule that holds back views without wrong locks exists, in replay
- [[projects/drone/findings/finding-045-renders-are-1-1-to-12-times|45]] Renders are 1.1 to 12 times faster per still with three speed options
- [[projects/drone/findings/finding-046-on-the-pi-a-192-px|46]] On the Pi, a 192 px classifier costs about 10 ms more per tracked person than 128 px
- [[projects/drone/findings/finding-047-version-3-1s-owed-checks-near-copies|47]] Version 3.1's owed checks: near copies pass, the label audit fails, the learning curve still rises
- [[projects/drone/findings/finding-048-the-version-3-2-generator-renders-all|48]] The version 3.2 generator renders all ten places
- [[projects/drone/findings/finding-049-a-person-detector-fine-tuned-on|49]] A person detector fine-tuned on renders finds the far and fogged target at the Pi's 320 px
- [[projects/drone/findings/finding-050-the-whole-chain-at-the-pis|50]] The whole chain at the Pi's 320 px passes the video test once in three seeds
- [[projects/drone/findings/finding-051-the-models-sleeve-lettering-is-the|51]] The model's sleeve lettering is the right height but a fifth too short along the sleeve
- [[projects/drone/findings/finding-052-in-gazebo-the-per-second-lock|52]] In Gazebo the per-second lock rule follows the wrong person after a tracker swap, so it does not replace the node's rule
- [[projects/drone/findings/finding-053-a-crossing-check-cuts-the-per|53]] A crossing check cuts the per-second rule's wrong follows from 5-6 s to 1.3-1.8 s, still not enough to beat the node's rule
- [[projects/drone/findings/finding-054-version-3-2-beats-version-3-1-on|54]] Version 3.2 beats version 3.1 on its own test and on safety, not on the plain look-alike
- [[projects/drone/findings/finding-055-batch-a-of-version-3-2-fills|55]] Batch `a` of version 3.2 fills the grid but no cell, and few back views, reach 30 target crops
- [[projects/drone/findings/finding-056-version-3-3s-generator-renders-in-all|56]] Version 3.3's generator renders in all 13 places
- [[projects/drone/findings/finding-057-the-whole-chain-at-320-px|57]] The whole chain at 320 px with version 3.2 classifiers: back views held in every seed under the per-second rule
- [[projects/drone/findings/finding-058-the-plain-look-alikes-accepts-in|58]] The plain look-alike's accepts in version 3.2 are not a label-scaling fault
- [[projects/drone/findings/finding-059-at-192-px-version-3-2-is|59]] At 192 px version 3.2 is better than at 128 px on nearly every measure
- [[projects/drone/findings/finding-060-on-the-video-test-version-3-2|60]] On the video test version 3.2 holds every back view at 1280 px, as version 3.1 did
- [[projects/drone/findings/finding-061-version-3-2s-person-detector-matches-version|61]] Version 3.2's person detector matches version 3.1's; its label audit still fails
- [[projects/drone/findings/finding-062-the-amd-card-renders-the-data|62]] The AMD card renders the data stills; it helps most where there is no dense grass
- [[projects/drone/findings/finding-063-at-192-px-the-whole-chain|63]] At 192 px the whole chain at 320 px holds back views but no seed passes all five marks
- [[projects/drone/findings/finding-064-version-3-2-at-a-pilots-size|64]] Version 3.2 at a pilot's size is the line a version 3.3 pilot has to beat, and shows what the full batch bought
- [[projects/drone/findings/finding-065-adding-the-amd-card-or-a|65]] Adding the AMD card or a third process to the renders gains 7-15%; the RTX card is the limit
- [[projects/drone/findings/finding-066-every-motion-capture-posed-person-has|66]] Every motion-capture-posed person has the head tipped back about 20 degrees
- [[projects/drone/findings/finding-067-amd-hardware-ray-tracing-speeds-the|67]] AMD hardware ray tracing speeds the AMD card up 10-35% in tree places and is no further from the RTX card's images than plain HIP
- [[projects/drone/findings/finding-068-gazebo-draws-on-the-amd-card|68]] Gazebo draws on the AMD card, so AMD renders share the simulator's card
- [[projects/drone/findings/finding-069-version-3-3s-pilot-does-not-beat|69]] Version 3.3's pilot does not beat version 3.2 at the same size by more than the spread between seeds
- [[projects/drone/findings/finding-070-from-behind-the-label-rule-calls|70]] From behind the label rule calls readable what the classifier cannot read; a higher threshold for back views helps the lock
- [[projects/drone/findings/finding-071-distance-changes-how-well-side-views|71]] Distance changes how well side views are read; the angle decides back views
- [[projects/drone/findings/finding-072-the-label-audits-flagged-crops-are|72]] The label audit's flagged crops are the far, small and back-view ones, not the bad-weather ones
- [[projects/drone/findings/finding-073-the-sleeve-outline-does-not-reach|73]] The sleeve outline does not reach 0.9 with the settings the model has
- [[projects/drone/findings/finding-074-the-sleeve-score-of-0-885-is|74]] The sleeve score of 0.885 is as close as one photo of the shirt's sleeve is to the others
- [[projects/drone/findings/finding-075-the-training-stills-hold-few-views|75]] The training stills hold few views from where the drone actually follows
- [[projects/drone/findings/finding-076-the-render-work-and-the-simulator|76]] The render work and the simulator work collide on shared resources and learn each other's fixes late; they should share interfaces, not merge
- [[projects/drone/findings/finding-077-a-blanket-size-floor-on-firm|77]] A blanket size floor on firm labels costs readable front views at distance; candidate 4 is not adopted as it stands
- [[projects/drone/findings/finding-078-a-size-floor-for-side-views|78]] A size floor for side views only is level with the back-view rule alone once thresholds are matched; candidate 4 is closed
- [[projects/drone/findings/finding-079-in-closed-loop-with-the-people|79]] In closed loop with the people ported from the renders and the Pi's own models, every run loses the lock at the target's first back view; the ported people's forward lean is fixed
- [[projects/drone/findings/finding-080-the-simulated-drone-camera-is-not|80]] The simulated drone camera is not the AI Camera, and the view angle, not the height, decides back views
- [[projects/drone/findings/finding-081-one-profile-for-the-camera-the|81]] One profile for the camera, the heights and the follow distance; the follow flown down the rungs toward the owner's goal of 2 m behind at 2 m up
Finding 28 ("nothing has moved sideways or forward") now holds for the real aircraft only: forward motion has flown in simulation (38). Not tested yet: wind, a target that runs, uneven ground, a real camera's lens and mounting angle. Finding 5 still applies to `score_vision.py`, whose "worst" column printed 0.25 in every run of 41; the strict readings (39, 42) are from `tools/audit/score_strict.py`.


## Record of the data and model findings
When each figure was measured and where its output is kept is in each finding's own page, under "Record" (times are local, UTC-5; saved outputs are under `tools/audit/results/<date>/`).

## What held up
- **Splits, version 3.1 batch `a`:** no train or val row from a test-only scene or held-out sky; no still in two splits; no crop missing; no crop with identical content in two splits; the training view matches the index; every count matches the manifest (431 / 1,986 / 452 train, 44 / 226 / 51 val, 107 / 561 / 159 test).
- **Classifier numbers:** the saved models reproduce every figure checked in [[references/drone-data-versions]].
- **Simulation numbers:** 106 crossings with no switch, 41 of 41 hides, 12 of 12 back views in truth mode, 96 of 102 and 169 of 169 on the Pi, and 234-251 ms all reproduce from the raw logs. No ground truth reaches the vision path in the detector runs.
- **Rendered files:** all 12,100 stills, frames and identification images of version 3.1 batch `a` and video test set 1 open, and none of the sampled ones is blank.
- **Records:** withdrawn batches, excluded stills, weak clips and failed sets are all written down.

## Suggested order
1. Commit the working tree, add a remote, ignore the zip. (Committed and ignored on 2026-12-08; the remote is still to add.)
2. Fix the classifier crop in the node, add a loop watchdog and a guard on `auto_takeoff`.
3. Score the video clips with the node's own lock code (`vision_replay` reads recorded video), then settle the evidence cap against how the classifier answers on real back views.
4. Put the shirt, and a look-alike without the print, on Gazebo figures so the classifier can fly a closed loop (`docs/SIM_PLAN.md`, phase 10 step 7).
5. Film other people and a second day before rendering more; label the real videos per frame. (Withdrawn the same evening at the owner's direction: no plan waits on new footage. The work goes into the Blender people, scenes and camera instead; see the vision track of `docs/STAGED_PLAN.md`.)
6. Score every new model at 320 px as well, or decide the detector size from the distance the follow needs.

## How to re-run the checks
From the repo root, in Windows Python unless marked. Outputs go to `sim/shirt_render/runs/audit/` and `sim/flights/audit/` (both git-ignored). `record.py` runs the data and model checks in one go and keeps what each printed, with its run time, in `tools/audit/results/<date>/` (in git).

| Check | Command | What it showed on 2026-12-08 |
|---|---|---|
| All data and model checks, recorded | `python -I tools/audit/record.py` | eight outputs in `tools/audit/results/2026-12-08/` (about 90 s) |
| Splits and leaks | `python -I tools/audit/data_splits.py` | every leak count 0 |
| Rendered files open | `python -I tools/audit/render_integrity.py` | 12,100 files, 0 problems |
| Saved models re-scored | `python -I tools/audit/classifier_rescore.py score` | matches the reported figures |
| Run-to-run spread | `python -I tools/audit/classifier_rescore.py train 1 2 3 4 5` | the table in finding 21 (about 6 minutes) |
| Quality-spec limits | `python -I tools/audit/classifier_spec_limits.py` | finding 22 |
| Node crop against training crop | `python -I tools/audit/classifier_crop_check.py` | finding 11 |
| Labels of back views by person | `python -I tools/audit/label_rule_backs.py` | finding 32 |
| Label-rule test | `python -I tools/audit/relabel_backs.py build`, then `train 1 2 3 4 5`, then `python -I tools/audit/record.py relabel_backs` | finding 33 (about 7 minutes) |
| Real crops by video and crop | `python -I tools/audit/record.py real_backs_breakdown` | finding 34 |
| Label-rule test on the video test | `bash tools/audit/relabel_video.sh`, then `python -I tools/audit/record.py relabel_video` | finding 33 (about 45 minutes) |
| Input-size test | `python -I tools/audit/input_size.py train 160 192 224`, then `python -I tools/audit/record.py input_size` | finding 35 (about 30 minutes) |
| Input size on the video test | `bash tools/audit/size_video.sh 192`, then `python -I tools/audit/lock_table.py video_relabel video_size192` | finding 35 |
| Lock rule replay | `python -I tools/audit/lock_replay.py`, then `lock_detail.py v31a_det1280` | finding 4 |
| Video test at 320 px | in `sim/shirt_render`: `python video_eval.py oracle synthetic_data/videotest_v1_2026-12-05_first_set runs/audit/oracle_det320 --imgsz 320` (and with `runs/cls_v3.1_a/cls/weights/best.pt`) | finding 9 |
| Node unit tests (WSL) | `bash tools/audit/node_unit_tests.sh` | 46 tests, 567 checks, 0 failed |
| Simulation recompute (WSL) | `python3 -I tools/audit/sim_recheck.py`, `sim_recheck2.py`, `sim_recheck3.py` | findings 5, 6 and 8; reads `~/node_logs` |

## Limits of this audit
- The lock replay and the crop check are Python stand-ins for the node's behaviour; the node itself was not run with the classifier.
- Six trainings show the spread from the seed only, on one small batch.
- The loop-gain figure in finding 27 and the effect of the items in finding 17 are estimates or untested.
- The docs were being reorganised the same morning; paths are as they stood at noon.

## Related
- [[references/drone-data-versions]]
- [[references/drone-video-test-standard]]
- [[references/drone-training-data-quality]]
- [[references/drone-simulation-and-pi-setup]]
- [[references/drone-forest-simulation-and-gps]]
