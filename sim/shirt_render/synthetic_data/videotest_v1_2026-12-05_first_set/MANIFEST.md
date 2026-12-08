# Video test set: videotest_v1_2026-12-05_first_set

Simulated video test set 1 (`docs/VIDEO_TEST_PLAN.md`), rendered 2026-12-05 by `env_video.py` and `video_queue.py` from `scenarios/videotest_v1`. It is test only (pool `videotest_v1`, kind video). Never train on it. Per-frame truth is in `clips/<clip>/truth.json`, with labels by the version 3.1 label rule. Each clip also has `plan.json` (placement, sky, weather, exposure, ground heights), `clip.json`, `clip.mp4` and `check_sheet.jpg`. Frames, identification images and videos stay local. Records go into git.

Scored with `video_eval.py`; first results in `runs/video_eval_2026-12-05/compare.md` and the wiki page `references/drone-video-test-standard.md`.

| Clip | Scene | Weather | Sky (held out) | Frames | s per frame (median, per process) | Render hours | What it tests |
|---|---|---|---|---|---|---|---|
| back_hold | summer_garden | clear | tiergarten | 420 | 10.11 | 1.24 | target stands 20 s with the back to the drone, then turns: hold through a long can't-tell stretch |
| cross_blue | summer_garden | clear | autumn_park | 360 | 12.04 | 1.22 | plain blue, navy and blue short-sleeve look-alikes cross and mingle: no switch, no false lock |
| cross_same_cloth | desert_highway | clear | rural_asphalt_road | 360 | 7.3 | 0.73 | a look-alike in the same cloth without print crosses in front of and behind the target: no switch |
| group | summer_garden | clear | autumn_park | 390 | 7.8 | 0.91 | target walking in a group of five with look-alikes: lock on the right person |
| group_rain | summer_garden | rain | tiergarten | 390 | 6.63 | 0.74 | group in rain: same seed and motion, weather effect alone |
| leave_return | desert_highway | clear | autumn_park | 390 | 7.22 | 0.78 | target leaves the frame for about 5 s and comes back: re-lock only by the lock-on rule |
| no_target | summer_garden | clear | tiergarten | 360 | 9.63 | 1.0 | look-alikes only, including the same cloth without print: no lock at all |
| orbit | desert_highway | clear | tiergarten | 450 | 4.7 | 0.63 | drone circles the standing target: every view in one clip |
| person_hide | desert_highway | clear | rural_asphalt_road | 360 | 6.79 | 0.66 | another person passes between target and drone twice: recovery, no switch |
| tree_hide | winter_forest | clear | autumn_park | 360 | 15.95 | 1.67 | target walks behind a post for 2-4 s: recovery after occlusion |
| walk_away | desert_highway | clear | rural_asphalt_road | 375 | 5.83 | 0.65 | target walks away from the drone, turns, walks back: lock on, hold through the back view |
| walk_away_fog | desert_highway | fog | tiergarten | 375 | 6.18 | 0.63 | walk_away in fog: same seed and motion, weather effect alone |

Known weak spots (fix in set 2):
- **Hiding clips:** person_hide never covers more than 70% of the target, and tree_hide's post hides it almost fully for only 0.3 s. Re-lock after hiding is really tested only by leave_return (9.7 s out of frame).
- **Dark fog:** walk_away_fog and group_rain use the held-out sky tiergarten, whose horizon is trees, so the fog colour is near black-brown (version 3.1 weather fault, see the 3.1 pool record).
- **Label flicker:** labels flick between target and can't tell for a few frames near the print threshold.

Render history: the PC crashed four times during rendering (12:52, 12:58, 14:01, 15:42) and Blender crashed often (logs in `logs/`). Records damaged by the crashes were moved to `logs/crash_*` and their frames rendered again. Every clip then passed `video_finish.py` (no frame missing, no identity change).
