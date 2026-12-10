# Synthetic data: v3.2_2026-12-08_camera_grid

**Version 3.2: version 3.1's cast, scenes and three-way labels, with the drone's camera, viewpoints on a grid, a label rule that treats look-alikes' plain backs as the target's, more look-alikes, composed yards and woodland, and faster renders. Started 2026-12-08** with Blender 5.3, MPFB 2.0.18 and Cycles on an RTX 5060 Ti. Nothing here is real footage, and nothing is tuned to copy the 2026-12-03 phone clips (the owner's direction, 2026-12-08: they are a reference for the shirt and person model only). Shirt textures come from the owner's photos, so images stay on this machine and out of git; this file, `pool.json` and each batch's `batch.json` are in git.

Built to `docs/DATA_QUALITY_SPEC.md`; stored and read by the rules in `docs/DATA_POOLS.md` (registered as pool `v3.2` in `sim/shirt_render/data_pools.json`). The plan behind each change is the vision track of `docs/STAGED_PLAN.md`; the evidence is `wiki/synthesis/drone-audit-2026-12-08.md`.

## What changed from version 3.1
All of it is switched on by `env_render.py --v32`; each part is also its own option, so version 3.1 still renders the same with its own options. `pool.json` lists the details.
- **Camera (step 11):** the Raspberry Pi AI Camera's published lens (66.3 +-3 degrees horizontal, 52.3 +-3 vertical, a 4:3 sensor; product brief RP-008147-DS, September 2024, read 2026-12-08), drawn per still from that range and rendered at 1344 x 1008. `camera_model.py` adds exposure time and gain by light, motion blur from a drawn turn rate and the exposure time, rolling-shutter shear, mild barrel distortion, exposure and white-balance swings, noise that grows with gain, and JPEG; lens haze, flare, dirt, water drops and glass in front of the lens on a few stills, for variety.
- **Viewpoints (step 10):** `viewpoints.py`, a grid of 192 cells: distance 4-8, 8-12, 12-18 or 18-28 m; camera height 2-3.5, 3.5-6, 6-9 or 9-13 m above the group; the lead person's facing in twelve 30-degree steps.
- **Labels (steps 4 and 5):** the identification pass draws where the shirt's print would be on blue and navy look-alikes, so they are "not target" only where that print would be readable and "can't tell" otherwise, as the target's plain back is. A band either side of the print threshold is kept out of training. Contrast lost to the lens counts like fog.
- **People (step 7):** a new look-alike in the same blue cloth with another white print (`make_other_print.py`: a star and bars on the front, bands on the sleeves); navy long sleeves more often.
- **Light (step 9):** the sun behind the group on a fifth of stills; the exposure target drawn per still; fog colour from the sky above the tree line.
- **Places (step 8):** `env_compose_v32.py`: `yard` (training) and `yard_test` (test only, other City buildings) on the Grass and trees lawn, and `woodland` (training) with trees at 3, 5 or 8 m spacing.
- **Render speed:** `render_speed.py` and `raycast_bvh.py` (`docs/RENDER_SPEED_PLAN.md`): fewer grass blades, culling of grass outside the view, exposure from the image's own render, and one ray-cast tree for the camera-place search.

## Batches
| Batch | Purpose | Places | Stills |
|---|---|---|---|
| `calib` | set the label rule; test only | Pine Ridge 40, City 40, yard 30, woodland 30 | 140, rendered 2026-12-08 22:27-22:47 |
| `a` | first training and test batch | Pine Ridge 300, City 300, Grass and trees 150, Grassland 150, yard 200, woodland 100 of 150 (train, val every tenth still); Summer Garden, Winter Forest, Desert Highway and the test yard 120 each (test) | 1,680 of 1,730, rendered 2026-12-08 22:49 to 2026-12-09 02:12 |

Batch `a`: the two woodland runs that drew trees every 5 and 3 m found no camera place for any still (full-size oaks that close, each a solid box in the search), so its 100 woodland stills are all from 8 m spacing. Crops: train 431 target, 1,616 not target, 553 can't tell, 319 in the print band (kept out); val 48 / 160 / 62; test 211 / 741 / 363. Every grid cell was used (4-18 stills each); 147 cells have a training target crop, none has 30.

## Label rule
Set from batch `calib` (`pool.json` "label_rule" and "label_rule_note"). The target's readable print and the blue look-alikes' would-be print have the same spread by facing (medians front about 125, side 62-76, back 23-24 px at 128 px), so one rule now labels both the same for the same view. Print threshold 30 px with a band of 24-36 kept out of training; people in other colours are "not target" from 120 px of print-bearing area.

In `calib`, 96 of 451 people were missed by the stock detector at 1280 px (21%, against 11% in version 3.1 batch `a`): the grid puts more people far and low. They are boxed in the detector labels but give no classifier crop.
