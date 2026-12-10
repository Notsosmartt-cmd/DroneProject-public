# Local PX4 patches

Changes to PX4 v1.18.0 that this project builds in a separate copy of the PX4 tree. The shared tree
(`~/PX4-Autopilot` and its `build/`) stays stock; nothing here touches it.

## gps_error_switch.patch (SIM_PLAN phase 10, step 6)

Makes the simulated GPS error settable while flying. It changes only PX4's Gazebo bridge
(`src/modules/simulation/gz_bridge/`: `GZBridge.cpp`, `GZBridge.hpp`, `parameters.yaml`).

### What it adds

One mode parameter, `SIM_GPS_ZONE`, read on every GPS sample, so `param set` takes effect in flight:

| Value | Mode | What the drone's GPS reports |
|---|---|---|
| 0 (default) | Stock | PX4's own noise model and reported values, through the unchanged code path |
| 1 | Open sky | zone preset (table below) |
| 2 | Forest edge | zone preset |
| 3 | Under trees | zone preset |
| 4 | Custom | `SIM_GPS_ERR_H`, `SIM_GPS_ERR_V`, `SIM_GPS_ERR_TAU`, `SIM_GPS_JMP_RT`, `SIM_GPS_JMP_SZ`, `SIM_GPS_VEL_SC`, `SIM_GPS_EPH`, `SIM_GPS_EPV`, satellites from `SIM_GPS_USED` |
| 5 | Zone map | the preset of the zone the drone is in, from polygons in the file named by `PX4_GPS_ZONE_MAP` |
| 6 | Trace | error offsets, reported accuracy and satellites replayed from the file named by `PX4_GPS_TRACE` |

- `SIM_GPS_USED` below 4 still means no fix in every mode, so the existing satellite-drop test works unchanged.
- In modes 1 to 5 the error is a slow wander (first-order Gauss-Markov: standard deviation and correlation time
  per zone) plus occasional jumps that decay over the same time. Coming from mode 0 the error starts at zero and grows
  over the correlation time, as when flying in under trees. Velocity noise is PX4's own process, scaled.
- If a mode cannot start (file missing or empty), the bridge prints an error and stays on the stock model.
- `gz_bridge status` in the PX4 shell prints the mode, the zone the drone is in, the applied offset and the reported
  accuracy and satellites.
- Unlike the stock model, the east offset is converted to degrees with cos(latitude), so it is in true metres.

### Zone presets (first values, 2026-12-08)

| | Open | Forest edge | Under trees |
|---|---|---|---|
| Horizontal error, RMSE (2-D) | 1.9 m | 3.2 m | 4.5 m |
| Error per axis, 1-sigma | 1.34 m | 2.26 m | 3.18 m |
| Vertical error, 1-sigma | 2.85 m | 4.8 m | 6.75 m |
| Correlation time | 60 s | 30 s | 15 s |
| Jumps per minute, size per axis | none | 0.5, 1.5 m | 1, 3 m |
| Velocity noise | stock | 2 x stock | 4 x stock |
| Reported eph / epv | 1.9 / 2.85 m | 3.2 / 4.8 m | 4.5 / 6.75 m |
| Reported HDOP / VDOP | 0.8 / 1.2 | 1.3 / 2.0 | 2.0 / 3.0 |
| Reported speed accuracy | 0.4 m/s | 0.6 m/s | 1.0 m/s |
| Satellites used | 16 | 12 | 9 |

Sources: the open and under-trees horizontal figures are the low ends of the uncorrected receivers in the
smartphone study in the journal Forestry, vol. 90 (open RMSE 1.90-2.36 m; under leafless trees 4.51-6.72 m; leaves on
4.96-11.45 m), as listed in `wiki/references/drone-forest-simulation-and-gps.md`. Everything else in the table is an
estimate: the forest-edge figure (placed midway), vertical = 1.5 x horizontal RMSE, reported accuracy equal to the
true error, correlation times, jumps, DOP, speed accuracy and satellite counts. They are to be replaced by the
carried-walk log of checkpoint 4 (edit `GPS_ZONES` in `GZBridge.cpp`, or use mode 4 or 6 without rebuilding).
For leaves-on conditions use mode 4.

The under-trees preset fails PX4's default GPS checks for starting GPS use (`EKF2_REQ_EPH` 3 m, `EKF2_REQ_EPV` 5 m,
`EKF2_REQ_SACC` 0.5 m/s, `EKF2_REQ_PDOP` 2.5); the forest-edge preset fails the speed-accuracy check. That is the
point of the test, not a fault in the switch.

### File formats

Zone map (`PX4_GPS_ZONE_MAP`): one polygon per line, the zone name (`open`, `edge` or `trees`) then the corner
points in Gazebo world metres, x east and y north, separated by spaces or commas. `#` starts a comment. Outside
every polygon is open sky; where polygons overlap, the last one listed wins (list `edge` before `trees`).

```
edge   6,-30  60,-30  60,30  6,30
trees 14,-30  60,-30  60,30  14,30
```

Trace (`PX4_GPS_TRACE`): CSV rows `t_s,dn_m,de_m,dd_m,eph_m,epv_m,nsat`: time in seconds, the error offset north,
east and down in metres, the reported accuracies, and the satellites used (below 4 = no fix). Lines that do not
start with seven numbers (a header, `#` comments) are skipped. Offsets and accuracies are interpolated between rows,
satellites step. Playback starts when mode 6 is selected and loops.

### Apply and build (in WSL)

Copy the PX4 tree without its build folder (a local copy, about 3 GB, no download), apply the patch, build:

```
rsync -a --exclude=/build/ ~/PX4-Autopilot/ ~/PX4-gpsnoise/
cd ~/PX4-gpsnoise
git apply /mnt/g/DroneProject/sim/gazebo/px4_patches/gps_error_switch.patch
make px4_sitl_default
```

A `git worktree` of the shared tree would need its submodules fetched again from the internet; the copy reuses the
ones already on disk. The first build took about 2 minutes here with ccache warm (2026-12-08).

### Run

`run_sim.sh` already takes the PX4 tree from `PX4_DIR` (default `~/PX4-Autopilot`), so the patched build is opt-in
and the default is unchanged:

```
PX4_DIR=~/PX4-gpsnoise PX4_GPS_ZONE_MAP=/path/zones.txt PX4_GPS_TRACE=/path/trace.csv \
  bash sim/gazebo/run_sim.sh --server-gpu
# in the PX4 shell, or from QGroundControl's parameter page:
param set SIM_GPS_ZONE 3
gz_bridge status
```

PX4 saves parameters in the build's own parameter file, so a mode set in one run is still set at the next start of
the same build. Put `SIM_GPS_ZONE 0` back at the end of a run, or start with `PX4_PARAM_SIM_GPS_ZONE=0` in the
environment. The stock build does not know these parameters.
