# Version 3.5: the near-follow bundle (`v3.5_2026-12-09_near_follow_bundle`)

**Proposed 2026-12-09, not agreed. Nothing is rendered, and the pool is not in `data_pools.json`.** Rows 9 to 14 were added on 2026-12-10 from a review of the trained classifier's test answers and the simulation rounds (audit finding 85). The owner asked for
this proposal on 2026-12-09; the smoke test, the calibration batch and the pilot each wait for the owner's yes on the
table below (`docs/DATA_POOLS.md`, "When a new version is made"). This folder holds only this file until then.

Why a version now: the owner's goal for the real drone is one close follow, about 2 to 2.5 m behind at about 2 m up
(`wiki/projects/drone/plan/follow-goal.md`), which no still covers, and seven other fixes have been waiting in the candidate table.

Generator: version 3.3's (`env_render.py --v33`: body states, worn things, the sleeve lettering fix, street and test
woodland) plus the changes below behind one switch (`--v35`, not written yet). Label rule: version 3.3's plus
`back_min_print_128` (built for version 3.4).

## Proposed improvements over version 3.3
Judged through the iteration loop (`wiki/projects/drone/plan/iteration-loop.md`): a pilot (about 600 stills) with a
validation batch of its own (about 540), five seeds at 192 px against version 3.2 at the same size
(`cls_v3.2_a_share_192`) and version 3.3's pilot (`cls_v3.3_pilot1_192`) at matched wrong-accept rates
(`tools/audit/operating_point.py`); the answers by view angle, size and look-down angle
(`tools/audit/view_angle_scores.py`); video test set 1 unchanged; then the Gazebo sets at the profile's follow distance. Every
change that adds stills is tagged per still, so a recipe can leave it out and its share of the result can be read
without another render.

| # | Change (candidate page) | Expected to improve | Evidence | Judged by | Built? | Result |
|---|---|---|---|---|---|---|
| 1 | Near views: a fifth distance band, 1.5-4 m from the camera, with the camera 1.5-3.5 m up (C13) | the classifier and the tuned detector on a person who fills up to two thirds of the picture and is seen 8-45 degrees down, as in the close follow | finding 81: the close distances lie outside the viewpoint grid, which starts at 4 m (`tools/flight_profile.py --check`); no measurement yet of how today's models read such views | targets found and wrong accepts in the near band no lower than at 4-8 m; the Gazebo follow at the goal distance with the classifier | no (`viewpoints.py`) | not rendered |
| 2 | Camera places weighted by what was flown: half the stills from the flown table (distance, camera height, facing), half from the grid (C5) | more target crops from behind at the follow's own distances and heights | findings 75 and 79: 9% of version 3.2's crops came from the flown geometry, 14 of them target back views; the follow sees the back 80% of the time. The table is exported again from the synced ladder runs first (`tools/flown_viewpoints.py`) | at least 30 target crops in each flown cell; back views held in the Gazebo follow | export yes, draw no | not rendered |
| 3 | Back views need 80 px of readable print for a firm label, "can't tell" below (C2) | fewer target backs called "not target", so the lock is not drained from behind | finding 70: as a recipe on version 3.2, target backs called "not target" fell from 19 to 12 and the worst back-view lock share rose from 0-41% to 47-83% | target backs given "not target" as top label; worst back-view lock share on the video test | yes (label rule key) | not rendered |
| 4 | The head kept level under motion-capture poses (C1) | people as a drone sees them; a small gain for the detector at most (an assumption) | finding 66: heads tipped back 18-25 degrees; the fix measures 5-9 | detector recall on the video test must not fall; a sheet of crops by eye | yes (`people.HEAD_LEVEL`) | not rendered |
| 5 | A validation batch from runs of its own with the pilot (C3) | thresholds that stop deciding the scoreboard | findings 59 and 69: thresholds picked on 25-48 targets | the threshold's spread over five seeds under 0.05 | yes (`val` size) | not rendered |
| 6 | A second person partly in front of the target in the crop (C10) | the lock at crossings | finding 79: 30 of 111 crossings dropped the lock with the crosser's box over the target's. Open design point: the pool rule drops crops more than 20% filled by another person, so these crops need a label rule of their own (target when the print is readable past the other person, else "can't tell") | crossings with a drop in the Gazebo sets under 5 in 100; the label audit's flagged share no higher | no | not rendered |
| 7 | More of the same cloth without the print where it is accepted (C15) | wrong accepts on the plain look-alike (12.2% in version 3.2) | findings 54 and 59; where it is accepted (which views, which distances) is counted on the validation batch first | accepted under 5% at the matched operating point, over five seeds | no | not rendered |
| 8 | Video test set 2, a test-only pool of its own (C6): clips from behind at the goal distance and at 9 m / 5 m, a stop, a turn-back, a crossing at close range, with the level heads and the corrected sleeve lettering | a test that covers the goal distance and the corrected people | findings 66, 70 and 81: set 1 has no clip nearer than 8 m and carries the head tilt | it is the test; set 1 stays the comparison with every earlier model | no | not rendered |
| 9 | More stills in direct sun, with its hard shadows and bright patches on the shirt (C16); **proposed addition, 2026-12-10** | targets in sun called "not target" | the version 3.2 classifier, five seeds, on the test crops: in sun 26% of targets are called "not target" against 12-13% in overcast and low sun (`tools/audit/results/2026-12-10/slice_scores_v32_128.txt`) | targets in sun called "not target" within 3 points of overcast | no | not rendered |
| 10 | More training layouts among trees: the woodland at its three spacings, bare, leafed and snow-covered, low light under the canopy (C17); **proposed addition** | targets among trees, where the later checkpoints fly | the same scores: Winter Forest 30% and the test woodland 18% of targets called "not target", against 8-13% in the open places | targets called "not target" in the two test forests within 5 points of the open places | partly (one woodland layout renders) | not rendered |
| 11 | More not-target people in snow (C18); **proposed addition** | wrong accepts in snow | the same scores: 6.9% of not-target crops called target in snow against 0.4-2.0% in every other weather | wrong accepts in snow under 3% | no | not rendered |
| 12 | People cut by the frame at the feet, the head or one side, and half hidden behind a trunk or an object, with a label rule for what still shows (C19); **proposed addition** | the classifier and the detector on cut-off people, which the close follow and the forest both produce | 11 of 302 test targets are under half visible and none is cut by the frame; in the follow at 2.5 m the frame cut the feet on 6-26% of frames and the head on 4-16% (rounds R004 to R007) | targets found on cut-off crops within 10 points of whole ones; the Gazebo follow's lock held through cut-off frames | no | not rendered |
| 13 | More target stills in a crouch, a sit, a kneel and a bend, and test-only stills and clips with at least 30 target crops of each (C20); **proposed addition** | targets in those body states, and a test that can judge them | 18 test targets in those states are called "not target" 31% of the time against 14% upright, by version 3.2's classifier and by the version 3.3 pilot's own (`slice_scores_v32_128.txt`, `slice_scores_v33pilot_192.txt`) | targets in those states called "not target" within 8 points of upright ones, on 30 test crops or more of each state | partly (version 3.3's states render; the pilot has 45 such target crops) | not rendered |
| 14 | More look-alikes in the same cloth with other prints: several print images, at the sizes and views where the target's own print is only just readable (C22); **proposed addition** | wrong accepts of the nearest look-alike | called target on 6.8% of 77 test crops by version 3.2's classifier and on 28.8% by the version 3.3 pilot's; one other print image exists | accepted on under 3% | partly (one other print) | not rendered |

Sizes and time (the standard sizes, `sim/shirt_render/batch_sizes.py`; times are estimates from `docs/DATA_POOLS.md`'s
8 stills a minute with two Blender processes): smoke 2 a place; calibration about 150 stills, about 20 minutes; pilot
about 600 and validation about 540, about 2.5 hours together; the video set is extra. A full batch only if the pilot
wins by a lot.

### Known problems this version does not address, and where each goes
| Problem | Why not here | Where it is fixed |
|---|---|---|
| The lock is slow to return from behind, and a crossing breaks the target's track | the node's lock rule and tracker, not the stills (the drain on a plain back came from the node's crop and is gone: round R008) | problems L2, L3, L9, L10 (`wiki/projects/drone/problems/`) |
| The classifier reads the Gazebo figure differently from the renders | for back views it was the node's crop, fixed in round R008; side views at small sizes and far fronts are still to compare | problems S2 and S3 |
| The classifier may be reading the exact shade of blue | a training setting; needs no render | candidate C14, tried on version 3.2 before this pilot is trained |
| Camera noise above the renders' range | the real camera's noise is not measured | candidate C12, when the AI Camera is on the bench |
| No viewpoint cell has 30 target crops | a size question | the coverage size, for a version that has won its pilot |
| The tuned detector finds 31-38% of people beyond 15 m | the camera's own detector is not measured yet | problem D6 |
| Sleeve outline overlap 0.885 (exit 0.9) | at the limit of the measure (finding 74) | roadmap step 6; the owner's call |

Not in this version because it needs no render: a second, larger crop of the upper body for the classifier (candidate C21), cut from stills already rendered.

Since the proposal was written (2026-12-10, rounds R008 and R009): rows 3 and 6 matter less for the lock than their evidence says. The back views called "not target" in flight came from the node's crop, and under the per-second lock rule no crossing dropped the lock (0 of 28). Row 3 still stands on its stills evidence (finding 70); row 6 is the one to leave out if the bundle is to be smaller.

Risks: fourteen changes in one version make a single result hard to read, which is why the added stills are tagged for
recipes that leave them out. The stricter back rule moves target crops to "can't tell" (53 of 431 in version 3.2), so
"targets found" on stills falls for the same model quality. Near views may need the label rule's pixel thresholds
checked again in the calibration batch, since a near person covers many more pixels.
