# Save state 4: system-log-2026-12-20

The drone at about 16:45 on 2026-12-20: the state that flew the angle fix (angle-fix-flown-2026-12-20) plus two video and logging changes, both at the owner's word and both without any part in steering:
- the flight video's new standard with a people count (P11), and the `people` column of run_*_vision.csv;
- the Pi's own figures once a second in run_*_system.csv (CPU in all and per core, temperature, clock, under-voltage and throttling flags, memory, the camera chip's detector and DSP time, pictures dropped), CPU and any warning (LOW V, HOT) in the video (P12; system_log=true in pi-follow.txt).

Tested on the Pi without flying: 14.00 pictures a second before and after, picture to answer 8 ms in the middle; 1,504 checks pass. Same as data/known-good-2026-12-20e.

## Roll back
- To this state: `bash ~/save_states/system-log-2026-12-20/rollback.sh` on the Pi (it restores the program, its source and pi-follow.txt from this folder and checks them).
- To the state before these two changes, which flew at 15:44: `bash ~/save_states/angle-fix-flown-2026-12-20/rollback.sh`.
Then `python tools/pi_bench/known_good.py data/known-good-2026-12-20e` (or -20c) on the PC says READY.
On B: DroneProject-SaveStates\system-log-2026-12-20\pi-save-state.tar holds the Pi folder (the models are in angle-fix-flown-2026-12-20's archive; unchanged).
