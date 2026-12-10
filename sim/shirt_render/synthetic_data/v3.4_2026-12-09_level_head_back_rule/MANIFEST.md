# Version 3.4: level head and a back-view label rule (`v3.4_2026-12-09_level_head_back_rule`)

**On hold (the owner, 2026-12-09): a version is to be a larger bundle of improvements, agreed first.** Its two changes are on the candidate list in `docs/DATA_POOLS.md`. A pilot was started and stopped at 179 of 600 stills (Grass and trees 50, Grassland 50, Summer Garden 25, Winter Forest 25, City 29); nothing is trained from them and the pool is not allowed in recipes.

Proposed 2026-12-09: the list of proposed improvements the pool rules ask for before a render.
Generator: `env_render.py --v34` (version 3.3 plus the level head). Label rule: version 3.3's plus `back_min_print_128` (`pool.json`).

## Proposed improvements over version 3.3
Judged on a pilot (about 600 stills) over five seeds at 192 px against version 3.3's pilot (`cls_v3.3_pilot1_192`) and version 3.2 at the
same size (`cls_v3.2_a_share_192`), at matched wrong-accept rates (`tools/audit/operating_point.py`) and on the video test at 320 px with
the fine-tuned detector under both lock rules.

| Change | Expected to improve | Evidence | Judged by | Result |
|---|---|---|---|---|
| Back views need 80 px of readable print to be labelled target or not target (can't tell below) | fewer target backs called "not target", so the lock holds through back views under the node's own rule | measured (audit finding 70): out of fold the classifier sides with the target on 42-70% of target backs the rule calls readable; a recipe with this threshold on version 3.2 cut target backs called "not target" from 19 to 12 (five seeds) and raised the worst back-view lock share under the node's rule from 0-41% to 47-83% (three seeds) | target backs given the top label "not target"; worst back-view lock share on the video test, per-frame rule | not rendered yet |
| The head keeps its rest attitude (about level) under motion-capture poses | people look as they do from a drone: faces not turned up to the camera; a small gain for the detector at most | measured fault (finding 66): heads tipped back 18-25 degrees in every posed person since version 3; the fix gives 5-9 degrees in a scratch copy. The size of any gain is an assumption | detector recall on the video test (whose clips keep the old heads) must not fall; by eye on a sheet of crops | not rendered yet |
| A validation batch from runs of its own (`val`, about 540 stills) rendered with the pilot | thresholds that stop deciding the scoreboard | measured (finding 69): the version 3.3 pilot picked 0.11-0.78 on 25 validation targets | spread of the threshold between seeds; agreement between the scoreboard and the matched-rate comparison | not rendered yet |

### Known problems this version does not address, and where each goes
| Problem | Why not here | Where it is fixed |
|---|---|---|
| Plain same-cloth look-alike accepted 11-12% at the recipes' own thresholds | resolution: from the side at 20-30 m the lettering is a few pixels | the classifier's input in the node (roadmap step 3: 192 px and a crop that shows more torso) |
| No viewpoint cell has 30 target crops | a size question | the coverage size, for a version that has won its pilot |
| Sleeve outline overlap 0.885 (exit 0.9) | the gap is where the model's sleeve meets the body at the armpit; low value next to the label rule | roadmap step 6, a later version |
| Re-lock after a long hidden stretch takes 3.9 s (mark: 2 s) under the per-second rule | a lock-rule matter, not data | the lock-rule work with the Gazebo session (findings 52-53) |
| The video test's clips have the tipped-back heads and the short sleeve lettering | re-rendering the test set would break comparisons with every earlier model | a second video test set, rendered with the version that is adopted |

Risk: with the stricter back rule fewer crops are labelled target (in version 3.2, 53 of 431 training targets move to can't tell), and
the stills tests, whose labels keep the single threshold in earlier versions, will show fewer "targets found" for the same model quality.
