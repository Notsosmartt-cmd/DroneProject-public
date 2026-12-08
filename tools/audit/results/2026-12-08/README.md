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
