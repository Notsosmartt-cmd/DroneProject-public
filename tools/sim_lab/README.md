# Isolated Gazebo attempts

Run these commands from the repository root in PowerShell. The bundled case
uses the existing crossing course, camera profile and node configuration.

```powershell
python -I tools/sim_lab/run.py tools/sim_lab/scenarios/crossing_smoke.json sim/flights/crossing_plan --dry-run
python -I tools/heavy_guard.py run --lane gazebo crossing-smoke -- wsl.exe -d Ubuntu-24.04 --cd /mnt/g/DroneProject -- python3 -I tools/sim_lab/run.py tools/sim_lab/scenarios/crossing_smoke.json sim/flights/crossing_attempt_1 --build /home/user/build/shirt_node_places17
python -I tools/sim_lab/score.py sim/flights/crossing_attempt_1
```

The capture stage uses WSL and the project’s existing Gazebo, PX4, truth and
follow entry points. The scoring stage uses the host Python with NumPy. Choose
a fresh directory for every attempt. The manifest records the case, hashes
and transport partition. The attempt record preserves lifecycle events and
any capture failure. Reuse the scenario with a new directory to repeat it.

The transport partition and process groups are private to the attempt. PX4
parameters, dataman and logs go in its working directory. The PX4 and node
UDP ports are still exclusive, so live capture checks for a running PX4 and
occupied ports. Run every live attempt via the existing Gazebo lane guard.

```powershell
python -I tools/sim_lab/compare.py sim/flights/crossing_attempt_1 sim/flights/crossing_attempt_2
python -I tools/sim_lab/test_scenarios.py
python -I tools/audit/test_sim_run_report.py
```

Comparison checks scenario fields and captured hashes before treating runs as
matched. An intentionally varied field can be specified by its full name
using `--allow-change`, for example `--allow-change scenario.seed`. The
comparison also includes capture outcome and the score, if present. A
successful capture means that the runner saved the necessary logs. Use the
score to judge the flight.

For the first matched course pair, add `--seeds 11`. Once the pair captures
and scores successfully, run the remaining seeds in a fresh series directory.

```powershell
python -I tools/sim_lab/baselines.py sim/flights/baseline_seed11 --build /home/user/build/shirt_node_places17 --seeds 11
python -I tools/sim_lab/baselines.py sim/flights/baseline_seeds12_15 --build /home/user/build/shirt_node_places17 --seeds 12 13 14 15
python -I tools/sim_lab/report_baselines.py sim/flights/baseline_seed11 sim/flights/baseline_seeds12_15
python -I tools/audit/test_camera_metrics.py
```

Framing is counted over received vision frames, from the first tracking state
through the last tracking, lost or holding state. The full window and the
12–18 second window each include frame and missing-truth counts. The bridge's
visibility flag and the box's framing are reported separately. The central
60% counts the horizontal box center on frames with projected truth. Legacy
scores still have their historical portrait dimensions.

For a follow that enters the lost state, pass the scored attempt directory to
`python -I tools/sim_lab/loss_trace.py`. It counts the preceding second and
the full loss interval separately. Any-detection counts include all people.
Target visibility comes from the simulator bridge, which can omit a target
that cannot be projected into the camera model.

Use `loss_projection.py` on a scored attempt to classify the torso's
projected position during each loss. It joins by simulation capture time and
uses the recorded camera intrinsics, pitch and offset. It tests geometry
without occlusion. Run `report_camera_pairs.py --landscape <series...>
--portrait <series...>` to compare matching seeds and courses. It accepts
only changes to the selected camera and its model files. For a final report,
add `--require-seeds 11 12 13 14 15` or list the seeds in the planned series.
This requires a scored capture for both profiles on both courses, including
runs where the controller ended on target loss.

### Visibility fixtures

```powershell
python -I tools/sim_lab/occlusion_fixtures.py sim/flights/visibility_cases
```

Each generated SDF has a companion 30 Hz geometry CSV and a shared manifest.
The camera pose, actor path and base world stay fixed across the clear, rail
and post cases. The absent case removes the actor. Use the manifest's
`figure_view_pose` with `tools/figure_view.py` in WSL and `DRONE_CAM=asbuilt`.
Check the generated SDFs with `gz sdf -k` and run image capture through the
Gazebo lane. Compare capture timestamps with the CSV and inspect the image
before treating a body-grid cover state as pixel-level truth.

Once the current Gazebo round has finished, capture and score all four cases
from the Windows host. Use fresh output directories.

```powershell
python -I tools/sim_lab/capture_visibility.py sim/flights/occlusion_fixture_v2 sim/flights/visibility_capture
python -I tools/heavy_guard.py run --lane rtx visibility_score -- python -I tools/sim_lab/score_visibility.py sim/flights/visibility_capture sim/flights/visibility_score
python -I tools/sim_lab/test_visibility_score.py
```

Capture stores raw PPM frames, the renderer logs and an input hash ledger.
Scoring writes a per-frame CSV, counts by coverage state and a matched review
sheet. The sheet includes the target-absent control. The detector reports
person proposals, not target identity, so those counts do not establish
false locks or tracking performance.

### Rendered visibility masks

`figure_view.py --segmentation` saves a semantic label map beside each RGB
frame. Each `--label ENTITY` assigns an actor or model the next positive
integer label. Keep the label order when scoring. Label 0 covers unlabelled
pixels, including scenery and shadows. Use labels only for offline scoring.

```powershell
python -I tools/heavy_guard.py run --lane gazebo post_masks -- wsl.exe -d Ubuntu-24.04 --cd /mnt/g/DroneProject -- env DRONE_CAM=asbuilt python3 -I tools/figure_view.py sim/flights/occlusion_fixture_v2/shirt_visibility_post.sdf --pose '0 0 2.242 0 0.3839724354387525 0' --start 20.5 --seconds 4.25 --fps 4 --segmentation --label target_blue --label fixture_occluder --out sim/flights/post_masks
python -I tools/sim_lab/score_masks.py sim/flights/post_masks sim/flights/post_masks/pixels.csv --classes target_blue fixture_occluder --baseline sim/flights/s21_visibility_capture_v2/post
```

The scorer requires exact simulation timestamp pairs and rejects unknown
label values. When a same-time RGB-only baseline is available, `--baseline`
also checks byte parity. The actor label represents all visible actor pixels.
Shirt and print coverage need their own labels or image review.

### Identity traces from moving-camera logs

```powershell
python -I tools/sim_lab/score_identity.py sim/flights/s20_asbuilt_seeds11_15/crossing_15 sim/flights/crossing_15_identity
```

The source directory must contain the vision CSVs and their paired controller
CSVs. `frames.csv` records the seen-track association, best and competing IoU,
the target's visibility and the control event. `summary.json` reports spans
within the active controller window and across the recorded run. Use `--margin`
to inspect association sensitivity and the legacy lock review for compatibility.
The moving-camera trace uses projected actor boxes. The fixed-camera semantic
masks describe rendered pixels in their own captures.
