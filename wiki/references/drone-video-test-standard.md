---
title: >-
  Simulated video tests: the standard every shirt data version is scored on
category: references
tags: [drone, synthetic-data, video, tracking, evaluation, standard]
sources:
  - "local: docs/VIDEO_TEST_PLAN.md"
  - "local: docs/SIM_PLAN.md (Phase 6 lock and remember)"
created: 2026-12-04T00:00:00Z
updated: 2026-12-04T00:00:00Z
summary: >-
  Decided 2026-12-04: rendered video clips with exact per-frame truth test the whole chain (detector, tracker, shirt classifier, lock and remember) and every data version's model is scored on the same clip set; clips are test only, not training data.
provenance:
  extracted: 0.7
  inferred: 0.25
  ambiguous: 0.05
base_confidence: 0.75
lifecycle: draft
lifecycle_changed: 2026-12-04
---

# Simulated video tests: the standard for every data version

> Decided 2026-12-04. Plan with steps and pass marks: `docs/VIDEO_TEST_PLAN.md`. Hub: [[projects/drone/drone-project-overview]]. Data versions and model results: [[references/drone-data-versions]]. Quality method: [[references/drone-training-data-quality]].

## Why
The stills test one decision: does the classifier recognise the shirt in one picture. In flight the decision is made over time: the person detector finds people, the tracker follows each one, the classifier scores each frame, and a per-track evidence score locks on and holds the lock through back views (`docs/SIM_PLAN.md`, Phase 6). What matters most, holding the lock while the target faces away and never locking on a look-alike, can only be measured on video. Rendered clips give exact truth for every frame (who is who, how much is visible, whether the print shows), so the same test can be repeated after every change and compared across versions. Weather has its own random stream in the renderer, so the same clip can be rendered clear, foggy or rainy and the effect of the weather measured alone.

## What was decided
- **Every data version's model is scored on the same video set**, next to the real crops and the solo grid, at the Pi's input size and frame rate and at full rate. Results go in the model table of [[references/drone-data-versions]].
- **The clips are test only.** Neighbouring frames are near copies: a clip costs the render time of hundreds of stills and adds the variety of a few, so stills stay the training data. Any video frames used for training would be a separate clip set in training scenes, at most one frame per second, in a pool of their own.
- **The clip set is versioned like the data:** a pool of kind `video` in `data_pools.json`, test only, scored clips in the test-only scenes and held-out skies, plus a small control set in City. A changed clip generator makes a new set; old sets are kept so results stay comparable.
- **Real video goes through the same runner** once labelled per frame (window footage now, flight footage later). It decides in the end.

## The first set (planned)
About 12 clips of 20-30 s at 15 frames a second: walking away and back, standing 20 s with the back to the drone, a look-alike in the same cloth crossing, plain blue and navy look-alikes mingling, hidden behind a tree, hidden by another person, a group with look-alikes, leaving the frame and coming back, look-alikes only (no lock allowed), the drone circling, and two of these in fog and rain. Placement is scripted, so there is no camera-spot search; render cost is estimated at 4-6 hours with three processes.

## What is measured
Time to lock on after the first clear front view; share of target-visible frames locked on the target, also within facing-away stretches; wrong-lock events and seconds; any lock in the no-target clip; identity switches; time to re-lock after occlusion; per-frame classifier results by view, distance and weather; detector recall of the target. Starting pass marks (set from the first runs, then fixed): no lock in the no-target clip, at most one wrong-lock event across the set, lock within 3 s of a clear front view, lock kept through 90% of facing-away stretches up to 20 s, re-lock within 2 s after an occlusion.

## What it needs (checked 2026-12-04)
Already on the PC: Blender with the people, weather and fixed identification-pass code; the Bandai Namco motion clips; ffmpeg; Ultralytics 8.3.228 with ByteTrack. To build: whole-clip motion with a ground path (the pose library now keeps single poses), a scripted drone camera, a clip renderer with per-frame truth, and the test runner with the Phase 6 lock logic in Python.

## Progress (2026-12-04, 2026-12-05)
Steps 1-3 of `docs/VIDEO_TEST_PLAN.md` are built and checked: whole motion clips with seamless loops (76 walking, 150 standing), playback along scripted paths with strides scaled to the person's legs and pedestrians yielding to each other, the drone camera in follow, hover and orbit modes, and the 12 first-set scenarios, all passing the scenario check (people at least 0.71 m apart, target in frame, camera within 1.7 m/s and 0.9 m/s^2). On the posed MPFB skeleton a planted toe moves 4.4-5.9 cm per step, within about 1 cm of the source motion's own heel-to-toe roll (3.5-5.2 cm), so the first planned mark (a flat 5 cm) was replaced by "within 1.5 cm of the source". A 12 s test video showed the intended standing, turning and walking away with the plain back. Rendering clips (step 4) waits for the version 3.1 still batch to finish: both need the same processor cores and memory.

**Step 4 built, first clip rendered (2026-12-05).** Two scripts render the clips: `env_video.py` and `video_queue.py`.
- **Setting up a clip:** the scenario is placed in the scene by a search (ground under every path, camera clear, target in sight). A held-out sky is drawn and exposure is metered every 2 s, then followed with a 1 s lag.
- **Each frame:** the image, the identification pass and a truth record for every person: boxes, visible pixels, print at 128 px, fog transmittance, shutter blur, heading, distance and the 3.1 label.
- **Finishing:** `video_finish.py` checks that no frame is missing and that no identity changes, encodes the video and draws a 10-frame check sheet.
- **Storage:** the set is pool `videotest_v1` (test only).

walk_away rendered in 15 minutes with three processes (375 frames at 1536 x 864, 5.8 s per frame per process): 242 frames target, 133 can't tell.
- **Checked by eye:** fronts show the heart; the plain back walking away is "can't tell"; the back with arms out shows the sleeve lettering and counts as target.
- **Borderline frames:** near the print threshold the label flicks for a few frames, so the runner's measures must allow for that.
- **Next:** the test runner (step 6) on this clip, then the other 11 clips (an estimated 3-5 hours).
- **Fixed since:** a yielding person no longer slides while waiting.

**The first set is rendered and scored (2026-12-05).** 12 clips, 4,590 frames. The runner is `video_eval.py`: stock detector, ByteTrack, classifier, then the Phase 6 lock rule. It was checked first with perfect labels and true boxes, which pass all 5 pass marks. Results are in `sim/shirt_render/runs/video_eval_2026-12-05/compare.md`.

| Detector input | Labels | Pass marks | Locked on target | Back-view hold | Wrong-lock events | Re-lock after 9.7 s away | Can't-tell frames called target | Not-target frames called target |
|---|---|---|---|---|---|---|---|---|
| 1280 px | perfect | 5/5 | 100% | 100% | 0 | 0.2 s | 0% | 0% |
| 1280 px | version 1 | 4/5 | 97% | 96% | 1 | 0.4 s | 58% | 8% |
| 1280 px | version 3.1 | **5/5** | 99% | 100% | 0 | 0.33 s | **6%** | **2%** |
| 640 px | perfect | 4/5 | 98% | 97% | 1 | 0.4 s | 0% | 0% |
| 640 px | version 1 | 3/5 | 95% | 94% | 2 | 0.67 s | 52% | 10% |
| 640 px | version 3.1 | 3/5 | 97% | 99% | 1 | 0.4 s | 7% | 3% |
| 416 px (Pi) | perfect | 4/5 | 92% | 87% | 0 | 0.47 s | 0% | 0% |
| 416 px (Pi) | version 1 | 4/5 | 89% | 86% | 1 | 0.87 s | 44% | 10% |
| 416 px (Pi) | version 3.1 | 4/5 | 92% | 85% | 0 | 0.47 s | 5% | 3% |
| 416 px, 5 fps | version 1 | 4/5 | 88% | 89% | 1 | 1.2 s | 42% | 9% |
| 416 px, 5 fps | version 3.1 | 4/5 | 93% | 93% | 1 | 1.4 s | 5% | 3% |

Reading the table:
- **The classifier:** the version 3.1 model behaves like perfect labels at every detector size. Version 1 calls the plain back "other", so it drops the lock during long back views: back_hold 38% held at 416 px, tree_hide 62% at 1280 px. Version 3.1 calls those frames "can't tell" and holds. That is the purpose of the three labels, now shown in motion. Version 1 also calls 44-58% of can't-tell frames target, against 5-7% for version 3.1.
- **The detector at the Pi's size:** at 416 px even perfect labels fail back-view hold. The stock detector loses the fogged target (walk_away_fog 4% held) and the target walking away beside a look-alike (cross_same_cloth 49%). The tracker also switches the target's track number 53 times over the set, against 12 at 1280 px.
- **What limits the Pi path:** the person detector at small input, more than the shirt classifier.
- **No lock without the target:** no run locked anyone in no_target. Wrong-lock events are rare (0-2 over the set).

Known weak spots of set 1:
- The two hiding clips barely hide the target, so re-lock is tested only by leave_return.
- walk_away_fog and group_rain have near-black fog (the version 3.1 sky-colour fault).
- Labels flick near the print threshold.

These are for set 2.

