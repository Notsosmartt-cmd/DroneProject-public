# Save state 2: before-angle-fix-2026-12-20

The drone as it was at about 15:00 on 2026-12-20, just before the lens-angle fix (F27) and box shift (D20) were loaded for a real test.
It is the state of the first follows (data/known-good-2026-12-20) plus the two settings loaded at 14:33 with the owner's yes:
the 60 s search (find_again_s=60, F28) and BAT1_R_INTERNAL 0.016 (H19). Same as data/known-good-2026-12-20b.

| Part | In this state |
|---|---|
| Pixhawk | pixhawk.params (1,207). The fix does not change the Pixhawk. |
| Pi | program of git 09f907f, pi-follow.txt here, models as in pi.sha256 |
| Radio | radio-slot1-model00.yml (not changed by the fix) |

## Roll back

On the Pi (from this PC: `ssh -i ~/.ssh/drone_pi drone@192.168.50.2`), propellers off or the drone on the ground:

    bash ~/save_states/before-angle-fix-2026-12-20/rollback.sh

It stops the program, puts back the program, its source and pi-follow.txt, checks every file against pi.sha256, starts it again.
Then on the PC: `python tools/pi_bench/known_good.py data/known-good-2026-12-20b` must say READY.

If the Pi's copy is lost: B:\DroneProject-SaveStates\before-angle-fix-2026-12-20\pi-save-state-and-models.tar holds it with every model;
unpack into /home/drone on the Pi, then run the rollback above. The whole card: B:\DronePi-Backups (diff of 2026-12-20 15:07).
