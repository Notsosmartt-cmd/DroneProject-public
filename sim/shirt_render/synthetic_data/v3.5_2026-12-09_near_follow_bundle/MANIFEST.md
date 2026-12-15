# Version 3.5: the near-follow bundle (`v3.5_2026-12-09_near_follow_bundle`)

**Proposed 2026-12-09; agreed by the owner 2026-12-10 for every row except row 6 (C10), which is left out.** Rows 9 to 14 were added on 2026-12-10 from a review of the trained classifier's test answers and the simulation rounds (audit finding 85). The owner asked for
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
| 6 | **Left out by the owner (2026-12-10).** A second person partly in front of the target in the crop (C10) | the lock at crossings | finding 79: 30 of 111 crossings dropped the lock with the crosser's box over the target's. Open design point: the pool rule drops crops more than 20% filled by another person, so these crops need a label rule of their own (target when the print is readable past the other person, else "can't tell") | crossings with a drop in the Gazebo sets under 5 in 100; the label audit's flagged share no higher | no | not rendered |
| 7 | More of the same cloth without the print where it is accepted (C15) | wrong accepts on the plain look-alike (12.2% in version 3.2) | findings 54 and 59; where it is accepted (which views, which distances) is counted on the validation batch first | accepted under 5% at the matched operating point, over five seeds | no | not rendered |
| 8 | Video test set 2, a test-only pool of its own (C6): clips from behind at the goal distance and at 9 m / 5 m, a stop, a turn-back, a crossing at close range, with the level heads and the corrected sleeve lettering | a test that covers the goal distance and the corrected people | findings 66, 70 and 81: set 1 has no clip nearer than 8 m and carries the head tilt | it is the test; set 1 stays the comparison with every earlier model | no | not rendered |
| 9 | More stills in direct sun, with its hard shadows and bright patches on the shirt (C16); **proposed addition, 2026-12-10** | targets in sun called "not target" | the version 3.2 classifier, five seeds, on the test crops: in sun 26% of targets are called "not target" against 12-13% in overcast and low sun (`tools/audit/results/2026-12-10/slice_scores_v32_128.txt`) | targets in sun called "not target" within 3 points of overcast | no | not rendered |
| 10 | More training layouts among trees: the woodland at its three spacings, bare, leafed and snow-covered, low light under the canopy (C17); **proposed addition** | targets among trees, where the later checkpoints fly | the same scores: Winter Forest 30% and the test woodland 18% of targets called "not target", against 8-13% in the open places | targets called "not target" in the two test forests within 5 points of the open places | partly (one woodland layout renders) | not rendered |
| 11 | More not-target people in snow (C18); **proposed addition** | wrong accepts in snow | the same scores: 6.9% of not-target crops called target in snow against 0.4-2.0% in every other weather | wrong accepts in snow under 3% | no | not rendered |
| 12 | People cut by the frame at the feet, the head or one side, and half hidden behind a trunk or an object, with a label rule for what still shows (C19); **proposed addition** | the classifier and the detector on cut-off people, which the close follow and the forest both produce | 11 of 302 test targets are under half visible and none is cut by the frame; in the follow at 2.5 m the frame cut the feet on 6-26% of frames and the head on 4-16% (rounds R004 to R007) | targets found on cut-off crops within 10 points of whole ones; the Gazebo follow's lock held through cut-off frames | no | not rendered |
| 13 | More target stills in a crouch, a sit, a kneel and a bend, and test-only stills and clips with at least 30 target crops of each (C20); **proposed addition** | targets in those body states, and a test that can judge them | 18 test targets in those states are called "not target" 31% of the time against 14% upright, by version 3.2's classifier and by the version 3.3 pilot's own (`slice_scores_v32_128.txt`, `slice_scores_v33pilot_192.txt`) | targets in those states called "not target" within 8 points of upright ones, on 30 test crops or more of each state | partly (version 3.3's states render; the pilot has 45 such target crops) | not rendered |
| 14 | More look-alikes in the same cloth with other prints: several print images, at the sizes and views where the target's own print is only just readable (C22); **proposed addition** | wrong accepts of the nearest look-alike | called target on 6.8% of 77 test crops by version 3.2's classifier and on 28.8% by the version 3.3 pilot's; one other print image exists | accepted on under 3% | partly (one other print) | not rendered |

## Pilot results (2026-12-10 13:05-13:22)

Batch pilot1 (630 stills, 1,721 crops) trained alone at 192 px, five seeds, validation from val1 (582 stills), recipe
`cls_v3.5_pilot1`; compared with the version 3.3 pilot (`cls_v3.3_pilot1_192`, the same number of stills) and version 3.2
cut to the same size (`cls_v3.2_a_share_192`). Outputs: the scoreboard and operating points in the lane log, copied to
the round's finding; `tools/audit/results/2026-12-10/slice_scores_v35pilot_192.txt`,
`tools/audit/results/2026-12-10/distance_v35pilot.txt`.

| Measure (five seeds) | v3.5 pilot | v3.3 pilot | v3.2 cut |
|---|---|---|---|
| targets found at 2% wrong, v3.2 test | 0.51 | 0.68 | 0.67 |
| targets found at 2% wrong, v3.3 pilot test | 0.54 | 0.65 | 0.62 |
| area under the curve, v3.2 test | 0.90 | 0.94 | 0.93 |
| look-alike with another print accepted, v3.2 test | 70% | 31% | 35% |
| target backs accepted, reference clips | 16% | 40% | 55% |
| wearer's crops 2-4 m from the camera | 25% (99 of 392) | 0 | 2 of 877 (all of v3.2) |

Training crops by label: version 3.5 pilot 110 target / 578 not target / 470 can't tell; version 3.3 pilot 179 / 639 /
139. Validation targets: 14 (the threshold over five seeds 0.03-0.11).

**Call: the pilot does not help; no full batch.** The near band did put a quarter of the wearer's crops at 2-4 m (the
camera-distance pass mark), but most of them are back views, and row 3's rule (80 px of readable print for a firm label
on a back view) labels a near back view with the print out of sight "can't tell". The training set lost 40% of its
target crops and gained three times the "can't tell" ones; at 3-6 m the model calls the wearer "can't tell" 65-71% of the
time and finds fewer targets on every older test, and it accepts the look-alike with another print twice as often (why is not
measured yet). Row 5's validation batch holds 14 targets, too few
to fix a threshold. Rows 1, 3 and 5 interact; what to change is the owner's decision (a later version, problem D1).


### Each change taken out (problem D9, 2026-12-11; finding 118)

Trained without one change at a time by recipe, five seeds at 192 px: row 3 (the back-view rule) is what hurt (area under the curve up on every test without it, the wearer's backs on the reference clips 16% -> 41%); row 14 (the other prints) helps (without it the print look-alike is accepted 87% against 70%); rows 1, 2, 11 and 12-13 show no difference on the still tests. No single change closes the gap to the version 3.3 pilot.

## Camera distance (the owner's rule, 2026-12-10)
Judged also by `tools/audit/distance_report.py` on pilot1 and val1 against versions 3.2 and 3.3 (baseline
`tools/audit/results/2026-12-10/distance_v32_v33.txt`): the follow spends 74% of its time 2-4 m from the person; version
3.2 holds 2 of 877 wearer crops there and version 3.3's pilot none. Pass: the wearer's crops at 2-4 m at least a quarter
of the batch's wearer crops, and the model's answers at 2-4 m reported for the first time. If the near stills land
farther than drawn (the group-centre distance, wiki candidate C23), that goes to the next version.

## Smoke test (2026-12-10 03:06-03:29)
`bash v35_smoke.sh v35smoke 2` (into `runs/speed/v35smoke/`, not a pool): all 13 places rendered with `--v35`. City crashed
once after its first still (an access violation in Blender's subdivision code while syncing the scene; the render
queue resumes such runs), and the PC itself stopped at 03:18 during the run (wiki finding 91), so grass_trees has one
still. Checked in the stills' records: flown camera places (half, as set), near-band cells, cut-offs at the left, right
and bottom edges, direct sun, snow, rain. After it the bottom cut-off was narrowed (the person's feet and legs off the
bottom, not the whole body).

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
