# The drone's save states, in order

Each is a state of the drone an agent can go back to. Every folder has a README with what it holds and how to roll back; the same folder is on the Pi in
`~/save_states/` (with `rollback.sh`) and on B: in `DroneProject-SaveStates`. Never change one; make a new one before loading anything.

| # | Name | When | What it is | Flew as | Known-good |
|---|---|---|---|---|---|
| 1 | **first-follows-2026-12-20** | 2026-12-20, 12:32 to 13:21 | as first flown: camera angle wrong by 12 degrees, no box shift, 6 s search, false battery warnings, old video | **steady follow, far (about 4.4 m) and at head height**; findings 276, 280 | `data/known-good-2026-12-20` |
| 2 | before-angle-fix-2026-12-20 | 2026-12-20, 15:00 | 1 plus the 60 s search and the battery setting | not flown as such | `data/known-good-2026-12-20b` |
| 3 | angle-fix-flown-2026-12-20 | 2026-12-20, 15:44 | 2 plus the camera-angle fix and box shift | over the head, distance right; flight 42 fine, finding 283 | `data/known-good-2026-12-20c` |
| 4 | **system-log-2026-12-20** | 2026-12-20, 16:45 | 3 plus the video standard with a people count and the system log | flight 43: **loses the wearer under the picture near by, climbs and searches**; finding 286 | `data/known-good-2026-12-20e` |
| 5 | **follow-4m-2026-12-21** (**on the drone now**) | 2026-12-21, about 05:00 | 4 with the follow 4 m behind (was 2.5) | not flown yet; Gazebo with the real camera angle: straight walks and crouches 12 of 12 safe and following | `data/known-good-2026-12-21f` |

To go back to the state that followed best so far: **1** (`bash ~/save_states/first-follows-2026-12-20/rollback.sh` on the Pi; see its README for the battery setting).
To go back to the 2.5 m follow of flight 43: **4** (`bash ~/save_states/system-log-2026-12-20/rollback.sh`). The state on the drone now: **5**.
After any rollback: `python tools/pi_bench/known_good.py data/known-good-<that state>` on the PC.
