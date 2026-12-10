# Audit results, 2026-12-08

Saved outputs behind the findings in `wiki/synthesis/drone-audit-2026-12-08.md`. Times are local (UTC-5). The working tree was the last commit `7399481` (2026-12-05) plus the uncommitted work of 2026-12-05 to 2026-12-08.

## Written by `python -I tools/audit/record.py`
Each file starts with its command, start and end time and exit status, then everything the check printed.

| File | What it checks | Run |
|---|---|---|
| `data_splits.txt` | version 3.1 batch `a`: rows by scene, sky and split, leak counts, crop counts, test targets by weather | 16:37:36 |
| `render_integrity.txt` | every rendered still, identification image and video-test frame opens | 16:37:37 to 16:38:24 |
| `classifier_rescore.txt` | the saved version 3.1 and version 1 models on the real crops by view and on the version 3.1 test split | 16:38:24 |
| `classifier_spec_limits.txt` | the saved version 3.1 model against the limits in `docs/DATA_QUALITY_SPEC.md` point 8, wrong accepts by look-alike, back views | 16:40:58 |
| `classifier_crop_check.txt` | the training crop against the node's centre crop on the same crops | 16:38:44 |
| `lock_replay.txt`, `lock_detail.txt` | saved video-test runs replayed with the node's evidence cap and takeover rule | 16:38:53 |
| `label_rule_backs.txt` | labels of back views by who the person is, the target's label by heading, and the saved model's answers for each group | 17:14:34 (first run 16:59:21; after commit `2354f94`) |
| `relabel_backs.txt` | label-rule test: five seeds of recipe `cls_v3.1_a_backs_ct` (look-alike backs filed under "can't tell") against the five baseline seeds, scored the same way | 17:14:40 (trainings 17:07 to 17:14) |
| `relabel_video.txt` | the ten baseline and relabelled seed models on video test set 1 (detector at 1280 px), each replayed with the video test's own lock rule, the node's cap and frame weight, and the node's takeover rule | 17:59:45 (runs 17:14 to 17:59) |
| `input_size.txt` | the version 3.1 recipe trained at 160, 192 and 224 px, five seeds each, against the 128 px baseline seeds: the test split by view, look-alike and crop size, and the reference clips | 17:59:45 (trainings 17:29 to 17:59) |
| `size_video.txt` | the five 192 px models on video test set 1 (detector at 1280 px) beside the baseline and relabelled 128 px models, under the three lock rules | 18:16:54 (runs 18:01 to 18:16) |
| `real_backs_breakdown.txt` | answers on the real target crops by video, view and size over the saved model and the ten seed models; the saved model with the padded square and with the node's centre crop | 17:16:18 |

These checks were first run between 11:12 and 11:20 the same day and printed the same figures.

## From the morning runs (`earlier_runs/`)
Copies of outputs that take longer to produce and were not run again. Times are when each file was written.

| File | What it is | Written |
|---|---|---|
| `seed1.json` to `seed5.json` | five more trainings of recipe `cls_v3.1_a` (`classifier_rescore.py train 1 2 3 4 5`), each scored like the saved model. The weights path in each file was replaced with a note; the weights were not kept. | 11:15 to 11:20 |
| `video_test_320px_oracle_summary.json` | video test set 1 with perfect labels and the detector at 320 px (`video_eval.py oracle ... --imgsz 320`) | 11:22 |
| `video_test_320px_v31a_summary.json` | the same with the saved version 3.1 classifier | 11:25 |
| `sim_recheck_out.txt` | recompute of the phase 6 to 8 Gazebo runs from the raw logs in WSL `~/node_logs` (`sim_recheck.py`) | 11:19 |

The full per-frame outputs of the 320 px runs are in `sim/shirt_render/runs/audit/` (git-ignored).

## Simulation tests, phase 8A and phase 6 again (flown 17:13 to 19:16, scored 21:23)
Written by a shell loop in the same format as `record.py` (command, start and end time, last commit, exit status, output). The flights ran earlier the same evening with node build `~/build/shirt_node_f`; the run times are in each log name (`run_YYYYmmdd_HHMMSS`). The raw logs (node CSV, vision CSV, node output) are copied to `sim/flights/phase8A_2026-12-08/` (git-ignored, 29 MB) and remain in WSL `~/node_logs`.

| File | What it scores | Flown |
|---|---|---|
| `sim_phase8a_startup_before.txt` | 12 start-ups without the turn correction, Pi speed imitated (`tools/score_startup.py`) | 17:13-17:19 |
| `sim_phase8a_startup_after.txt` | 12 start-ups with the turn correction | 17:19-17:25 |
| `sim_phase8a_follow.txt` | the 5 slow follows that passed (`tools/score_follow.py`), then the strict centring readings (`tools/audit/score_strict.py`) | 18:12-18:30 |
| `sim_phase8a_follow_failed_sets.txt` | the earlier follow sets, each stopped after a failure that led to a fix | 17:28-18:11 |
| `sim_phase6_again.txt` | the phase 6 test again with the changes, drawing on the graphics card (`tools/score_vision.py`), then the strict readings | 18:50-19:16 |
| `sim_phase6_software_drawing.txt` | the stopped attempt with software drawing (0.69-0.79 of real time) | 18:47-18:49 |
| (not scored here) `sim/flights/phase8A_2026-12-08/follow_rec/` | one more follow, recorded (`record_video`) and drawn with `tools/overlay_run.py --truth --node`: pass, 133 m flown, distance 9.7 m median (6.9-12.8), range error 0.12 m, no switch; `follow_overlay.mp4` (git-ignored) | 21:32-21:36 |
