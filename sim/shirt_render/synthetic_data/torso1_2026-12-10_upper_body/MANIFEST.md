# Torso pool 1 (`torso1_2026-12-10_upper_body`)

Upper-body crops for the shirt classifier, cut from stills already rendered (candidate C21; agreed by the owner on
2026-12-10). No render. Made by `sim/shirt_render/torso_cut.py`; registered as `torso1` in `data_pools.json`.

- Sources (read only): version 3.2 batch `a`, version 3.3 batch `pilot1`. One batch here per source batch.
- Who: people the stock detector finds at least 200 px tall (the close follow sees the wearer about 570 px tall).
- The crop: the detector box's width, rows 10% to 58% of its height (shoulders to hips), padded with grey to a square.
- Labels: the source pool's rule measured inside the torso box, plus 80 px of readable print for a firm label on back
  views (version 3.5 row 3). Split = the source still's split.

## Proposed improvement
Expected: more of the wearer's back confirmed when they are large in the picture, at no cost in wrong accepts.
Evidence: wiki candidate C21 (back views over 200 px tall: 1 of 68 carries 80 px of readable print in the whole-person
crop, 44 in an upper-body crop). Judged by: on the test split, target backs called target, and not-target crops
called target, against the whole-person classifier (`cls_v3.2_a_128`) on the same people's whole-person crops; five
seeds.

## Results
(filled in after scoring)
