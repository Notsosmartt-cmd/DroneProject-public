# Save state 1: first-follows-2026-12-20

**The drone as it flew its first real follows (2026-12-20, 12:32 and 13:21; findings 276 and 280)**, before anything was changed. It followed steadily, about 4.4 m behind, but at head height much of the time (the camera angle in the program was 12 degrees wrong, F27), with false battery warnings, a 6 s search, the old video.

| Part | In this state |
|---|---|
| Pixhawk | pixhawk.params: `BAT1_R_INTERNAL` -1 (false warnings), everything else as now |
| Pi | program of git 09f907f, pi-follow.txt here: camera_pitch_deg -11.62, no box shift, no search setting (6 s), no system log |
| Radio | radio-slot1-model00.yml (TAKEOFF1, unchanged since) |

Same as data/known-good-2026-12-20 and the milestone archive B:\DroneProject-Milestones\2026-12-20_first-autonomous-follow (which holds the records and videos too).

## Roll back to it

1. On the Pi, the drone on the ground: `bash ~/save_states/first-follows-2026-12-20/rollback.sh` (program, source, settings; checked against pi.sha256).
2. The Pixhawk's battery setting back: on the Pi, shirt-node stopped, `~/venvs/mavproxy/bin/python /tmp/px4_params.py load /dev/serial0 FILE BEFORE.params` with a file holding the one line `1	1	BAT1_R_INTERNAL	-1	9`, then restart the Pixhawk. Or keep 0.016: it only changes the battery's percentage and warnings.
3. On the PC: `python tools/pi_bench/known_good.py data/known-good-2026-12-20` says READY (or only BAT1_R_INTERNAL differs, if step 2 was left out).
