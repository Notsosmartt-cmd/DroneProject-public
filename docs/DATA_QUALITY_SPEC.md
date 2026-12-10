# Training data standard: shirt classifier (step 1) and two-class detector (step 2)

What a data set must show before a model is trained on it, and how each point is checked. Reasons and sources: `wiki/references/drone-training-data-quality.md`. Checks run with `sim/shirt_render/data_audit.py` unless noted. Numbers marked "target" are this project's choices from the sources' guidance, not proven limits.

## Both steps
1. **A held-out simulated test first (changed 2026-12-08).** No requirement here waits on new real footage (the owner's direction): the 2026-12-03 clips are a reference for the shirt and person model, not a test set. Testing uses the test split (point 2), the solo grid and the video test (point 11), each scored over several seeds; wrong accepts are measured on rendered look-alikes. The earlier requirement (450 real target crops and 750 real crops of other people from a day never used in training) is withdrawn.
2. **Held-out conditions.** Testing scenes (Summer Garden, Winter Forest, Desert Highway) and the held-out skies (`sky_common.HELD_OUT`) never appear in training renders. The solo grid (`env_grid.py`) is test only.
3. **No shortcuts.** Anything only the target has must also appear on non-targets: fabric and fade (shared cloth), bodies, trousers, hair, poses. Check: colour-and-texture probe, target against the same cloth without print, close to 0.5 (target: under 0.6); print-removed crops accepted under 10%.
4. **Coverage.** Every heading (12 steps of 30 degrees), three distance bands, sun / low sun / overcast, and each training scene: at least 30 target crops per cell (`data_audit.py` thin cells; per-heading needs heading in the crop index).
5. **Clean splits.** Near-copies (256-bit hash, at most 10 bits apart): test crops must not have training twins more often than training crops have twins among themselves.
6. **Distance to the reference clips, reported only (changed 2026-12-08).** The pretrained-feature distance ratio (reference-to-nearest-render over render spacing) may be reported for a new render set as a reference figure. It is not a target: the renders are not tuned to copy the 2026-12-03 clips.
7. **Overlapping people.** A crop whose box overlaps another person's by more than a set share (to be fixed, e.g. 20% of its area) is dropped from classifier training or labelled by the person whose pixels dominate (render mask). cleanlab found version 1's flagged "other" crops were mostly two people in one crop.
8. **Label by what shows: three labels (decided 2026-12-04).** Every person crop, target or not, is labelled from the print-bearing areas of the top (front torso panel and the outer face of each sleeve) as they appear in the crop:
   - **target**: a print-bearing area is in view and the heart or sleeve lettering shows on it;
   - **not target**: a print-bearing area is in view and it carries no shirt print (a plain front, a plain sleeve, another colour, another print);
   - **can't tell**: no print-bearing area is in view well enough to judge (a plain back, arms hiding both sleeves, too small, too blurred, hidden).
   In renders the label comes from a measured rule, never by feel: a print-area mask pass (as `person_mask`, one extra quick render) counts the visible pixels of each person's print-bearing areas at the classifier's input size (128 px); under a minimum count the crop is "can't tell", otherwise target or not target by whether the print is on that person. The minimum count is set from the first renders and then fixed for every set. Real crops are labelled by eye with the same three questions. Version 1 labelled by identity; its plain-back target crops are the ones the classifier and cleanlab disagree on, and the real back views failed the same way.
   - **Balance:** the three classes are balanced in training by resampling, capped at three copies of a class (`train_classifier.py`), so no class wins by being common and a rare one is not memorised. Version 3 calibration (2026-12-04) set min print-bearing area 300 px, min print 20 px at 128 px, max overlap 20%, but it was rendered with the identification-pass fault (front heart print on backs), so the rule and the finding that "can't tell" is rare must be set again from fixed renders.
   - **Limits that catch a lazy "can't tell":** on the solo grid, front views at 5 and 10 m are labelled target by the model at least 95% of the time; across crops whose rule label is target or not target, the model answers "can't tell" for at most 15%; crops whose rule label is not target or can't tell are called target at most 2% of the time (the safety number). The confusion matrix is reported for every model.
   - **Why it is safe:** a wrong "can't tell" only delays confirmation, which the tracker's memory covers (`docs/SIM_PLAN.md`, Phase 6); a confident wrong "target" on a plain back can make the drone follow the wrong person.
9. **Label audit each set.** cleanlab (`cleanlab_crops.py` with `kfold_scores.py`; `cleanlab_frames.py`) and FiftyOne (`fiftyone_crops.py`): under 1% flagged, and the flagged items looked at by eye before training.
10. **Learning curve before scaling up.** Train on 25/50/100% (`learning_curve.py`) and score on the test split and the video test per view; render more only if the curve still rises (changed 2026-12-08: scored on held-out simulated data, not on real crops).

11. **Simulated video test (standard from 2026-12-04).** Every model trained from a data version is scored on the current simulated video set (`docs/VIDEO_TEST_PLAN.md`) with the detector, tracker and lock-and-remember logic in the loop, at the Pi's input size and frame rate and at full rate: time to lock on, lock kept while the target faces away, wrong locks (none in the look-alikes-only clip), identity switches, re-lock after occlusion. The clip set is test only and stays unchanged between data versions; results sit next to the real crops and the solo grid in `wiki/references/drone-data-versions.md`.

## Step 1: classifier on person crops
| Item | Target |
|---|---|
| Target crops (rendered, training) | 20,000-25,000 across the training scenes and skies |
| Other-people crops (rendered, training) | at least as many as target crops; a third to a half hard look-alikes: same cloth without print, plain blue long and short sleeves, navy, other printed long sleeves; the rest any colour |
| Crop source | cut by the stock person detector from the rendered frame at the drone resolution (1536 x 864), as in flight |
| Real crops | not required (2026-12-08); frames from the drone's own flights may be added once it has flown |
| Labels | three classes, target / not target / can't tell (point 8); every real crop reviewed by eye with the same rule (the 2026-12-03 crops were reviewed for identity only and need the three-way pass) |

## Step 2: one detector, person and target
| Item | Target |
|---|---|
| Classes | the same three as step 1, as box classes: target (print in view), not target (print-bearing area in view, no shirt print), person (can't tell); one person keeps one track while their class changes from frame to frame |
| Instances | at least 10,000 per class and 1,500 frames containing each class (Ultralytics guidance) |
| Frames without the target | at least a quarter of frames (version 1 had 8%), so "person" and "not target" are learned apart from "target" |
| Background-only frames | 0-10%, from the same scenes |
| Labels | every visible person boxed, boxes tight to the visible extent (from the render's person mask, as COCO boxes are), not the whole projected body; checked with `mask_share` and `cleanlab_frames.py` |
| Box sizes | person heights listed at the Pi's input size (320 and 640); if many fall under 32 px, test tiling or a larger input |
| Partly hidden people | at least 10% of boxes under 90% visible (version 1: 8%) |
| Real frames | not required (2026-12-08); footage from the drone's own flights may be labelled for testing once it has flown |

## Status (2026-12-04)
Version 1 fails points 1 (no real negatives), 3 (fabric cue 0.74; print removed accepted 42%; no same-cloth negatives in training), 7 (two-person crops), and step 2's frames-without-target, background and visible-box points; red, black, white and grey shirts are wrongly accepted 12-21% out of fold because training had none. It passes clean splits, distance coverage and label correctness (0.4-0.5% flagged, no missed people). Version 2 fixes point 3 in design but was never processed. The next render set should be built to this standard from the start. Version 3 (2026-12-04) was built to it but is deprecated: an identification-pass fault put the front print on rendered backs and mislabelled back views. Version 3.1 re-sets point 8's rule from fixed renders: readable print = print pixels x fog transmittance / (1 + blur px / 8), at least 30 at 128 px for target, print-bearing area at least 300 px.
