---
title: >-
  Data version 3.7: proposed, not approved
category: projects
tags: [drone, plan, data]
node: plan
id: data-version-3-7
status: current
sources:
  - "conversation: the owner, 2026-12-17: write every proposal into the plan for data version 3.7"
  - "wiki findings 220, 223, 224, 225"
created: 2026-12-17T07:10:00Z
updated: 2026-12-17T07:10:00Z
summary: >-
  A proposed next data version: find what in version 3.6's plain stills lowers the real-photo score, then add plain stills that show the wearer from every side at the sizes real pictures have, a job for the follow's own view (close, from behind), more close stills, and strangers dressed as real ones; judged on averaged models, with the real photos as a guard.
provenance:
  extracted: 0.6
  inferred: 0.35
  ambiguous: 0.05
base_confidence: 0.6
lifecycle: draft
lifecycle_changed: 2026-12-17
---

# Data version 3.7: proposed, not approved

**Status:** proposed 2026-12-17 at the owner's request. **Not approved: nothing is built, rendered, trained or registered.** It follows [[projects/drone/plan/data-version-process|the process]] (the best set plus new stills, one job a still, a same-size control, 2,500 stills in the first batch). When the owner agrees, the table goes into the new version's `MANIFEST.md` as "Proposed improvements over version 3.6". Back to the [[projects/drone/drone-project-overview|project hub]].

## Where version 3.6 stands

It passes its marks on rendered pictures (+16.0 on the hard cases, +5.1 on the fixed tests) and loses on the real photos (58.3% against 65.2%), so it is the base and is not on the drone ([[projects/drone/findings/finding-220-version-3-6-passes-its-marks-on|finding 220]]). Why, fault by fault: [[projects/drone/findings/finding-224-why-version-3-6-loses-on-the|finding 224]], [[projects/drone/findings/finding-225-more-stills-do-not-raise-the|finding 225]]. In short:

- It is not the amount: on the real photos version 3.2 stops gaining at about 420 stills (57, 64, 65, 65% at 211, 422, 844 and 1,079 stills).
- Version 3.6's plain stills lower the real score, the more the lower (65.2, 60.8, 57.6%); its close and beside stills raise it (69.1, 68.0%).
- The 7.0% of real strangers it accepts is a cut-off set too low (0.11 to 0.17), not a weakness for look-alikes.
- Averaged runs take back 5 of the 7 points.
- Missing: the wearer at 200 to 550 px, the wearer close and from behind, strangers in dark tops.

## Part A: before any render (trainings and measurements on what there is)

| # | Change | Expected to improve | Evidence | Judged by |
|---|---|---|---|---|
| A1 | **Find what in version 3.6's plain stills lowers the real score.** Four recipes on the stills there are ([[projects/drone/problems/D16-what-in-version-3-6s-plain-stills-lowers|D16]]) | names the cause, so rows 1 and 4 change the right thing | finding 225: 65.2, 60.8, 57.6% as plain stills are added; look, shape and hard cases ruled out | one recipe 5 points over `cls_p_core` on the real photos, range clear of zero, no loss on the fixed tests |
| A2 | **The averaged model is the version's model.** Five runs, their weights averaged into one (`tools/audit/soup.py`); it is what is scored, compared and exported | steadier and better on real pictures at no cost on the Pi | [[projects/drone/findings/finding-223-longer-training-does-not-help-the|finding 223]]: +5.2 and +10.7 on the real photos; between runs 69 to 71% against 61 to 70% | every mark below is read on the averaged model; single runs beside it |
| A3 | **The cut-off from crops the model's generator did not make**, and answers brought to one scale before a model is put through the lock | wrong accepts on real pictures near the 2% asked for; a fair comparison in the chain | finding 224: cut-offs 0.13 to 0.89 over 44 models, 0.5 to 7.0% of real strangers above them; [[projects/drone/problems/D2-too-few-training-targets-and-thresholds-picked|D2]] | cut-off's spread over five runs under 0.05; real strangers above it within 1 point of the rendered 2% |
| A4 | **Training length tried again with ten runs a side:** 12 against 25 epochs, each averaged | a steadier model | finding 225: 12 epochs 68.9% on the real photos (68 to 70), 25 epochs 65.2% (61 to 70); a close call by the rule (+3.7, -1 to 8) | the rule of `tools/chain_epochs.sh`, ten runs as `compare_rules.json` allows for a close call |
| A5 | **The drone camera's look in training** (softness, contrast, noise by gain: `tools/camera_look.py`), and every test scored a second time through it ([[projects/drone/problems/D13-the-measured-camera-look-is-not-in|D13]]) | pictures as the AI Camera gives them: edges 2.76 px wide against 1.58 px in the renders | [[projects/drone/findings/finding-156-the-real-cameras-look-measured-and|finding 156]]; the real photos are a phone's, three times as sharp as the renders (finding 224) | through the filter: no loss on the fixed tests, and the real photos through it not worse |

## Part B: the stills (2,500 in the first batch)

Kept from version 3.6 as rendered again: one job a still, tall and wide stills in halves, the 30 px rule for the wearer's backs, the shared-crop rule, level heads, sleeve lettering at its real length, the new cloth look in half of the stills. Its back, cover and pose stills stay in the base and are not rendered again.

| # | Change | Expected to improve | Evidence | Judged by |
|---|---|---|---|---|
| 1 | **Plain stills that show the wearer from every side**, about a third from behind, and one rule for a back view whoever it is: firm only with 30 px in view of what tells them apart, "can't tell" otherwise ([[projects/drone/problems/C29-the-plain-stills-never-show-the-wearer|C29]]) | the real photos back to version 3.2's level and over; no lesson that a blue top from behind is never the wearer | finding 225: the wearer from behind 0 of 440 in version 3.6's plain stills (35% in version 3.2), look-alikes from behind "not target" 28 to 46% (11 to 15%); back labels moved the real score 6 to 16 points in versions 3.5 and 3.6's pilot | base + 700 new plain stills against base + 700 of version 3.6's: real photos at least +5, fixed tests no loss |
| 2 | **A job for the follow's own view: close and from behind** (1.5 to 3.5 m, the camera 1.5 to 2.6 m up, looking down 15 to 35 degrees, the wearer walking away) ([[projects/drone/problems/C26-no-close-views-of-the-wearer-from|C26]]) | the lock while the drone follows 2.5 m behind, where it sees the back at about 535 px | finding 224: 1 such crop in 1,425, none with a firm label; back views with a firm label are 111 px | its own test part +7 against the same number of plain stills; in Gazebo no drop of the lock while the wearer walks straight on |
| 3 | **Sizes as real pictures have them:** the plain stills' camera places spread so the wearer is even from 100 to 650 px; fewer under 100 px ([[projects/drone/problems/C27-wearer-crops-between-200-and-550-px|C27]]) | the wearer at 3.5 to 9 m, where the new model loses most (51% against 60%) | finding 224: 200 to 550 px is 50% of the real wearer crops, 17% of version 3.6's; under 100 px 6% of the real ones, 28% of the rendered | a count before training: at least 35% of firm crops at 200 to 550 px, at most 15% under 100 px |
| 4 | **Strangers dressed as real ones:** plain strangers added, half in dark tops, until blue is under a quarter of the other people; no look-alike taken out ([[projects/drone/problems/C28-other-people-in-the-stills-wear-blue|C28]]) | wrong accepts of ordinary people | finding 224: blue 42% of rendered strangers, 3% of real; dark 18% against 44%; dark-topped real strangers let in 2.3% against 1.4% | wrong accepts on the real crops by top: dark no worse than 1.4%, blue no worse than version 3.6's |
| 5 | **More close stills** of version 3.6's close job (350 more) | the print's detail, which carries to every size | finding 225: 69.1% on the real photos against 60.8% for the same number of plain stills; under 150 px 58% against 43% | growth: real photos and its test part not lower with 600 close stills than with 250 |
| 6 | **More beside stills** (280 more), overlapped crops kept as now | whoever stands beside the wearer, a quarter of real sightings | finding 225: 68.0% on the real photos against 60.8%; [[projects/drone/findings/finding-205-in-the-real-footage-another-person|finding 205]]: 23% of real sightings overlapped, 3% of rendered crops | the same growth check as row 5 |
| 7 | **The cloth the rest of the way:** hue 218 to 224 degrees, brightness 38 to 44-48%, light to dark inside it 21 to 28-31%, the crop's contrast 11 to 14-15% ([[projects/drone/problems/C25-the-rendered-shirt-is-a-third-darker|C25]]) | the shirt as real pictures show it | finding 224 (measured in all three); the new look's half did better on the real photos, 58.9 against 53.4%, not proven | paired stills first, measured by `tools/audit/version_mix.py`; in the batch only if the pair reaches the ranges |
| 8 | **A test of 150 firm targets for each new job**, rendered once | results that decide: a job's range is 10 points either way on 40 to 60 targets | version 3.6's `MANIFEST.md`; "cover" could not be judged on 81 crops | counts in the test batch before any training |

### The deck and what it should yield

Yields measured in version 3.6's first batch, firm crops of the wearer for each 100 stills: plain 64, close 62, back 39, beside 36.

| Part | Stills | Firm wearer crops expected | Wanted |
|---|---|---|---|
| Training: plain, every side, even sizes (rows 1, 3, 4) | 700 | about 385 | the control and the new core |
| Training: close from behind (row 2) | 420 | about 165 (at the back job's yield; the calibration batch measures it) | 100 |
| Training: close (row 5) | 350 | about 215 | 100 |
| Training: beside (row 6) | 280 | about 100 | 100 |
| Test: close from behind | 400 | about 155 | 150 |
| Test: plain at 200 to 550 px, every side | 350 | about 190 | 150 |
| **All** | **2,500** | | |

In cards for 50 training stills: plain 20, close from behind 12, close 10, beside 8.

### Trainings (five runs each, averaged)

- `base`: versions 3.2 and 3.6 together, with what A1 shows.
- `core`: base + the 700 plain stills; against base + 700 of version 3.6's plain stills (row 1).
- `follow`, `close`, `beside`: base + that job; each against base + the same number of the new plain stills.
- `all`: base + the whole batch; at a quarter, a half and all of it.

## Part C: pass marks (to be fixed before the render)

1. **The version** (`all` against `base`, averaged models): fixed rendered tests no loss of 3 points or more with the range clear of zero; the old module test no loss; each new test part +7 with the range clear of zero.
2. **The real photos as a guard** (new, see "For the owner" below): `all` not below `base` with the range clear of zero, and not below version 3.2's averaged model (70.4%).
3. **To go on the drone:** all five runs and the averaged model through the node's whole chain on the real clips, answers on one scale (A3): on the wearer at least today's 67.9% of the time, on others at most 23 s; video test set 2; the look-alike crossings in Gazebo ([[projects/drone/problems/L13-a-walk-in-takeover-during-the-print|L13]]).
4. **The mix, counted before training:** rows 3 and 4's counts; the wearer from behind in 30 to 40% of the plain stills; 100 firm crops for each job; at least half of the wearer's firm crops plain.
5. **Steadiness:** the spread between runs on the real photos reported, and not wider than the base's.

## Order of work

1. Part A, on the stills there are (A1 to A5). Exit: the cause in the plain stills named, or shown to be none of the four.
2. The owner's yes on this table; then the table into the new version's `MANIFEST.md`, the marks fixed.
3. The generator: rows 1 to 4 and 7. Paired stills for rows 1, 2 and 7 (same body, place and seed, one change), shown to the owner. A smoke test in every place.
4. A calibration batch (150 stills, test only): what the label rule gives for backs and for the new job. Exit: the yields of the deck above confirmed or the deck changed.
5. The count (`tools/audit/mix_check.py`, `version_mix.py`). A miss stops here.
6. The first batch, 2,500 stills. `distance_report.py` on it.
7. The trainings; averaged models; the scores of Part C, with the video test set.
8. Results into the `MANIFEST.md`; what joins the base; the candidates closed or kept.

## Not in this version, and where it goes

- Direct sun, trees, snow ([[projects/drone/problems/C16-targets-in-direct-sun-are-called-not|C16]], [[projects/drone/problems/C17-targets-among-trees-are-called-not-target|C17]], [[projects/drone/problems/C18-in-snow-other-people-are-accepted-as|C18]]): rendered faults; the real photos point at look, sizes and views first. A later version.
- A wider draw of the shade of blue in training ([[projects/drone/problems/C14-more-variation-in-the-shade-of-blue|C14]]): tried twice, 2 to 4 points on renders and no clear gain on version 3.5 ([[projects/drone/findings/finding-170-wide-hue-jitter-did-not-improve|finding 170]]). Row 7 moves the cloth's own hue instead.
- "Cover" and "pose": version 3.6's stills stay in the base; no more of them until row 8's larger tests can judge them.
- The look-alike with another print at close range ([[projects/drone/problems/C22-a-blue-long-sleeve-with-another-print|C22]]): its test in Gazebo with version 3.6's models comes first (L13).
- The real photos are two days and a phone. Nothing here asks for more footage.

## For the owner

1. **The table:** every row, or which.
2. **The real photos as a guard (mark 2).** `sim/shirt_render/compare_rules.json` says they decide nothing; this would let them stop a version, never pass one. A change to that file needs the owner's word.
3. **The base.** If A1 names the cause, version 3.6's plain stills would be used with other labels, or in part, by recipe (the pool itself untouched). The process says nothing in the base is replaced or thinned.
4. **Part A now?** It needs no render and no new version: trainings on the NVIDIA card.
