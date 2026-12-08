# Simulated video tests: plan and standard

Rendered video clips with exact per-frame truth, used to test the whole tracking chain (person detector, tracker, shirt classifier, lock and remember) and to compare every model and data version on the same clips. Decided 2026-12-04 as a standard for every data version (`docs/DATA_QUALITY_SPEC.md` point 11; storage rules in `docs/DATA_POOLS.md`). Why and what it measures: `wiki/references/drone-video-test-standard.md`. Steps are ordered, each with a pass mark; figures marked "estimate" are not measured.

## What the clips are for, and what not
- **For testing:** time to lock on, holding the lock while the target faces away, no lock on look-alikes, recovery after the target is hidden, identity switches, and per-frame classifier results by view and weather. Stills cannot measure these.
- **Not for training by default.** Neighbouring frames are near copies, so a clip costs as much to render as hundreds of stills but adds the variety of a few. If frames are ever used for training, they come from a separate clip set in training scenes, at most one frame per second, in a pool of their own, never from the test clips.
- **Where they sit:** between the stills (single images) and the Gazebo flight simulation (closed loop, simple figures). The camera follows a scripted path; it does not react to the tracker. Real video (the window footage now, flight footage later) is scored by the same runner and decides in the end.

## Tools on this PC (checked 2026-12-04)
Blender 5.3 with MPFB 2.0.18 and the people, weather and identification-pass code of the stills (`env_render.py`, `weather.py`, `env_common.id_pass` with its fix and `check_id_pass.py`); the Bandai Namco motion clips (`sources/downloads/bandai_motion`, BVH); ffmpeg (`C:\ffmpeg\bin`); Ultralytics 8.3.228 with ByteTrack and BoT-SORT built in; `yolo11n.pt` and its NCNN export.

## Steps

1. **Continuous motion.** Extend `mocap_poses.py` to export whole clips: every frame's joint positions plus the hips' path over the ground (now it keeps single poses with the hips at the origin). In `people.py`, play a clip frame by frame and move the person along a scripted ground path (straight, curve, stop, turn), blending the clip's own walking path into it, and keep the feet on the ground.
   - Pass: a test clip of one person walking, turning and standing renders with no jumps between frames, and a planted foot's toe moves no more than 1.5 cm per step beyond what the motion data itself shows (the toe tip moves 3.5-5 cm per step in the source clips as the foot rolls from heel to toe; a flat 5 cm mark was first planned).
2. **Clip scenarios as files.** One JSON per clip (`scenario.json`): scene, frame rate, length, seed, sky and weather, the drone camera mode, and each person's body, role, clothes and path with timings. Placement is scripted, so there is no camera-spot search (in Winter Forest and Summer Garden that search is most of a still's time). First set, about 12 clips of 20-30 s at 15 frames a second:

   | Clip | What happens | What it tests |
   |---|---|---|
   | walk_away | target walks toward then away from the drone, turns, walks back | lock on, hold through the back view |
   | back_hold | target stands 20 s with their back to the drone, then turns | hold through a long "can't tell" stretch |
   | cross_same_cloth | a look-alike in the same cloth without print crosses in front of the target | no switch to the look-alike |
   | cross_blue | plain blue and navy look-alikes cross and mingle | no switch, no false lock |
   | tree_hide | target walks behind a tree or post for 2-4 s | recovery after occlusion |
   | person_hide | another person passes between target and drone | recovery, no switch |
   | group | target in a group of 4-6 with look-alikes, all walking | lock on the right person |
   | leave_return | target leaves the frame for 5 s and comes back | re-lock by the lock-on rule only |
   | no_target | look-alikes only, including the same cloth | no lock at all |
   | orbit | drone circles the standing target | every view in one clip |
   | walk_away_fog | walk_away in fog (same seed, so the same motion) | weather effect alone |
   | group_rain | group in rain | weather effect alone |

   - Pass: every scenario file loads, people never overlap (0.5 m apart at all times), and the target is in the frame for at least 70% of each clip except leave_return and no_target.
3. **Drone camera.** Modes: follow (keeps the target near the centre with a lag and limited acceleration, as the node would), hover, orbit. Height 3-8 m, distance 5-15 m, a little wobble from smooth noise. Exposure is set once at the first frame and then adapts slowly, as a real camera does. Motion blur comes from the renderer's own camera motion, not from the stills' post effect.
   - Pass: camera speed and acceleration stay within what the QAV250 can do in a gentle follow (estimate: 3 m/s, 2 m/s^2); no frame jumps.
4. **Render and label every frame.** A clip renderer (`env_video.py`) writes per frame the image, the identification pass, and a record of every person: identity, role, visible box, visible pixels, print-bearing area, print at 128 px, fog transmittance, heading to the camera, and the label by the version's rule (target / not target / can't tell). It then encodes the frames to H.264 with ffmpeg (CRF 18) for playback; tests read the frames, not the video file. Renders run through `render_queue.py`-style short runs (a clip is cut into frame ranges).
   - Pass: `check_id_pass.py` passes; for each clip, 10 frames spread through it are looked at by eye with their labels drawn on (fronts show the heart, backs a plain back); a person's identity never changes between frames.
5. **Pool and storage.** A video test set is a pool of its own, registered in `data_pools.json` with kind `video`, allowed for test only: `sim/shirt_render/synthetic_data/videotest_v1_<date>_<what>/clips/<clip>/` holding `scenario.json`, `frames/frame_NNNNN.png`, `id/id_NNNNN.png`, `truth.json` (per-frame records), `clip.mp4`, and a `clip.json` record (generator, seed, render times). Scored clips use the test-only scenes (Desert Highway, Summer Garden, Winter Forest) and held-out skies; a small control set in City (a training scene) shows how much a seen scene helps. Records go into git, frames and video stay local. A changed clip generator makes a new video set version; old sets are kept so earlier results stay comparable.
   - Pass: `pools.py` refuses the set in train and val; the set's manifest lists every clip with its frame count and render time.
6. **The test runner.** `video_eval.py MODEL VIDEO_SET` runs, per frame: the stock person detector (at the Pi's input size, 320 or 416, and at 640), the tracker (Ultralytics ByteTrack), the shirt classifier on each track's crop, and the lock-and-remember logic of `docs/SIM_PLAN.md` Phase 6 (evidence score, lock on at +4 with no rival over +2, keep through "can't tell", drop at -3 or a lost track, gaps re-associated within `lost_stop_s`). It can also run at the Pi's frame rate (every third frame at 15 fps gives 5 fps). Outputs per clip: metrics, a per-frame log, and an overlay video (boxes, track numbers, scores, lock state).
   - Pass: with the truth labels fed in place of the classifier (an oracle run), the runner scores perfectly on every clip; with the real models it runs all clips without error.
7. **Measures (per clip and over the set).**
   - time from the target's first clear front view to lock on;
   - share of target-visible frames locked on the target, and the same within facing-away stretches;
   - wrong-lock events (lock on anyone else) and their total seconds; any lock in no_target;
   - target identity switches and lost-track gaps;
   - time to re-lock after occlusion or leaving the frame;
   - per-frame classifier results (target / not target / can't tell against the rule's labels) by view, distance and weather, and detector recall of the target.
   - Starting pass marks (to be set from the first runs, then fixed for every later version): no wrong lock in no_target; at most one wrong-lock event across the set; lock within 3 s of a clear front view; lock kept through at least 90% of facing-away stretches up to 20 s; re-lock within 2 s after an occlusion ends.
8. **Standard for every data version.** Every model trained from a data version is scored on the current video set by `video_eval.py`, at the Pi's input size and frame rate and at full rate; the results go into the model table in `wiki/references/drone-data-versions.md` next to the real crops and the solo grid. The video set stays unchanged between data versions; when it must change, the new set is a new version and the last model is scored on both.
9. **Real video through the same runner.** Label the real window videos and later flight footage per frame (by eye, same three labels and identities) so the same measures come out for real footage.

## Order of work
Steps 1-3 can be built while stills render; step 4 needs the PC's renderer (after the current batch). A first clip (walk_away in Desert Highway) goes through steps 1-7 before the rest of the set is rendered. Render cost, estimate: test-only scenes without the spot search at 8-15 s a frame; 12 clips x 25 s x 15 fps = 4,500 frames, about 4-6 hours with three processes.

## Progress
- **Steps 1-3 built and checked (2026-12-04).** `motion_clips.py` exports 76 walking clips (in place, seamless loops: median pose mismatch at the seam 1.7 cm; natural speeds 1.1-1.5 m/s) and a fixed sample of 150 standing and gesture clips to `out/motion_clips.json` (15.6 MB). `video_motion.py` (no Blender) plays them along scripted paths, scaling strides by the person's leg length over the actor's (0.81 against 0.75 m for the test body), blending between clips over 0.4 s, turning at up to 150 degrees a second, with people yielding to each other (no step that brings someone within 0.75 m of another and closer); it also plans the drone camera (follow, hover with tracking or fixed aim, orbit). `scenarios/videotest_v1/` holds the 12 first-set scenarios and their format; `scenario_check.py` passes all 12 (people at least 0.71 m apart, target in frame 100% except leave_return at 58%, camera at most 1.7 m/s and 0.9 m/s^2). `video_check.py` measured planted-toe movement on the posed MPFB skeleton: median 4.4 cm (walk_away), 5.6 cm (cross_same_cloth), 5.9 cm (group) per step, against 3.5-5.2 cm in the source clip data (heel-to-toe roll), so within about 1 cm of the source; a 12 s test video at 640 x 360 showed standing, turning, walking away with the plain back and gestures as intended, with the camera keeping the target centred.
- **Known limits:** a person who yields keeps their walking clip playing while waiting, so feet slide for those frames (to fix in step 4 with a short blend to standing); standing clips include hand-raising and waving gestures; the scenario frame is not yet placed in the real scenes (step 4 finds a spot where every path and the camera fit).
- **Step 4 built and the first clip rendered (2026-12-05).** `env_video.py` renders a scenario in two stages.
  - **`--plan`:** searches the scene for a place and turn where every path point, prop and camera position fits (ground under the paths, no walls, the camera clear of obstacles with the watched person in sight). It draws a held-out sky and the people's looks, sets the weather, and meters exposure every 2 s, writing `plan.json`.
  - **`--frames START COUNT`:** renders frames, the identification pass and per-frame truth into `truth_part_*.json`.

  The stills' cast, cloth, roles, weather and identification pass are reused. Differences from the stills:
  - Exposure follows the meter readings with a 1 s lag.
  - Motion blur comes from Cycles, keyed from the camera's movement over a shutter of 0.15 of a frame (1/100 s).
  - There is no baked-in noise or JPEG.
  - Rain streaks are drawn anew each frame.

  `video_queue.py` runs plans and frame ranges with several processes, with the same retry and frozen-run watchdog as `render_queue.py`. `video_finish.py` joins the parts into `truth.json`, checks that no frame is missing and that no identity changes, encodes `clip.mp4` (H.264, CRF 18) and draws `check_sheet.jpg`. The set is registered as pool `videotest_v1` (kind video, test only) at `synthetic_data/videotest_v1_2026-12-05_first_set`. `check_id_pass.py` passes.
- **First clip, walk_away (Desert Highway, clear, held-out sky rural_asphalt_road):** 375 frames rendered in 15 minutes with three processes.
  - Per frame and process: 5.8 s median. Plan step: 82 placement attempts, about 1 minute.
  - Labels: 242 frames target, 133 can't tell.
  - Checked by eye on the 10-frame sheet: fronts show the heart and are labelled target; walking away with the plain back is can't tell; standing with the back turned and arms out shows the sleeve lettering and is labelled target.
  - The target is 8.6-12.5 m from the camera, near the centre throughout. Shutter blur at most 0.8 px. Exposure 0.28-0.74 stops, changing smoothly.
  - Labels flick between target and can't tell for a few frames near the print threshold (frames 138-141). That is real at the frame level; the runner's measures must allow for it.
- **Found while testing:** one Blender crash (no crash report) after frame 24 of a 60-frame test run. Rerunning from frame 25 finished. It did not recur in the full clip's 7 runs.
- **Still open from steps 1-3:** a yielding person still slides while waiting (the blend to standing is not built). It matters in the crossing and group clips.
- **Estimate for the whole set:** about 4,300 frames, 3-5 hours with three processes. The Summer Garden and Winter Forest frames will be slower than Desert Highway (estimate).
- **Waiting pedestrians fixed (2026-12-05):** a blocked walker first steps around (35 or 70 degrees to either side, if that way is clear and still gets nearer the goal). If that is blocked too, they switch to a standing clip after 3 frames and walk on when the way clears.
  - Before the fix, the group scenario deadlocked: the target and g1 met head-on and walked on the spot for 190 and 199 frames.
  - Now every person in the group finishes their route.
  - Scenarios without yielding plan exactly as before (checked by hash), so the rendered walk_away stays valid. All 12 pass `scenario_check.py`.
- **Step 6 built (2026-12-05), `video_eval.py`.**
  - **Pipeline per frame:** stock detector (yolo11n, people) and Ultralytics ByteTrack (lost tracks kept 3 s), then classifier on each track's square crop, then the Phase 6 evidence score and lock rule.
  - **Modes:** `oracle` gives the truth label as confident scores; `--boxes truth` replaces detector and tracker with the true boxes and identities; `--stride 3` runs at the Pi's 5 fps.
  - **Outputs:** per clip `metrics.json`, `log.csv`, `frames.json` and an optional `overlay.mp4`; a set `summary.json` with the starting pass marks.
  - **Setup notes:** ByteTrack's assignment step runs on SciPy, because the `lap` package is not installed (same result as Ultralytics' own SciPy path). Truth matching uses IoU >= 0.3: at 0.5 the target went unmatched on a wet road, where the detector's box takes in the reflection.
- **Runner check on walk_away:** with oracle labels and true boxes it locks on in the second frame (0.07 s; two confident frames are needed to reach +4) and holds through every back-view frame with no wrong lock.
- **walk_away with the real detector at 640 px:** the target is locked 76% of visible frames, the same for oracle labels, the v1 model and the v3.1 model (one person, so the classifier hardly matters). Two causes:
  - **Tracker ID switch:** at 13.6 s ByteTrack gave the target a new track number, and the lock waited the full 3 s on the lost track before taking the new one.
  - **Detector misses at 640 px:** from 22.2 s the stock detector at 640 px found nothing on a standing, front-facing target about 180 px tall, even at 5% confidence. At 1280 px it found them at 52-80%.

  The Pi runs 320-416 px, so detector size is now scored as well. A person-shaped dry patch on the wet road is detected as a person at up to 76% confidence (a fair background test for the classifier).
- **The whole first set rendered (2026-12-05):** 12 clips, 4,590 frames at 1536 x 864.
  - **Cost:** 10.9 hours of render-process time, 9.6 GB.
  - **Frame times (median, per frame per process):** Desert Highway 4.7-7.3 s, Summer Garden 6.6-12.0 s, Winter Forest 15.9 s.
  - **Checks:** every clip passed `video_finish.py` (no frame missing, no identity change) and its 10-frame check sheet was looked at.
  - **Crashes:** the PC crashed four times during the work, and Blender often. Two crash-damaged records and their frames were rendered again.
  - **Placement crashes:** placement searches crashed at the same point in `scene.ray_cast`. Searches now resume from saved progress and plans retry up to 4 times. group_rain started its search where group's identical search had ended.
- **Weak spots of set 1 (keep for comparison, fix in set 2):**
  - **person_hide:** the passer never covers more than 70% of the target. From 6 m up, a passer does not hide a person.
  - **tree_hide:** the 0.7 m post hides the target almost fully for only 0.3 s, against 2-4 s planned.

  So re-lock after hiding is really tested only by leave_return: 9.7 s out of frame.
  - **Dark fog:** walk_away_fog and group_rain use the held-out sky tiergarten, whose horizon is trees. The fog colour comes out near black-brown (the version 3.1 weather fault).
- **Measures corrected while scoring:**
  - A lock on the target's own track whose box coasts or briefly matches nobody (the target half out of frame, a box taking in a reflection) counts as held, not as a wrong lock.
  - Back-view frames count only while the lock is owed (not after the target was gone longer than 3 s).
  - `video_eval.py --remeasure` recomputes saved runs.
- **First results (2026-12-05, `runs/video_eval_2026-12-05/compare.md`):** see the wiki page `references/drone-video-test-standard.md`.
- **Next:** set 2 with real occluders (a wall or hedge the target stops behind), fixed fog colour, and a 1-2 s blend for the label flicker. Label the real window videos per frame (step 9).




