# Roadmap: the staged plan for the shirt-tracking drone

This is the roadmap. Where the project stands is in the [README](../README.md).

First written on 2026-11-11 for a Holybro X500 V2. Rewritten 2026-12-03 for the build actually underway: the used Lumenier QAV250 with a Pixhawk 6C Mini (PX4) and the Raspberry Pi 4.

Goal: the QAV250 carrying your Raspberry Pi 4 picks out the person wearing your blue shirt, keeps them in frame, then follows them at walking pace. That person is the only target (decided 2026-12-08; the earlier dog demo is dropped). Stages 0 to 6 are checkpoint 1; checkpoints 2 to 7, after Stage 6, extend it to a hide-and-seek flight in a marked forest area. Your own C++ code makes the decisions. The result is a 60-90 second video.

Money is spent only at the stage that needs it. The plan has steps and exit tests, no target dates.

## Verdict in brief
- **Feasible, with limits.** Detect, then yaw-track, then slow follow. A fast or unattended follow is not realistic on this budget.
- **Detect:** stock YOLO nano models already know "person". Measured on the Pi 4 on 2026-12-04: YOLO11n through NCNN at 320 input, 9.2 FPS, median 107 ms, 95th percentile 121 ms (detector alone, recorded video).
- **Follow** uses PX4 Offboard velocity commands, capped at 1.5 m/s. Distance comes from holding the box height steady, cross-checked by a ground-plane estimate (expect 15-30% error).
- **The goal is met** once the loop is closed: your C++ node yaws the drone to keep the person in the blue shirt centred for 60 seconds or more, shown with an onboard view and logs. A manual flight that only logs detections is a checkpoint, not the video.

## Tools (decided 2026-12-03)
| Job | Tool | Why |
|---|---|---|
| Flight, control logic, failsafes | **PX4 SITL with Gazebo Harmonic**, in WSL2 Ubuntu 24.04 | PX4's supported simulator, runs the same PX4 code that will fly, light on the graphics card. Details: [SIM_PLAN.md](SIM_PLAN.md) |
| Training images with labels | **Blender 5.3** scripts in `sim/shirt_render/` | Built and working: the shirt, walking people, seven downloaded scenes, automatic labels |
| Testing the shirt classifier | **Held-out simulated data:** test-only scenes and skies, rendered video clips, flown paths rendered in Blender | No step waits on new footage (owner, 2026-12-08). The 2026-12-03 phone clips are a reference for the shirt and person model; the drone's own camera in Stage 3 is the first real check |
| Speed on the aircraft | **The Pi 4** itself | PC timings don't carry over |

Gazebo images look game-like, so the shirt classifier is judged on Blender renders, not in Gazebo. Gazebo tests whether the drone behaves: locking, steering, the lost-target rules and failsafes. Isaac Sim was considered and set aside: its PX4 bridge (Pegasus) is documented for Ubuntu 22.04, the PC's RTX 5060 Ti is below NVIDIA's reference card, and its ready-made scenes are mostly indoor. Keep the camera input in the node swappable so another simulator can be added without changing the tracker or controller.

## Tracking design: follow the person in the blue shirt
Added 2026-12-02. A helper wears the shirt for flights. Results so far, on renders, real footage, the simulator and the Pi, are in the wiki.

| Layer | Job | Method | Priority |
|---|---|---|---|
| Person detector | Find people | Stock YOLO11n first; fine-tune on views from above and at range only if it misses | Core, model 1 |
| Tracker | Keep the selected person between frames | ByteTrack or SORT, with a Kalman filter on the box | Core |
| Shirt colour check | Confirm identity from any side | Colour sampled from the torso at lock-on, matched on hue with a minimum saturation; white print ignored | Baseline, no training |
| Trained shirt classifier | Cope better with lighting and lookalikes | Three labels on each person crop, by what the crop shows: target (heart or sleeve lettering in view), not target (a front or sleeve in view without the print), can't tell (decided 2026-12-04; rule in `docs/DATA_QUALITY_SPEC.md`) | Core, model 2 |
| Combined detector | Do both jobs in one pass | One detector with the same three classes as boxes: target, not target, person (can't tell) | After the two-model metrics exist |
| Printed marker (AprilTag) on the back | Strong confirmation when visible | Searched for in the full-resolution person crop | Only if the two-person test shows mix-ups |

**Model order: two models first, then a combined model**
1. **Two models.** A stock YOLO11n person detector, then a small shirt classifier (YOLO11n-cls) on each person crop. The colour check stays as the no-training baseline the classifier has to beat. Fine-tune the detector only if tests show misses.
2. **Gather metrics** on held-out simulated clips and on the Pi: people found, target wrongly rejected and others wrongly accepted by distance and light, wrong switches, time to lock on again, frames per second, median and 95th-percentile delay.
3. **Combined model afterwards.** One detector with the classes "person" and "target", fine-tuned from pretrained weights on the same scenes and footage, with every person boxed.
4. **One interface.** Both setups output person boxes with three scores (target, not target, can't tell), so the tracker, lock rules and controller do not change.
5. **Switch only if (proposed)** the combined model, on the same held-out clips, makes no more wrong switches, finds the target at least as often at 5-15 m, meets the identity tests below and runs faster on the Pi. Otherwise keep two models.

**Rules for the lock: lock on, then remember (decided 2026-12-04)**
- The tracker keeps each person's track; each track carries an evidence score that "target" frames raise, "not target" frames lower and "can't tell" frames leave almost unchanged, fading slowly toward neutral.
- Lock on to a track once its score is clearly high and no other track is close. While the locked track lives, follow it even through long "can't tell" stretches (the plain back); drop the lock only on repeated clear "not target" evidence or when the track is lost.
- A person crossing in front starts their own track at zero and needs fresh evidence, so the lock does not jump to them.
- After any gap, lock on again only by the same rule. Otherwise hold still; the 0.5 s and 3 s lost-target rules in Stage 0 apply. Formula and starting values: `docs/SIM_PLAN.md`, Phase 6.

**The shirt:** royal blue, long sleeves, a large white barbed-wire heart on the front, white lettering on both sleeves, plain back. Hue measured about 222 degrees in two indoor phone photos (2026-12-02); sun, shade, backlight and the drone camera are unmeasured.
- Following from behind shows the plain back, so back views matter most.
- Long sleeves add blue area and help tell it from a blue short-sleeved top. They do not separate it from another blue long-sleeved top, and at range each arm is only a few pixels wide (estimate).
- Cut the shirt crop from the full-resolution frame. At 10 m the torso is roughly 12 x 15 pixels in a 320-wide image (estimate, 66 degree lens).

**Training data**
- Detector: a set already trained on general photos, plus VisDrone (check its license), rendered views from the drone's height, and scenes with no people. Many people in many different clothes.
- Shirt classifier: the shirt from back, sides and front, near and far, in sun, shade, overcast, evening and backlight. Negatives: other people, especially in blue short-sleeved and long-sleeved tops, navy and jeans. Shift colour only slightly when augmenting.
- Combined model: the same renders, with a box on every person and a class for each.
- Hold out whole scenes, skies and clips for testing. Neighbouring video frames are nearly identical.

**Identity tests (proposed targets), run on the same held-out clips for each method**

| Test | Target |
|---|---|
| A second person crosses while the target stays visible, 10 times | No switch to the wrong person |
| The target hides for about 2 s, 10 times | Locked on again before the 3 s timeout in at least 9 |
| Two people in matching blue after a hide | Holds still |
| Sun, shade and backlight | Report wrong switches and recovery time for each |
| Speed on the Pi | Still inside the Stage 0 gate with the identity check running |

Test crowds and lookalikes on rendered clips, not by flying near people.

## Vision track (runs alongside Stages 0-3, on the PC)
The data versions and their scores are in `wiki/references/drone-data-versions.md`.

Rewritten 2026-12-08 after the project audit (`wiki/synthesis/drone-audit-2026-12-08.md`; its finding numbers are in brackets below).

**The owner's direction (2026-12-08):** no step here waits on new real footage. The phone clips and photos of 2026-12-03 are a reference for modelling the shirt and the person. They are not a test set, and the renders are not tuned to copy them. The work is to bring the Blender people, scenes, light and camera as close as possible to what the drone will plausibly meet, and to judge models on simulated data held out from training. The earlier steps (film a test day, finish version 2, add scenes one at a time, train on real footage) are withdrawn or overtaken. Nothing below is built unless a step says so, and the pass figures are proposed.

**What a model is judged on**
- the test split: test-only scenes and held-out skies;
- the solo grid (`env_grid.py`);
- the video test, with the lock decided by the node's own code, at the input sizes the Pi runs;
- paths flown in the Gazebo copies and rendered in the Blender scenes ([SIM_PLAN.md](SIM_PLAN.md), phase 10A step 7), once built.

The 2026-12-03 crops are scored beside these as a reference line, by video, and decide nothing. Simulated tests cannot show how a model does on a real camera; the first real check is the drone's own camera in the Stage 3 flights.

**Measuring, so that a change can be judged**
1. **One scoreboard, over several seeds.** One command scores a recipe on the four tests above and prints the reference line. Each recipe is trained with five seeds, and a change counts only if it beats the spread between seeds (21). The video test's lock comes from the node's code (`vision_replay`), not the Python copy (4), at 320, 416 and 1280 px (9). Under the node's evidence cap all five baseline seeds fail the back-view mark (the worst clip holds 0-50% of its back-view time), so the cap in `node/src/vision/lock.cpp` and the classifier's answers on back views are settled together on this scoreboard (33). The pieces exist in `tools/audit/`.
   - **Lock rule found (2026-12-08, `tools/audit/lock_search.py`):** replaying 26 saved runs, evidence counted per second of answers (4 units a second) instead of per frame, with the cap at 20, a frame's log-odds clipped to +3 / -1.5 and the drop at -6, held every back view of the 15 v3.1 model runs with no wrong lock and no lock in the look-alikes-only clip (the per-frame rule: 0 of 15 passed). At 416 and 640 px the remaining failures are the detector's (perfect labels fail them too). Cost: a wrong lock needs about 4.3 s of steady clear "not target" to drop, against about 0.1-0.4 s. It is in the node as a config switch (`evidence_mode = per_second`, `evidence_rate_hz`, `evidence_clip_neg`; default unchanged; 3 unit tests); under it a range-jump doubt sets the evidence halfway to the drop. Changing the default is the owner's call after the Gazebo sets below.
   - **Gazebo check 2026-12-08: not adopted.** With the per-second rule the phase 6 colour set passed 7 of 10 and the follow set 4 of 5 (node's rule: 10 of 10, 5 of 5). Back views held, but where the target and the crosser overlap the node's tracker swaps their ids, and evidence at the cap took 5-6 s to drop the wrong person (node's rule: under 1 s); one run never locked because the target left the frame before the slower evidence reached the lock level. Next: a crossing check (both tracks' evidence back to the doubt level when the locked box separates from another person's) behind a config switch, then the same two sets again; the default stays the node's rule until a rule passes them (audit finding 52).
   - **Crossing check built 2026-12-09** (`crossing_doubt`, off by default): per-second with it passed 5 of 10 and 5 of 5 (wrong follows 1.3-1.8 s instead of 5-6 s, still counted as switches); the node's rule with it 10 of 10 and 4 of 5. Neither beats the node's rule alone. Next candidates: the doubt at IoU 0.1 instead of 0.02 and a doubt level nearer the drop (swap recovery under 0.7 s), and per-frame weighting until the first lock (audit finding 53).
   - **Exit:** the scoreboard reproduces the audit's figures for the saved version 3.1 model, and prints the same table for five seeds of any recipe.
2. **The checks version 3.1 still owes** (25): the label audit and the near-copy check; then the learning curve at 25, 50 and 100% of batch `a`, scored on the test split and the video test.
   - **Exit:** results in the version 3.1 manifest, and a written call on whether the next version needs more stills of the same kind or a changed generator first.
   - **Done 2026-12-08** (`tools/audit/evidence3_checks.py`, results in the version 3.1 manifest): near copies pass (1.57% of test crops with a training twin against 1.60% among training crops); the label audit fails (7.8% of training crops flagged against under 1%, most on the can't-tell boundary); the learning curve still rises (test top-label accuracy 79 / 84 / 86% at 25 / 50 / 100% of the stills; target backs called "not target" 42 / 35 / 18 of 90). The call: render more, with the changed label rule of steps 4 and 5.

**Labels and the classifier's input**
3. **More pixels on the print: input size** (11, 34). The stored crops are larger than the 128 px input (median 184 px a side), and from behind the print is only the sleeve lettering. Tested on 2026-12-08 at 160, 192 and 224 px with the padded square, five seeds each (35): at 192 px the rendered target backs called "not target" fall from 22 to 13 of 90 in every seed and targets found rise from 89.1% to 91.8%; wrong accepts stay at about 4%, above the limit. 160 px is no better than 128, and 224 px matches 192 at a third more cost. On the video test under the node's lock rule the 192 px models do the same as the 128 px ones (4 of 5 marks in every seed, the back-view mark failed each time), so the gain on crops does not reach the lock. The size is not changed yet: that waits on the lock rule of step 1. On the Pi (2026-12-08, `tools/pi_bench/bench_classifier.py`, NCNN through Python, one call per crop) a crop takes 14.4 ms at 128 px and 24.3 ms at 192 px (median of 600 calls each, 1,500 MHz, not throttled), so 192 px costs about 10 ms more per tracked person per frame. A crop that shows more of the torso is still to be tried.
   - **Exit:** the chosen size cuts the rendered target back views called "not target" over five seeds without lowering fronts and sides or breaking the 2% safety limit, and holds back views on the video test under the node's rule at least as well as 128 px; its time on the Pi is inside the frame budget; the node and the Python scorer cut the same 100 boxes to the same pixels (today the node cuts the centre and training pads the square).
   - **Version 3.2 at 192 px 2026-12-09** (five seeds against five at 128 px): targets found 88.2 against 84.2%, wrong accepts 6.2 against 7.1% (2.5% on version 3.1's test), the other-print look-alike 9.8 against 16.7%; the plain same cloth 11.2% with a seed spread of 0.8-17.9% that follows a threshold picked on 48 validation targets (audit finding 59). 192 px is the size to carry forward; the node still crops at 128 px.
4. **One readable-print test for everyone** (32, 33). The pool rule calls the target's plain back "can't tell" and a look-alike's plain back "not target". Tested on 2026-12-08 with a recipe that files the look-alike backs under "can't tell" by heading (five seeds against five): rendered target backs called "not target" fell from 22 to 14 of 90 in every seed and targets found fell from 89.1% to 84.1%; but on the video test under the node's lock rule the relabelled models locked in the look-alikes-only clip in 2 of 5 seeds and made wrong locks in 3 of 5, where the baseline made none (33). So the heading stand-in is not adopted. The rule to build draws where the print would sit on every blue or navy long-sleeve top in the identification pass, so "not target" means a print could have been read there and is absent, and a look-alike keeps counting against a track wherever a print would show.
   - **Exit:** in a calibration batch, the target and the same cloth without print get the same label wherever the would-be print is unreadable; over five seeds the lock under the node's rule holds back views on the video test at least as well as now, with no lock in the look-alikes-only clip and no more wrong locks than the baseline.
   - **Built 2026-12-08** for version 3.2: `env_render.py --wouldbe` draws the would-be print on blue and navy look-alikes in the identification pass; `prepare_v3.py` labels them by it (`wouldbe_roles` in the pool's label rule). The same label code also gives people in other colours a smaller area threshold (`min_area_colour_128`), from the version 3.1 label audit.
5. **A margin at the print threshold.** From straight behind the target's readable print has a median of 26-28 px against the rule's 30, so near-identical back views are split between "target" and "can't tell". Label "target" well above the threshold and "can't tell" well below, and keep the band between out of training (it stays in the test split).
   - **Exit:** tested first as a recipe rule on batch `a` over five seeds: the threshold picked on val and the can't-tell errors move less from seed to seed than now (0.07-0.30 and 6.3-24.5%), with rendered fronts and sides no lower.
   - **Built 2026-12-08** into the label code (`margin_128` in the pool's label rule; band crops kept out of train and val, kept in test at the single threshold); the bounds are set from version 3.2's calibration batch.

**The Blender models: the shirt and the people**
6. **The shirt against its reference photos.** This is what the 2026-12-03 photos and clips are for. Check the sleeve lettering's size and place, the heart, the cut and the colour against the flat-lay measurements in `docs/SHIRT_BUILD_SPEC.md`; add the arm poses and sleeve folds a worn shirt shows, since from behind the lettering is the only evidence.
   - **Exit:** the lettering's height and its place along the sleeve are within 5% of the flat-lay measurement, and the sleeve outline overlap reaches the body's 0.9 (it is 0.744-0.877).
    - **Measured 2026-12-08** (`sim/shirt_render/shirt_lettering.py`): on the flat-lay photos the lettering runs 11-41 cm from the seam, 29.4-29.8 cm long and 13.5-15.2 cm round the arm. On the model (1.70 m body) its height is 0.98-0.99 of that, but it is 0.80-0.82 as long and starts 9 cm from the seam, because `people.py` spreads the texture's seam-to-cuff rows from 15% down the arm to the wrist instead of from the shoulder joint to the sleeve's end, as the outline fit lines them up. Spread that way, length and place are within 1% and height within 3%. The sleeve outline overlap is 0.877; the shortfall is mostly 5 cm below the seam (model 14.6 cm flat, real 24.2). Both changes go into version 3.3, after version 3.2's batch is rendered.
    - **Sleeve outline search 2026-12-08:** letting the sleeve widen from the shoulder joint (instead of from 8% of the arm) and dropping the cuff's extra narrowing raises the overlap only from 0.879 to 0.885: the shortfall is in the first 7 cm, where the model's sleeve meets the body panel at a slant, so it needs the drop-shoulder seam itself moved, which also moves where the torso and sleeve textures meet. That is left as the open part of this step.
    - **Second search 2026-12-09 (scratch copies, nothing rendered):** counting the body panel round the top of the arm as sleeve made the overlap worse (0.873 down to 0.821), and a wider cuff, faster growth at the shoulder and a larger radius reach 0.889 at best. The gap is 5 cm below the seam (16.4 cm flat against 24.2) and 25-30 cm down (19.8 and 15.6 against 16.8 and 13.2); letting the sleeve lie closer to the arm made it worse (0.875-0.880). The six photographed sleeves, scored the same way against the median of the other five, reach 0.827-0.901 (mean 0.880): the model's 0.885 is as close as one photo of the sleeve is to the others, and only one real sleeve would pass 0.9. No further shape change is supported by this measure. The number 0.9 is not reached; whether the exit is taken as met is the owner's call. Audit findings 73 and 74.
7. **More kinds of people.** More bodies, heights, hair, hats and hoods, trousers and shoes; look-alikes where the model errs (navy long sleeves: 4 of 44 accepted; other printed long sleeves; similar blues); things worn over or carried (an open jacket, a backpack, a bag strap across the print); people standing still, sitting, crouched, bending and half hidden, which the later checkpoints need.
   - **Exit:** each look-alike kind is accepted under 2% on the test split over five seeds, and each new state has its 30 test targets.
   - **Partly built 2026-12-08:** a look-alike in the same blue cloth with another white print (`make_other_print.py`, role `print_long`) and navy long sleeves more often. Not built: more bodies, hats and hoods, carried things, sitting and crouching (the motion library holds walking, turning and standing only).
   - **Built for version 3.3 2026-12-08 (not in a batch yet):** `poses.py` makes crouched, bending, sitting-on-the-ground and kneeling poses in the motion library's own form, with angles drawn from ranges and the segment lengths of a standing library pose; `accessories.py` puts a cap, a beanie, a backpack with shoulder straps, a bag on a strap across the chest and a bag in one hand on any person, skinned to one bone and counted as that person in the identification pass. Checked with `check_v33_parts.py` (front, side and back renders): the strap crosses the heart and hides 10% of the visible print in the label (393 to 355 px), the backpack straps 6%. Still to do: draw them per still in `env_render.py`, and body shapes beyond the ten (age, muscle, proportions).

**The scenes: places like the ones the drone will fly in**
8. **Yards, streets and woodland, composed rather than fixed.** Four of the seven scenes are landscapes; none is a house and yard. Build composers, as `env_compose.py` does for Grass and trees, that lay out a new place for each run from parts already on this PC: the City scene holds houses, a cottage, a garage, a barn, a bus stop and several kinds of fence as separate objects; Pine Ridge and Grass and trees hold the trees; Poly Haven gives 19 skies and 5 ground textures. Parts of the test-only scenes go into test layouts only. The places to build: a lawn with a house wall, fence, driveway, parked car, shed, beds and garden furniture; a street edge; a woodland at several trunk spacings with bare, leafed and snow-covered trees and a littered floor. Add things that move and are not people (a car, a dog, a bicycle, washing on a line). Hold whole layouts and at least two scenes out for testing, so the test split is more than three places.
   - **Exit:** each kind of place has at least five training layouts and two test-only layouts; five seeds trained with them score no lower on today's test scenes and are scored on the new test-only layouts; the render time per still is recorded.
   - **Built 2026-12-08:** `env_compose_v32.py` composes `yard` and `yard_test` (different City buildings) on the Grass and trees lawn and `woodland` (trees at 3, 5 or 8 m spacing on a leaf-litter floor), a new layout for every run. Not built: a street edge, things that move other than people, a test-only woodland.
9. **Light and weather as the flights will meet them.** Low sun and long shadows, the sun behind the wearer, dappled shade under trees, dusk, overcast; the fog colour taken from the sky above the tree line (26); the speckle fix already in `weather.py`; wet and snowy ground improved.
   - **Exit:** every light and weather has at least 30 target crops in training and 30 in the test split (now fog 3, rain 4, snow 5 in the test split) (23).
   - **Built 2026-12-08:** fog colour from the sky 12-30 degrees up (no more near-black fog), the sun behind the group on a fifth of stills, the exposure target drawn per still. Weather counts per split are checked when version 3.2's batch is cut.

**The camera and the flight**
10. **Viewpoints by plan, not by chance.** Draw heading, distance, height and camera tilt on a grid that covers the flights: 5 m and more up with the wearer 8-10 m out (Stages 4 and 5), the wearer small and far (search), and 2-3 m up among trunks (forest), instead of random draws from 4-18 m and 3-8 m.
    - **Exit:** every grid cell has its 30 target crops (spec point 4).
    - **Built 2026-12-08:** `viewpoints.py`, 192 cells (four distance bands, four camera heights, twelve headings of the lead person), walked in a shuffled order per seed; a cell with no camera place in the scene gives way to the next (Pine Ridge's dense pines refuse some far and low cells).
    - The flights' distance and height come from the shared flight profile; the grid starts 4 m from the camera, so the close follow is in no still yet (problem C13). The range of camera heights stays.
11. **The camera as a camera.** Field of view, resolution and aspect from the AI Camera's published data, drawn from a range around them (the renders use a fixed 66 degrees) (27); lens distortion and rolling shutter; blur whose direction and length follow the yaw rate and exposure time, instead of a random direction; exposure and white-balance swings; noise that grows with gain; haze, flare, dirt and drops on the lens, and glass in front of it. These are for variety across cameras and conditions, not to copy the window clips. If the camera is ever calibrated on the bench, its figures replace the published ones.
    - **Exit:** each effect can be switched on alone and is recorded per still; the label rule counts loss of contrast the way it counts fog; a model trained with the effects scores no lower on the clean test split.
    - **Built 2026-12-08:** `camera_model.py` with the AI Camera's published lens (66.3 +-3 degrees horizontal, 4:3, rendered 1344 x 1008; product brief RP-008147-DS, read 2026-12-08), exposure time and gain by light, blur from a drawn yaw rate and the exposure, rolling-shutter shear, mild barrel distortion, exposure and white-balance swings, noise with gain, JPEG, and haze, flare, dirt, drops and glass on a few stills; each recorded per still, and the label rule counts the contrast loss. The "no lower on the clean test split" check comes with the five-seed scores.
12. **The next version (3.2) as one batch,** since every item above changes the data: steps 4 to 11, several camera views of each arrangement and the passing steps of [RENDER_SPEED_PLAN.md](RENDER_SPEED_PLAN.md) for more target crops per hour (431 came from 990 training stills), a validation split of a few hundred targets from arrangements of its own (22), depth and a mask per print-bearing area saved with every still, and the checks of step 2 run by themselves after the cut.
    - **Exit:** a calibration batch passes `check_id_pass.py`; the full batch fills every grid cell; its five-seed scores beat version 3.1's on the scoreboard.
    - **Version 3.2 result 2026-12-09:** batch `a` 1,680 stills (woodland only at 8 m spacing: the 5 and 3 m layouts found no camera place); 431 training targets; every grid cell used, none with 30 target crops. Five seeds against version 3.1's five: better on version 3.2's test (accuracy 82 against 67%, wrong accepts 7.1 against 11.0%, the other-print look-alike 17 against 82%, target backs called "not target" 20 against 32) but the same cloth without print is accepted 12.2% against 5.1%. The exit is not met; wrong accepts are still over the 2% limit (audit findings 54-55).
    - **Version 3.3 built 2026-12-09** (`env_render.py --v33`, pool `v3.3`): body states and worn things (step 7), the sleeve lettering fix (step 6), street, test street and test woodland (step 8), woodland trees scaled to their spacing, the stacked-box camera search, and `--split-all val` for a validation batch of its own (this step's validation split). Smoke test passes in all 13 places; the calibration batch is next (audit finding 56).
    - **Version 3.3 pilot 2026-12-09 (600 stills, five seeds, 192 px):** level with version 3.2 at the same size once the threshold is matched (targets found at 2% wrong accepts 67.5 against 67.0% on version 3.2's test); target backs called "not target" rose (37 against 24). Not a win by a lot, so no full batch of version 3.3 as it stands. Next: a version 3.4 with the head fix (finding 66), the cause of the back-view rise looked into, and a validation batch as standard, since thresholds picked on 25-48 targets decide most of the scoreboard (audit finding 69).
    - **Version 3.4 proposed 2026-12-09** (`env_render.py --v34`, pool `v3.4`; its manifest lists the proposed improvements): the level head and a label rule that needs 80 px of readable print from behind. The back-view rule was tested first as a recipe on version 3.2: target backs called "not target" 19 to 12, worst back-view lock share under the node's rule 0-41% to 47-83% (audit finding 70). **On hold (the owner, 2026-12-09):** a data version is to be a larger agreed bundle, so its pilot was stopped at 179 of 600 stills and nothing is trained from it; its two changes are candidates 1 and 2 in `docs/DATA_POOLS.md`.
13. **The iteration loop** (the owner's decisions of 2026-12-09: one session runs the test chain in order; no Blender playback of flights). How a change is tried, scored and fed back is the wiki page `wiki/projects/drone/plan/iteration-loop.md`: rounds of one change of one kind, three lanes by cost (replay, Gazebo, a data version), the same stations and marks every round. The rounds flown are `wiki/projects/drone/rounds/`.
    - **Exit:** one full pass of the loop on the next data version the owner agrees, with each station's wall time recorded and its failures entered as problem pages.
    - **Record:** a Blender playback of one Gazebo flight in the Grass and trees copy tracked the same as in Gazebo over its first 5.5 s (2026-12-09); the scene session measured 44 s a frame at full quality and 11 s at half size with a quarter of the grass. Stopped by the owner the same day; the code stays in `env_video.py` and is not run. No frames from flown paths are in any pool. Gazebo's people are being replaced with people built the way the renders build them (the scene session, 2026-12-09), which is what lets step 4 test the classifier. Audit finding 76.

**The person detector**
14. **Detection at the Pi's input size** (9). Stage 4 flies at 5 m with the wearer 8-10 m out; at 320 px the stock detector finds the target in 41.6% of frames of the clip at 8.6-12.5 m. Measure recall by distance and input size on the renders and the video test, then choose: a larger input the Pi can still run, or the detector set of `docs/DATA_QUALITY_SPEC.md` step 2 (boxes from the person masks already exist) fine-tuned for small, far and fogged people.
    - **Exit:** at the size the Pi runs, the target is found in at least 90% of visible frames at 8-12 m on the video test, with the Pi still inside the Stage 0 speed gate.
    - **First result 2026-12-08:** YOLO11n fine-tuned as a single-class person detector on version 3.1 batch `a`'s training stills (training scenes only; `train_detector.py`, 416 px, 40 epochs, starting from the stock weights). On video test set 1 (test-only scenes) at 320 px with perfect classifier labels, the target is found in 99% of visible frames at 8-10 m and 98% at 10-12 m (stock: 74% and 83%), 100% in the fog clip (stock: 6%), 31% beyond 15 m (86 frames); the set passes all five marks (stock: two). On the Pi at 320 px it runs 9.9 frames a second, median 98.6 ms, p95 108.8 ms (stock 9.25 frames a second, 106.5 ms): inside the Stage 0 speed gate. The exit is met on the simulated test; the drone's own camera in Stage 3 is the first real check. Tracker identity switches rose in one clip (cross_same_cloth: 26 against 9) without wrong locks. Not yet in the node.
    - **Version 3.2 detector 2026-12-09:** fine-tuned the same way on version 3.2 batch `a`: 100 / 98 / 100% at 8-10 / 10-12 / 12-15 m on the video test at 320 px, 38% beyond 15 m, fog 100% (audit finding 61). Either fine-tuned detector meets the exit on the simulated test.

**Exit for Stage 4:** the chosen identity check beats the colour check on the simulated tests listed above and passes the identity tests above.

## Open problems, the order of work and the rounds
These are not kept in this file. Each is a small page in the wiki, found by its id (`wiki/AGENTS.md` has the rules; `python -I tools/wiki_nodes.py list`):
- every open problem with its evidence, fix, test and status: `wiki/projects/drone/problems/` (index `problems.md`; ids L lock, F follow, S simulator, D data and models, C data candidates, H bench, P records);
- what is worked on next, in order: `wiki/projects/drone/plan/work-order.md`;
- what each round of work changed and found: `wiki/projects/drone/rounds/` (index `rounds.md`; R001, R002, ... in order);
- every measured finding: `wiki/projects/drone/findings/` (index `findings.md`).

## Stage 0. Simulation and free prep. Buy nothing.
- Do the paperwork that flying a drone needs where you live.
- Bench work on the QAV250 you have (props off): insulate the loose red/black lead, inspect the XT60 pins, photograph the ESC and motor labels, test-fit and weigh the 1800 mAh pack ([bench log](../wiki/journal/drone-qav250-bench-log.md)).
- Simulation, phases 0-8 of [SIM_PLAN.md](SIM_PLAN.md): PX4 SITL and Gazebo in WSL2, QGroundControl, a project world with walking figures, then your MAVSDK C++ Offboard node:
  - yaw rate from horizontal pixel error; forward speed from box-height error;
  - deadband, low-pass filter, caps of 1.5 m/s and 30°/s;
  - setpoints at 10-20 Hz (PX4 needs at least 2 Hz);
  - target lost 0.5 s: zero velocity; lost 3 s: stop streaming so PX4's Offboard-loss failsafe runs (`COM_OF_LOSS_T`, `COM_OBL_RC_ACT`);
  - unit tests.
- Feed it a scripted moving target, then YOLO on the Gazebo camera, then the tracker, the colour check and the shirt classifier with two moving figures, one in blue, crossing.
- The shirt filmed once as a modelling reference and the first classifier scored on it (done 2026-12-03).
- Benchmark the Pi 4: YOLO11n and YOLOv8n exported to NCNN at 320 and 416 input, on phone video of a walking person filmed from a height. Log 1,000+ frames after warm-up: FPS, median and p95 latency, temperature, `vcgencmd get_throttled`.
- **Exit:** Pi 4 numbers recorded; ten simulated runs in a row keep a moving target centred for 2 minutes; killing the node makes the simulated drone hold or land; a flying site has said yes in writing.
- **Gates:** no flying site, then buy nothing more and stay in simulation. Pi 4 gate: 5 FPS or more, median 250 ms or less, p95 400 ms or less. It passed on 2026-12-04, which pointed to the Camera Module 3; the owner ordered the AI Camera instead on 2026-12-06. It also works as an ordinary camera, so the pipeline on the Pi's processor runs on its frames unchanged. The Pi 4 stays the companion computer.

## Stage 1. Order and paperwork
- **Buy** what is left.
- Practise with the Pocket as a USB joystick in the PX4 simulator: takeoff, hover, landing, Position and Altitude modes. At least 3 hours.
- **Exit:** everything ordered; flying site confirmed; 3 hours of simulator flying.

## Stage 2. Build and bench, props off
- Work in this order and stop at the first step that fails: lift the ESC servo red pins, bind the R86C V2 to the Pocket, chain the two PM02 V3 modules, GPS on GPS1, first power-up, load PX4 (Generic 250 Racer, airframe 4050), motor test.
- **Radio-loss test (mandatory):** with the transmitter off, QGroundControl must show "Manual control lost". Set the receiver failsafe and `RC_FAILS_THR`. No flight until this passes.
- Modes and failsafes: Position, Altitude and Return on a switch; a kill switch; Offboard on its own switch. Radio loss: Return. Low battery: Return, then Land. Height limit 20 m; the 40 m radius fence is off since 2026-12-19 (the owner).
- **Pi wiring:** label and meter every lead before it touches the Pi. Power only from the second PM02 (about 5.2 V); serial from TELEM2. **Never connect TELEM2 pin 1 (5 V) to the Pi**, and never plug USB-C into the Pi while the battery is connected.
- Run the detector for 10 minutes on flight-battery power. `vcgencmd get_throttled` must read `0x0`.
- **AI Camera on the bench:** focus it by hand at about 9 m and lock the ring. Run Raspberry Pi's own detector demo, then the node's on-camera detector with stock YOLO11n (the owner's choice, 2026-12-09; the fine-tuned detector is optional) (`docs/SIM_SETUP.md`, last section, "First test once the camera is fitted"). Measure the first model load, results per second and the delay between frame and result (`camera_delay_s`).
- Run your C++ node against the real Pixhawk with props off (SIM_PLAN phase 9); kill it and confirm the fallback.
- Weigh the drone.
- **Exit:** motors spin in the right order and direction (props off); every failsafe triggers on the bench; no undervoltage on the Pi; the node talks to the Pixhawk.

## Stage 3. Learn to fly, detector logging only
- **The owner, 2026-12-15:** no hover by hand first. The first flight is the one-button take-off and hover, tested before that in the simulator on a copy of the drone (`wiki/projects/drone/plan/one-button-takeoff.md`, problems S7, S27, S28 and H12). The flights below follow it.
- **Before every flight:** the airspace checked, permission for the site, a spotter, helpers and spectators at a distance, and a height well under the legal limit (plan for 30 m or less).
- Fly Position mode at 2-3 m, then Altitude mode, then a Return test. Land with 20-25% battery left; check cells after each flight.
- Let the Pi record detections and video during these flights. The logs are the first look at the detector and the classifier on the real camera. No training or planning step waits on this footage (the owner's direction, 2026-12-08).
- **Exit:** 8 uneventful flights over at least 3 field days; clean vibration, GPS and battery logs; the person detected in 90% or more of frames at 5-15 m; in-flight latency inside the gate. Time the first hovers before trusting any flight-time figure.

## Stage 4. Yaw-tracking demo
- Hover at the shared flight profile's height (`sim/flight_profile.json`) in Position mode, switch to Offboard (yaw only, capped at 30°/s) while a helper in the blue shirt walks an arc 8-10 m out. Then a second person, kept at a safe distance, crosses the camera's view.
- Inject faults one at a time: cover the lens, walk out of view, stop the node. Each must end in a hover or a pilot takeover.
- Log the PX4 flight log and your node's CSV; plot pixel error over time; build a capture-to-command latency histogram.
- Fly with the two-model setup. Once its metrics are recorded, train the combined model and compare them (Tracking design, model order).
- **Exit:** 3 flights of 60 seconds or more with the person in the central 40% of the frame, and every injected fault ending safely. Edit a 60-90 second video.

## Stage 5. Slow follow
- Add forward speed from box-height error, cross-checked by the ground-plane range. Keep the 1.5 m/s cap; widen the geofence to 60 m.
- **Follow distance and height:** one close follow, about 2 to 2.5 m behind at about 2 m up, set once in the shared flight profile (`sim/flight_profile.json`) and not changed from flight to flight; close because the later checkpoints follow among trees. The decision and what it needs: `wiki/projects/drone/plan/follow-goal.md`.
- **Exit:** 3 clean follows of 50 m or more with no stick input except mode switches.
- **Simulated first** (SIM_PLAN phase 8A, passed 2026-12-08): the node's follow code holds a 9 m standoff from the ground-plane range checked against the box height; 5 of 5 three-minute simulated follows at the Pi's speed. Before flying it: measure the real camera's focal length, centre and mounting angle for the range estimate (problem F6).

## Stage 6. Final video and code
- 60-90 seconds: the simulator clip next to the real flight with matching plots, the onboard overlay, an outside view, the latency table, and one failure caught by a safeguard.
- Publish the repository with its tests.

## After checkpoint 1: hide and seek

Added 2026-12-08. Stages 0 to 6 above are **checkpoint 1**: the drone follows the shirt wearer in the open. Checkpoints 2 to 7 build on it, in order, to a "hide and seek" flight: the drone leaves its start area, enters the marked forest area, searches it, finds the person in the blue shirt and holds them in view. Nothing below is flown until checkpoint 1's exits are met; the simulation and rendering work for each checkpoint can start earlier. Each checkpoint passes in simulation before it is flown.

**Fixed for all of it**
- No added sensors. One camera, the Pi 4, the Pixhawk's own sensors and the GPS; everything else is software.
- The target is still only the person in the blue shirt. A helper is available, so one person hides in the shirt and the other holds the radio.
- Whoever holds the radio keeps the drone in sight the whole flight and walks with it when trees would hide it. The radio's mode switch hands control back at any moment, as in Stage 4.
- **Airspace gate:** no flight anywhere before the airspace there has been checked and any authorization it needs is in hand.
- Pass marks below are proposed and are tuned once the simulation numbers exist.

**The boundaries.** Two areas, an open one and a forest one, drawn in Google Earth. The file is private, and the areas' shapes, sizes and distances are left out of this copy. `tools/kml_site.py` turns such a file into a patrol route, a geofence and a simulated world.

Routes are set in from the boundary, because GPS is wrong by a few metres, and PX4's own geofence is set from the same polygons.

**What was evaluated**

| Capability | With one camera and no added sensors | Verdict |
|---|---|---|
| Fly a route around the building | PX4 flies GPS routes itself; the node can send the same route as position setpoints | Feasible |
| Search an area and find the shirt | The search route plus the detector, tracker and lock that already pass in simulation | Feasible in the open |
| Hold position under trees | PX4 needs a position estimate for Offboard and for every automatic mode (Hold, Return, Land, Mission). Without a flow sensor that is GPS, which tree cover weakens, or position worked out from the camera and the Pixhawk's motion sensors, which PX4 accepts only at 30-50 Hz ([PX4 docs](https://docs.px4.io/main/en/ros/external_position_estimation.html)). Neither is measured here yet | Decided by checkpoint 4 |
| See trunks and branches | Depth from a single image, a trunk detector trained on renders, or image motion. None is measured on the Pi 4. Thin twigs will not be seen by any of them | Decided by checkpoint 4; slow flight only |
| Hold height under trees | Barometer and GPS only; there is no sensor that measures distance to the ground | Measure the height error in the open first |

**What the simulations can do today (reviewed 2026-12-08)**

| | Built and working | Missing for hide and seek |
|---|---|---|
| Gazebo with PX4 (`sim/gazebo/`) | Two generated worlds (`shirt_lawn`, `shirt_turns`): flat lawn, a blue-top walker, a green crosser, two boxes. The node flies it closed-loop with the detector, tracker, identity check and lock, on the PC or with the Pi in the loop. Truth for the figures comes from their scripted paths. Fault and kill tests. A 40 m geofence | Trees or any obstacle course; a depth camera for scoring; a figure that stands still and hides; the real launch point and the KML shapes (the world sits at PX4's default coordinates); patrol or search routes; GPS faults; the drone is PX4's stock 500 mm, 2 kg model, not the QAV250 |
| Blender (`sim/shirt_render/`) | The measured shirt on posable people with motion-capture walking; seven downloaded scenes, four of them with trees (Pine Ridge, Grass and trees, Grassland, Winter Forest); skies, weather and camera effects; labelled stills (version 3.1) with a per-person outline pass; a solo test grid; a copy of the window footage; the video test set (12 clips with per-frame truth, one of them hiding behind a tree) | Views from under the trees (the camera is always 3-8 m up and 5-15 m away); depth and trunk outlines written out; a target that is far, still, crouched or mostly hidden; a camera that sweeps round as in a search; a copy of the real forest |

The simulations to build for each checkpoint are phases 10 to 16 of [SIM_PLAN.md](SIM_PLAN.md); the "Simulate" and "Train" lines below are their summaries. The split stays as it is: Gazebo tests how the drone behaves, Blender makes the images that train and test what it sees, and the drone's own flights are the real check. No step below waits on filmed footage (the owner's direction, 2026-12-08). Neither can show thin twigs, real GPS under the trees, gusts or real flight time; those are measured.

### Checkpoint 2. Boundaries and perimeter patrol
- Write a small tool that reads the KML polygons and writes, as local files, a PX4 geofence and a patrol route set in from the boundary by a margin. QGroundControl can also load a KML polygon in its Plan view; check that in the installed version, and note one report that only the first polygon in a file is used.
- Add a patrol state to the node: fly the route as position setpoints at a fixed height, facing along the route, with the same speed caps and the same hand-back rules.
- Real flights: the route is flown clear of the roof, trees and wires, at a height chosen after walking it. The margin from the building comes from the measured GPS error, not a guess.
- **Simulate (Gazebo):** have `make_world.py` build a world from the KML: the real launch point as the world's origin, both polygons drawn on the ground, a block for the building once its footprint is measured. Fly the route with GPS noise switched on to size the margin, with wind, and with PX4's battery drain setting to prove the low-battery return (it does not predict real flight time). A QAV250 model replaces the stock drone once the real one is weighed.
- **Train (Blender):** nothing new; this checkpoint adds no new thing to see.
- **Exit (proposed):** 10 simulated laps without leaving the polygon; a geofence test where the drone is pushed over the line and PX4 stops it; 3 real laps with no stick input except mode switches; the logged track stays inside the polygon, and the sideways and height errors are recorded.

### Checkpoint 3. Search and find, in the open
- States: search, sighting, locked, follow, lost, return. Search flies a back-and-forth route over an open area and turns slowly at each point so the forward camera sweeps all round. A sighting becomes a lock only by the lock rule already in the Tracking design. Lost means hover, look round, then resume the search. Low battery or a time limit ends in a return to the launch point.
- Real: an open field, the helper in the shirt out of the camera's view at take-off, a second person present at a safe distance.
- **Simulate (Gazebo):** add a figure that stands still at a random place each run, some behind the hiding box, with the green figure as a decoy. Measure how far away the detector still finds a figure at the Pi's input size; that distance sets the spacing of the look-round points. Score time to find, ground covered and wrong locks, then repeat with the Pi in the loop.
- **Train (Blender):** a new data version with what a search sees: the wearer small and far, standing still, sitting or crouched, partly hidden, and entering the frame from the edge as the camera turns. A second video test set adds sweep clips (the camera turns past a still target, and past look-alikes only).
- **Exit (proposed):** in simulation the target is found in 9 of 10 runs inside the flight-time budget with no lock on the decoy; in the field 3 finds in a row, each ending with the wearer in the central 40% of the frame for 30 seconds, and every injected fault ending in a hover or a hand-back.

### Checkpoint 4. Forest readiness: measurements, no flight under trees
All of this is free, and it decides how checkpoints 5 to 7 are flown.
1. **Survey the forest area** with a tape: spacing between trunks, trunk widths, height of the lowest branches, undergrowth, and one clear path through. These numbers build the simulated forest.
2. **GPS under the trees.** Carry the powered drone, props off, along the planned routes at flight height, in the season the flights will happen. Log satellite count, the estimator's horizontal and vertical accuracy, and whether PX4 would have accepted Position mode throughout.
   - **Gate:** a valid position the whole way, with reported horizontal accuracy under about 3 m (proposed): fly on GPS. Otherwise item 5 decides.
3. **The shirt under trees, in renders.** Under-canopy stills and clips from the data version below: dappled light, shade, trunks half hiding the wearer. Score the stock detector and the shirt classifier on them.
   - **Gate:** the person found in 90% of frames where at least half of them shows, and the identity tests in the Tracking design still pass.
4. **Seeing obstacles on the Pi 4.** Use the under-canopy renders and clips below, which carry exact depth. Compare three methods on the Pi: depth from a single image with a small network at low resolution; a trunk and branch detector trained on renders; image-motion cues. Test the person detector running on the AI Camera itself, which would leave the Pi's processor for this.
   - **Gate (proposed):** every trunk 10 cm or wider in the flight path reported by 4 m, at 3 updates a second or more, with the person detector still inside the Stage 0 speed gate. Miss it and the forest flights keep to the edge and clearings. The first real check is checkpoint 5's soft obstacles in the open.
5. **Position from the camera.** Build and score a position estimate from the camera and the Pixhawk's motion sensors: first on simulated flights where the true path is known, then on rendered fly-through clips with the exact camera path, then at speed on the Pi. On the carried walk of item 2 the Pi runs it and logs its position against the GPS track (numbers only; no video is kept or needed).
   - **Gate:** drift under about 1 m over a 60 m path (proposed) at the rate PX4 needs: use it where GPS fails. Otherwise flight stays where GPS holds.
6. **Height hold.** From the checkpoint 2 logs, read how far the height wandered. That sets the lowest safe height under branches.
- **Simulate (Gazebo):** switch GPS off and degrade it in flight with PX4's fault commands, and record what PX4 and the node do: this is the under-tree failure rehearsed in the open. The simulated camera, motion sensors and true path give the first score for item 5.
- **Train (Blender):** a new data version from the four tree scenes with the camera under the canopy at 2-3 m: write out exact depth and trunk outlines with each still (the renderer has both for free) to train the trunk detector and to score single-image depth. Rendered fly-through clips with the exact camera path score item 5 on realistic images. A copy of the forest area's layout, built from item 1's survey, puts the trunks where they stand; it is not tuned to footage.

### Checkpoint 5. Follow among obstacles
- Three layers, each proven before the next: **brake** (stop and hover when something is in the path), **step aside** (move toward the freer side while keeping the wearer in frame), **path** (pick a way through two or more trunks). The speed cap under trees is 0.5 m/s (proposed), set from the measured update rate and delay.
- Real flights start in the open field against soft obstacles (cardboard tubes, pool noodles on stakes), then among a few widely spaced trunks at the forest edge, following the path the wearer just walked.
- **Simulate (Gazebo):** a forest world from `make_world.py`: trunks placed at random to the surveyed spacing and widths, the walker on a path between them, contact sensing to count touches. PX4's stock depth-camera drone gives true depth, used two ways: with added delay, noise and gaps to test the three layers on their own (as the identity check's truth mode does), and to score the camera-only estimate.
- **Train (Blender):** obstacle sensing is trained and tested on the under-canopy renders and clips from checkpoint 4, never on Gazebo's images. A third video test set adds follow-through-trees clips with per-frame depth truth.
- **Exit (proposed):** 10 of 10 simulated follows of 30 m with no contact; 10 approaches to a soft obstacle all stopped at 1.5 m or more; 3 follows of 30 m among trunks with no stick input except mode switches.

### Checkpoint 6. Forest patrol
- Plan the route on the map: a line inside `Forest4Drone`, set in from the boundary and laid through the widest gaps the checkpoint 4 tape survey found. The route is not taught by carrying the drone, and no markers are placed (the owner, 2026-12-10). The drone does not have to hold the line exactly: it may slide off it as long as it stays inside the boundary and clear of objects.
- Fly it at the checkpoint 5 speed with the brake layer always on. Something in the way is handled by checkpoint 5's layers (brake, then step aside); when those cannot clear it, hover and hand back. On the flight-time figures above it is flown in two halves or launched from the forest edge.
- **Simulate (Gazebo):** the forest polygon from the KML filled with trunks to the survey, the planned route, the position source checkpoint 4 chose with its measured error (so the route slides as it would in flight), and a box dropped on the route for the blocked-path test.
- **Train (Blender):** nothing new beyond checkpoint 5's data.
- **Exit (proposed):** 3 patrols of the planned route that stay inside the boundary with no contact and no stick input except mode switches, and a blocked-path test that ends in a hover.

### Checkpoint 7. Hide and seek
- The full flight: take off, travel to the forest area, search it by the planned route with the all-round sweep, find the shirt, lock, hold the wearer in frame, then return on the pilot's command or the battery limit.
- Where checkpoint 4 limits flight under the trees, the same flight is flown along the forest edge and clearings, or from above the treetops with the camera tilted down in the season when the branches are bare.
- **Simulate (Gazebo):** the whole flight at the real shapes: the building block, the gap between the areas, the forest polygon with trunks and a still figure hidden at a random place, a decoy walking, with the Pi in the loop and the battery return armed.
- **Train (Blender):** the final shirt classifier and detector are scored on all the video test sets and on the forest copy, by the rule that every data version is scored on every set.
- **Exit (proposed):** 3 finds in a row with the helper hiding in a different place each time, unknown to the pilot; no lock on a second person; all faults ending safely; logs and video for each.

## What makes the demo stronger (in order of value for effort)
1. The same C++ node in simulation and on the real drone, with both logs plotted together.
2. An in-flight latency table (median and 95th percentile).
3. A failsafe on camera: cover the lens and it hovers; kill the Pi and PX4 takes over.
4. A slow walking-pace follow.
5. Identity results from the flights' own logs and from held-out simulated clips: wrong switches with a second person in the frame.
6. A small PX4 module in C++ running on the Pixhawk itself, such as a speed limiter on Offboard setpoints, tested in simulation first.

## Main risks
- **Trees (checkpoints 4 to 7):** GPS may not hold under cover, no camera method sees thin twigs, and the props are unguarded. The checkpoint 4 measurements decide how much of the forest flying happens.
- **Used ESCs and motors are unidentified:** expected 12 A SimonK ESCs and 2000KV motors, unconfirmed. Check the labels and current draw before trusting them; replacements need soldering, so the step up is a different frame.
- **The stock person detector at the Pi's input size** loses the target in fog and long back views in the simulated video test (2026-12-05); it, not the shirt classifier, limits the Pi path.
- **Renders may not carry over to a real camera:** the first classifier already found a shortcut in the renders. The plan does not wait for more footage (owner, 2026-12-08): held-out simulated tests decide until the drone's own camera gives the first real check in Stage 3.
- **Supply and prices:** FCC rules restrict new authorizations for foreign drone parts; re-check prices before ordering.
- **First-time pilot:** expect at least one crash. Spare props are on the checklist.
- **Winter wind and cold batteries** will cancel some sessions. Short flights (about 4-6 minutes estimated for a 1300 mAh pack; the 1800 mAh is untimed).
- **The club may refuse** multirotors or autonomy. If no site is found, stop at simulation and spend nothing.
- **Time:** about 130-200 hours (estimate).
