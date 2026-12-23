# Save state 3: angle-fix-flown-2026-12-20

The drone as it flew its first real follow with the lens-angle fix (2026-12-20, 15:44, wiki finding 283), saved at about 16:10 at the owner's request.
It is the state to keep: over the wearer's head all the time, the distance read right, no false battery warnings.

| Part | In this state |
|---|---|
| Pixhawk | pixhawk.params (1,207): as the first follows plus BAT1_R_INTERNAL 0.016 (H19) |
| Pi | program of git 537dbd5 (the box shift, D20); pi-follow.txt: camera_pitch_deg 0.98 (F27), camera_box_shift on (D20), find_again_s 60 (F28); speeds and follow settings as before |
| Radio | radio-slot1-model00.yml, TAKEOFF1, unchanged since 2026-12-19 16:35 |

Same as data/known-good-2026-12-20c. The one before it: before-angle-fix-2026-12-20.

## Roll back to this state

On the Pi (from this PC: `ssh -i ~/.ssh/drone_pi drone@192.168.50.2`), the drone on the ground:

    bash ~/save_states/angle-fix-flown-2026-12-20/rollback.sh

It stops the program, puts back the program, its source and pi-follow.txt, checks every file against pi.sha256 and starts it again.
Then on the PC: `python tools/pi_bench/known_good.py data/known-good-2026-12-20c` must say READY.
If the Pixhawk was changed since: `px4_params.py load /dev/serial0 pixhawk.params BEFORE.params` on the Pi with shirt-node stopped, then restart the Pixhawk.

If the Pi's copy is lost: B:\DroneProject-SaveStates\angle-fix-flown-2026-12-20\pi-save-state-and-models.tar holds it with every model;
unpack into /home/drone on the Pi, then run the rollback above. The whole card: B:\DronePi-Backups (the diff taken with this state).
