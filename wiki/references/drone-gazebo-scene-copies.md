---
title: >-
  Gazebo copies of the Blender scenes: how a copy is made, checked and flown
category: references
tags: [drone, simulation, gazebo, blender, forest, hide-and-seek]
sources:
  - conversation:2026-12-08
  - "local: sim/gazebo/scene_layout.py, sim/gazebo/make_world.py, tools/layout_check.py, tools/scene_flight.sh"
  - "local: sim/environments/grass_trees/check/report.json, sim/environments/pine_ridge/check/report.json (not in git)"
created: 2026-12-08T00:00:00Z
updated: 2026-12-09T19:50:00Z
summary: >-
  Steps 1 to 3 of phase 10A, built 2026-12-08 for Grass and trees and Pine Ridge: a script reads each Blender scene into a layout file (ground, trunks, crowns, boxes, launch point), a builder turns the layout into a Gazebo world of plain shapes, and a check compares the two. Both copies pass the check and PX4 took off and landed in both; Pine Ridge runs at half of real time with software drawing. What was found on the way, and what the copies still cannot show.
provenance:
  extracted: 0.85
  inferred: 0.12
  ambiguous: 0.03
base_confidence: 0.8
lifecycle: draft
lifecycle_changed: 2026-12-08
---

# Gazebo copies of the Blender scenes

The owner's aim (2026-12-08): in Gazebo the layout of a place matters more than how it looks, so the drone can be guided through the places the training images show and tested there. This page records how the first two copies were made and what was learned. The plan is phase 10A of `docs/SIM_PLAN.md`; the commands and every measured figure are in `docs/SIM_SETUP.md` (section "Phase 10A").

Related: [[references/drone-forest-simulation-and-gps]] (why scenes are rebuilt from shapes instead of imported), [[references/drone-gazebo-wsl-memory-leak]] (why the server draws in software), [[references/drone-synthetic-shirt-data]] (the scenes themselves), [[projects/drone/drone-project-overview]].

## The three parts

| Part | File | What it does |
|---|---|---|
| Layout exporter | `sim/gazebo/scene_layout.py` | Run by Blender without a window. Sets the scene up the way the renders do (the composer for Grass and trees, render density where `env_scenes.py` asks for it), then writes `sim/environments/<scene>/layout.json`. Saves nothing to the scene. |
| World builder | `sim/gazebo/make_world.py --layout <scene>` | Writes `sim/gazebo/worlds/scene_<scene>.sdf`, a record of what it holds, and meshes in `sim/gazebo/models/scene_<scene>/`. `run_sim.sh --world scene_<scene>` starts it and builds it first if it is missing. |
| Copy check | `tools/layout_check.py` | Three stages: measurements in Blender, Gazebo's view of the copy from five camera poses, then the score against the pass marks. |

Everything made from the downloaded scenes (layouts, worlds, meshes, check results) stays out of git; the scripts are in git and rebuild a copy with one command each.

## How a layout is read from a scene

- **Ground:** down-casts onto the scene's ground objects on a 0.5 m grid over the search box plus 10 m. A flat scene is written as a plane. Under dense pine crowns a ray from above meets hundreds of needles before the ground, so where that fails the ray is sent up from below the ground instead.
- **Trees:** every evaluated instance taller than 3 m, scattered ones included. The mesh is sampled (vertices plus a point every 0.1 m over larger faces), cut into height slices (0.5 m up to 6 m above the ground, 2 m above that), and the points of each slice are grouped into clusters. Each cluster gets a small enclosing circle, and circles that stack are joined into upright cylinders. 0.1 m is added to every radius for the sampling.
- **Trunks:** clusters between 0.2 and 1.2 m above the ground that are under 1 m in radius. The lowest branch is the first slice where something reaches more than 0.3 m outside a trunk.
- **Everything else** that rises more than 0.2 m becomes a box turned about the vertical.
- **Standable ground:** the renders' own rule (`env_test.py`), on a 0.5 m grid over the search box.
- **Launch point:** a level standable spot with the most open air round it (4 m, else 3 m and so on), nearest the middle of the search box. Gazebo's origin is that point with the same axes as Blender; the layout records the offset back.

## What was found

1. **Grass and trees plants 15 trees, not 25.** The composer draws 25 placements (22 in the ring, 3 inside), but 10 of them pick `oaktree3`, which it skips. 14 stand in the ring and one inside the search box. The five birch objects are each a clump of three trunks, so the layout lists 25 trunks.
2. **The plan's trunk rule needed more than vertices.** The oak meshes have almost no vertices on the trunk (one vertex between 0.2 and 1.2 m), so the faces are sampled; and one object can hold several trunks, so the low slice is clustered instead of taking one median.
3. **Shapes that enclose the mesh pass the check without an added margin.** The check asks whether geometry lies within 0.3 m of a point. Measured sizes plus the 0.1 m sampling allowance already pass (0.0% and 0.35% against a 1% limit), so the collision shapes are the drawn shapes. `--margin` can still grow them.
4. **Each collision shape costs Gazebo time at every step.** Pine Ridge with all 2,297 shapes ran at 0.93 to 0.96 of real time with physics alone (no camera, no PX4); with 1,298 it ran at 1.00. Drawing every shape as its own visual doubled the entity count and the memory (1.5 GB against 0.96 GB) without changing the speed, so all shapes of a kind are now drawn as one mesh and only the collisions stay separate.
5. **Pine Ridge's grass clumps are left out of its world.** 999 clumps rise 0.2 to 1 m; they are in the layout as boxes. None of the 2,000 test points was solid in Blender because of grass alone (the blades are too thin and sparse for the rays), so leaving them out costs nothing in the check and brings the physics back to real time. The choice is recorded in `SCENE_BUILD` in `make_world.py`.
6. **Pine Ridge has no clearing.** The only standable spots with 3 m of open air round them are at the south edge of the terrain, so the launch point is there, 19.5 m from the middle of the search box. The best spot inside the forest has 1.8 m.
7. **Pine Ridge holds 38 trees that stand off its terrain:** a row of 35 north of it and the scatter's three template trees to the south-east. For these the exporter takes the object's own origin as the ground line when it lies near their foot. They are in the renders, so they are in the copy; in Gazebo most of them stand beyond the ground mesh with nothing under them, as in Blender. (Round the terrain the mesh carries on a little way at the edge's height, drawn grey, so a drone that strays has ground under it.)
8. **Software drawing, not the shape count, limits Pine Ridge.** See the flights below.
9. **The lawn of Grass and trees renders black from straight above** (its grass is upright cards that shade the base), so the top-down pictures show the trees and trunk cross-sections on a black square. The trunk check is by rays, not by the picture.

## Results (2026-12-08)

| | Grass and trees | Pine Ridge |
|---|---|---|
| Trees, trunks | 15, 25 | 213, 213 (175 on the terrain, 154 of them in the search box) |
| Shapes in the world | 187 cylinders | 1,267 cylinders (the layout's 999 grass boxes left out) |
| Ground | plane | mesh, 25,864 triangles, 0.5 m grid |
| Points solid in Blender but free in the copy (limit 1% of 2,000) | 0 (0.0%) | 7 (0.35%), all near trees |
| Ground height difference | 0.000 m everywhere | 0.002 m at the median, 0.052 m at worst |
| Trunks found again by rays, worst offset (0.2 m asked) | 25 of 25, 0.016 m | 213 of 213, 0.135 m |
| Five camera poses: pixels of trees under a shape in Gazebo's frame | 100% at each | 100% at each for trees; the left-out grass clumps show uncovered in three views |
| Points free in Blender but inside a shape (how much the copy overstates) | 3.8% | 24.4% |
| Share of points 1.5 to 2.5 m up that are outside every shape | 98.4% | 82.7% |

## Flights in the copies (2026-12-08, server drawing in software)

| | Grass and trees | Pine Ridge |
|---|---|---|
| PX4 ready after the start command | 20 s | 22 s |
| Takeoff, hover, landing | held 5.00 m, landed and disarmed by itself | held 5.01 m, landed and disarmed by itself |
| Real-time factor over a 40 s hover | 0.934 | 0.505 |
| Camera frames per real second (30 per simulated second in both) | 28.0 | 15.2 |
| Gazebo server | 6.7 processor threads, 1.24 GB | 10.8 threads, 1.64 GB |

- The simulation waits for every camera frame, so slow drawing slows everything. Pine Ridge's physics alone holds real time; its drawing in software does not, and thinner worlds do not fix it (0.56 as built on the ground, 0.66 with shapes casting no shadows, 0.67 with one trunk and one crown cylinder per tree).
- Drawing on the graphics card (2026-12-09, during route flights): Pine Ridge ran at 0.997 of real time, so timing-dependent tests there should use card drawing.
- Three older Gazebo processes left running in WSL were alive during these flights and may have affected the figures.
- The drone only took off and landed at the launch point. Nothing was flown into a shape.

## What the copies cannot show

Leaves, twigs, grass, light and weather, and anything thinner than the shapes. A crown is a stack of filled cylinders, so the gaps between real branches are closed: a path that is clear in Gazebo is clear in Blender, not the other way round. Gazebo's frames stay plain, so the shirt classifier is not judged on them.

## Hand-over (2026-12-09 evening): state of the Gazebo work

Written when this session stopped so a new session can carry on with the test chain. Plans and figures live in `docs/SIM_PLAN.md` (phases 10 and 10A) and `docs/SIM_SETUP.md` (one section per step, with commands); the session's detailed records (every command, figure and failure, no coordinates) are in the shared notes folder `session-notes\` as `phase10_site_routes.md` and `phase10_blender_lane.md`.

### Owner decisions that shape the next steps (2026-12-09)
- The Gazebo copies only need to be similar courses for flying the logic through; when precision costs simulator speed, coarsen and record.
- No Blender flight playback: Gazebo flights, and replays of Gazebo recordings through `vision_replay`, tune the logic. Detection is judged on the Blender video test set.
- Gazebo should carry the real people and shirt models (MPFB people from `people.py`) and the node should run the Pi's own models there: the camera model is stock YOLO11n at 640 with the 4:3 picture squeezed (the owner's choice for the AI Camera), the Pi's fallback is the 320 NCNN model, identity by the 128 px shirt classifier. The tuned detector `det_v3.2_a` is to be tried. Camera noise may be tested; the propeller stays in view.

### Done, with numbers
| Piece | Result | Where |
|---|---|---|
| Copies (10A steps 1-4) | Grass and trees (187 shapes), Pine Ridge (1,267), Winter Forest (2,333 collision shapes; 3,499 trunks within 0.048 m), City (2,042 boxes, 1,917 collide). All pass the copy check; flights at 0.999-1.000 of real time, 30 fps, Gazebo on the AMD card | SIM_SETUP "Phase 10A, steps 1 to 3" and "Phase 10A step 4"; outputs in `sim/environments/<scene>/check/` |
| Routes (10A step 5) | 10 of 10 in Grass and trees (3 m, closest 2.01 m) and Pine Ridge (1.5 m, along its edge) | `tools/plan_route.py`, `score_route.py`, `route_flights.sh`; node `source=route` |
| Figures and phase 6 (10A step 6) | Grass and trees 10 of 10 with stock YOLO and colour identity. Pine Ridge 10 of 10 with true boxes, 0 of 10 with stock YOLO (it finds the blue figure in 22% of frames at 100-160 px against dark trunks, 39% with `--look light`) | `tools/scene_phase6.sh <scene> 10 125` (options `LOOK=`, `DRONE=`, `PEOPLE=`, `FLIGHT_LOG=`, `VIDEO_RUN1=1`) |
| Site world (phase 10 steps 1-2) | House patrol lap flown, geofences uploaded; house block a placeholder until taped | `tools/kml_site.py`, `make_world.py --site`; outputs git-ignored (they show where the building is) |
| GPS error switch (step 6) | Stock 0.025 m rms, open 1.74 m, under trees 5.45 m | `sim/gazebo/px4_patches/`, built in `~/PX4-gpsnoise` |
| QAV250 model (step 4, estimated 0.73 kg) | Hover throttle 0.598, holds within 4 cm, real time; one phase 6 run passed | `run_sim.sh --model qav250`, `sim/gazebo/models/qav250/`, `params/qav250.params` |
| Textured looks (step 3) | Four tree models; 50/100/200 trees at real time; `--look textured` real time in Grass and trees, City, 0.974 Pine Ridge | `sim/gazebo/export_trees.py`, `make_world.py --look textured` |
| Flight playback (step 8, now stopped) | One flight; frames 86-168 rendered; node locked 0.92 on Blender vs 0.93 on Gazebo frames. Grass is the render cost (25% grass = 4x faster) | `tools/flight_log.py`, `env_video.py --flight`, `tools/flight_score.py` |
| MPFB people in Gazebo (step 7) | Target in the shirt plus red, look-alike and plain-blue people, walking and idle, 12k triangles each, real time | `sim/gazebo/export_shirt_person.py`, `mpfb_figures.py`, `make_world.py --people mpfb`, models `actor_shirt`, `actor_mpfb_*` |

### Unfinished, with the next step
1. **People lean forward about 33 degrees while walking.** Blender 4.2's COLLADA export animates only 17 of 39 bones. **Fixed 2026-12-09 17:45** (audit finding 79): the exporter now keeps bones whose pose never changes (`keep_flat_curves`), and the armature object's own constant animation is cut from the file; all 39 joints match the keyed walk (`tools/figure_pose_check.py`), the figures walk upright on their scripted paths (`docs/sim-reference/gazebo-mpfb-lean-fix.jpg`).
2. **Shirt classifier in the node:** exported to NCNN as `sources/downloads/yolo/ncnn/shirt_cls_v3.2_a_128_s1_ncnn_model` (v3.2_a_128, seed 1) and scored in replays. **Run closed loop on the MPFB people 2026-12-09 evening** (finding 79): it locks front and side views and calls the plain back "not target" in Grass and trees, so every run lost the lock at the first back view.
3. **The Pi's models closed loop:** replays are scored (below). **Flown 2026-12-09 17:42-18:53** with the MPFB people and the classifier (finding 79; `tools/chain_gazebo_leg.sh`, SIM_SETUP "The test chain's Gazebo leg"): all three detectors see the target 97-100% of the time, Pine Ridge included; the Pine Ridge stock-figure runs with colour identity listed next were not repeated. First command: `BUILD=~/build/shirt_node_dettune bash tools/scene_phase6.sh pine_ridge 10 125 detector_model=/mnt/g/DroneProject/sources/downloads/yolo/ncnn/yolo11n_640_ncnn_model detector_size=640 detector_resize=squeeze`, then `det_v32ft416_640_ncnn_model`, then `det_v32ft416_320_ncnn_model detector_size=320 detector_resize=letterbox`; then the same with `PEOPLE=mpfb identity=classifier classifier_model=/mnt/g/DroneProject/sources/downloads/yolo/ncnn/shirt_cls_v3.2_a_128_s1_ncnn_model classifier_size=128` once the walking pose is fixed.
7. **Camera noise:** Gazebo's camera `<noise>` loaded but never showed in the picture (0.14 of 255 levels of spread at stddev 0.02, on both cards); the edits were taken out. **Added in the node 2026-12-09** (`sim_noise_sd`, levels of 255) and run in Grass and trees at 3 and 6 (finding 79): at 6 the drops doubled.
4. **Winter Forest textured** runs at 0.677: fewer textured trees (`within` in `TEXTURED`) or no tree shadows. No PX4 flight in any textured copy yet (`bash tools/scene_flight.sh pine_ridge_textured 40 --server-gpu --no-qgc`).
5. **Desert Highway, Grassland, Summer Garden** have no copies.
6. **Pine Ridge with a detector that sees the target,** and the light-colour run on a quiet PC (the last one ran at 0.73 of real time under load).

### Pitfalls a newcomer will hit
- **One PX4 SITL at a time.** Check `pgrep -x px4` in WSL (Ubuntu-24.04) first; other sessions use it too.
- **Gazebo draws on the AMD RX 6700 XT** through Mesa's d3d12 driver (`run_sim.sh` default, or source `sim/gazebo/mesa_env.sh` with `GALLIUM_DRIVER=d3d12`, `MESA_D3D12_DEFAULT_ADAPTER_NAME=AMD`). Never software drawing. A Blender render on the AMD card at the same time fits a Gazebo driver crash seen 2026-12-09; the audit session's queue now starts no AMD render while `gz sim` runs. Processes started with the variables in their environment show as a bare `gz sim` in `ps`.
- **Memory:** WSL can take 29 GB; two model exports plus a Blender job made WSL fail ("Catastrophic failure, E_UNEXPECTED"), fixed by `wsl --shutdown`. Check `free -g` (6 GB) and Windows free memory (10 GB) before heavy jobs.
- **Git Bash to WSL:** `export MSYS_NO_PATHCONV=1`; anything with `$` goes in a script file.
- **`NAV_DLL_ACT`:** without QGroundControl PX4 never reports ready; `scene_flight.sh` sets it to 0 and restores 2. PX4 keeps parameters between runs; `run_sim.sh` re-applies per-model files (`x500.params`, `qav250.params`).
- **Blender:** Cycles crashed every 5-12 frames with persistent data on when the scene changes between renders; render with it off (`env_video.py` flight mode, `env_render.py --no-persistent`). `env_video.py --frames` is start and count, not start and end. Blender 5.x has no COLLADA export (use 4.2).
- **Shared scratch folder:** agents overwrote each other's same-named scripts; use a prefix.
- **Heads tipped back about 20 degrees** in every mocap-posed render (audit finding 66; the fix belongs to the next data version).
- **Generated worlds, layouts and models are git-ignored** (`sim/gazebo/worlds/scene_*`, `site_*`, `sim/gazebo/models/*` except `qav250`, `actor_shirt`, `actor_mpfb_*`); the scripts rebuild them.

### The Pi's models and the tuned detector, scored on replays (2026-12-09)
Node `vision_replay`; recall = target in view and a track matched to it (IoU 0.3); lock = share of target-visible frames locked / back views held / wrong-lock events, with the shirt classifier v3.2_a_128 seed 1. Full tables, commands and paths: SIM_SETUP "Tuned detector and camera noise (2026-12-09)"; outputs in `sim/shirt_render/runs/node_det_2026-12-09/`.

| Video test set 1, centre 4:3 (camera shape) | all | 8-10 m | 10-12 m | 12-15 m | fog | lock |
|---|---|---|---|---|---|---|
| stock 320 letterbox (Pi fallback) | 89% | 89% | 93% | 52% | 26% | 0.76 / 0.54 / 2 |
| tuned 320 letterbox | 99% | 99% | 100% | 93% | 100% | 0.88 / 0.66 / 2 |
| stock 640 squeezed (camera model, float) | 97% | 94% | 99% | 95% | 87% | 0.88 / 0.66 / 6 |
| tuned 640 squeezed (float) | 99% | 99% | 100% | 91% | 98% | 0.88 / 0.66 / 2 |

- The camera runs the 640 model in 8 bits (1-4 points lower on this test earlier the same day); float stands in because 8-bit takes 2.3 s a frame on the PC.
- Gazebo replays (targets under 8 m; a drop reflects the copies' look, not the model): Pine Ridge plain stock 320 63% (side views 22%) against tuned 99% and stock 640 squeezed 67%; colour lock 0.81 with stock 320, 0.99 with tuned 640. With the colour check the tuned detector had 10-11 short wrong-lock events in that clip against 0-1 for stock; not looked into.
- Node key added: `detector_resize = letterbox | squeeze` (default letterbox); build `~/build/shirt_node_dettune` has it, `~/build/shirt_node_routes` does not.
- Models in `sources/downloads/yolo/ncnn/`: `yolo11n_640_ncnn_model`, `det_v32ft416_320_ncnn_model`, `det_v32ft416_640_ncnn_model`, `shirt_cls_v3.2_a_128_s1_ncnn_model`.

### Still running when this was written
Nothing: no PX4, Gazebo, Blender or replay of this session's (checked 2026-12-09 about 17:15).

## Not built yet

See the hand-over section above (2026-12-09): three scenes without copies, the people's walking pose, the classifier export, and the open runs.
