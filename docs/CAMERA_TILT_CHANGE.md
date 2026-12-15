# When the camera's tilt changes

The tilt is one number, but the distance to the wearer, the height from the picture and the ground speed are all worked out from it. Do all of this each time the camera is moved, re-taped or knocked. How to measure it: [CAMERA_ANGLE_GUIDE.md](CAMERA_ANGLE_GUIDE.md).

## 1. Change one number

`camera_as_built` -> `tilt_down_deg` in `sim/flight_profile.json` (degrees below level), with a line in `tilt_source` saying when and how it was measured. Then:

```powershell
python -I tools/flight_profile.py --sync
```

```powershell
python -I tools/flight_profile.py --check
```

## 2. What follows by itself

| What | Uses the tilt for |
|---|---|
| The simulated camera (Gazebo) | where it looks |
| The node, when started by the simulator's scripts | the setting `camera_pitch_deg`, below |
| The truth and scoring tools (`DRONE_CAM=asbuilt`) | where the wearer really is in the picture |

Inside the node that one setting feeds: the distance from the wearer's feet, head and width; the height from the picture; the wearer's direction and the turn correction; the tracker's shift when the drone turns; and the ground speed.

## 3. What does not follow by itself

- **The real drone's settings.** `node/config/bench.conf` and `sim.conf` still hold the older assumed camera (upright, 25 degrees, 1280 by 960), and so does the Pi's copy. They change to the mounted camera when the node can read the rolled picture (problem F10). After that: `--sync`, then `bash tools/pi_node_sync.sh`.
- **The follow height and distance.** The best place moves with the tilt. Work it out, then fly it:

  ```powershell
  python -I tools/follow_geometry.py --tilt 22
  ```

  ```powershell
  python -I tools/follow_places.py run NAME --tilt 22 --places 200x250,180x300 --reps 2 --args "tracker_first_miss_gate_h=0.4"
  ```

- **The baseline flights.** Results flown at another tilt do not carry over.
- **The turn to the left and what is left of the roll.** Moving the camera for the tilt usually moves these too: measure all three.
- **The focus,** if the lens was touched.

## 4. What does not need redoing

The person detector, the shirt classifiers and their training pictures, the lock and tracker rules, the lens's width, the PX4 settings, the Pi timings. (The classifiers see a crop of the person, and the drone's height and distance set the angle they see them from, not the tilt. If the follow height or distance changes a lot, check that the training pictures cover it: `--check` lists the gaps.)

## How much an error matters

Worked out for the lens 2.0 m up and the wearer 2.5 m away: each degree the setting is wrong moves the distance read from the feet by about 0.09 m (0.12 m at 3.0 m). If the camera really points lower than the setting says, the wearer reads too far; if higher, too near. 

**Flown in the simulator (2026-12-12), the camera at 22 degrees:**

| The setting said | What happened |
|---|---|
| 18 or 20 | the follow never started (the wearer read farther than the 10 m limit for starting) |
| 22 | 1.10 m at the nearest |
| 24 | as near as **0.49 m** |
| 26 | as near as **0.20 m** |

Too large an angle is the dangerous side: the wearer seems to walk away while the drone closes in. **If you are not sure, enter the smaller figure,** and measure until repeated readings agree within a degree.
