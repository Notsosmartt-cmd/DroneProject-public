# Save state 5: follow-4m-2026-12-21

State 4 (system-log-2026-12-20) with one setting changed: **follow_standoff_m=4.0** (was 2.5), at the owner's word on 2026-12-21 ("lets test farther").
Why: since the camera-angle fix the drone came near enough that its nearly level camera lost the wearer under the picture (flight 43, finding 286).
Gazebo with the camera at its real place, the chip's detector and new seeds: straight walks 8 of 8 and crouches 4 of 4 safe, still following, no search over 10 s;
3.5 m failed (one flight down to 0.9 m, long searches); 2.5 m reproduced flight 43 (a touch, long searches in 4 of 4). Marks: tools/audit/results/2026-12-20/far_marks.txt.
Same as data/known-good-2026-12-21f. Roll back: `bash ~/save_states/follow-4m-2026-12-21/rollback.sh` (to this state) or state 4's for 2.5 m.
