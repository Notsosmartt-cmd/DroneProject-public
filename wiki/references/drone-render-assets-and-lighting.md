---
title: >-
  Render assets on hand, free sources to add, and how the lighting compares with real footage
category: references
tags: [drone, blender, synthetic-data, lighting, assets]
sources:
  - https://api.polyhaven.com/assets
  - https://static.makehumancommunity.org/assets/assetpacks.html
  - https://www.blendkit.com/
created: 2026-12-03T00:00:00Z
updated: 2026-12-03T00:00:00Z
summary: >-
  What realistic people, clothing and environment assets are on this machine for the shirt renders, which free sources fill the gaps (with file sizes read 2026-12-03), and a measured comparison of the window-twin lighting and ground against the real clear-glass video.
provenance:
  extracted: 0.7
  inferred: 0.25
  ambiguous: 0.05
base_confidence: 0.6
lifecycle: draft
lifecycle_changed: 2026-12-03
---

# Render assets on hand, free sources to add, and how the lighting compares

> Inventory and sizes read 2026-12-03 (Poly Haven public API; MakeHuman community pack pages). Downloaded 2026-12-03: the 11 Poly Haven skies and 5 ground textures listed below (`sim/shirt_render/fetch_polyhaven.py`, 330.5 MB, MD5-checked, into `sim/environments/polyhaven/`); the rest of the list is not downloaded. Hub: [[projects/drone/drone-project-overview]]. Related: [[references/drone-synthetic-shirt-data]], [[references/drone-people-models-and-mocap]], [[references/drone-3d-model-methods-from-videos]].

## On this machine
| Kind | What | Where |
|---|---|---|
| People | MPFB 2.0.18 bodies (any build, age, mix) with its default rig; no skins, eyes or eyebrow assets installed, so skin is a flat colour | Blender 5.3 extension |
| Hair | MPFB hair01-03: 60 styles (long hair is no longer put on the rendered target, owner's call 2026-12-03) | MPFB user data `hair/` |
| Trousers | MPFB pants01-03: 25 trousers and shorts | MPFB user data `clothes/` |
| Tops | Only the project's own shirt model in `people.py` (cut from the body, tinted for other colours); no MPFB shirt, jacket or shoe packs | `sim/shirt_render/people.py` |
| Motion | Bandai Namco sets 1 and 2 (3,077 BVH clips) and the 11,694-pose library | `sources/downloads/bandai_motion/`, `sim/shirt_render/out/mocap_poses.json` |
| Environments | Seven full Blender scenes: Pine Ridge, Grassland, City, Grass and trees (training); Summer Garden, Winter Forest, Desert Highway (testing). Realistic geometry and their own lighting (AgX) | `sim/environments/` (BlenderKit free, BlendSwap CC0) |
| Sky images (HDRI) | 11 Poly Haven skies, 4k .hdr (6 overcast, 5 sun); also inside the scenes: Grassland's cloudy blue sky, Summer Garden's sunset sky, City's evening sky (no overcast or midday among them) | `sim/environments/polyhaven/hdris/` |
| Ground textures | 5 Poly Haven sets at 2k (leafy_grass, grass_ground, sparse_grass, forrest_ground_01, brown_mud_leaves_01); also inside the scenes: forest ground (Grassland), mossy ground (Summer Garden), stony ground (City), and Poly Haven's grass_medium_01 blades scattered in Pine Ridge. The window twin's lawn is still a two-colour noise | `sim/environments/polyhaven/textures/` |

## Free sources to fill the gaps (sizes read 2026-12-03)
| Need | Source | Candidates and sizes | Account |
|---|---|---|---|
| Overcast and sunny skies that light the scene | Poly Haven HDRIs, CC0 (1,000 skies; 134 tagged overcast) | Overcast, 4k .hdr: overcast_soil_puresky 16.9 MB, kloofendal_overcast_puresky 17.0, mud_road_puresky 16.4, lythwood_field 24.8, tiergarten 26.7, cannon 21.7. Sun: meadow_2 25.8, autumn_field 25.7, autumn_park 25.2, kloofendal_48d_partly_cloudy_puresky 20.7, rural_asphalt_road 22.9 | None |
| Realistic lawn and yard ground | Poly Haven textures, CC0 (2k colour, normal, roughness, displacement, AO) | leafy_grass 19.8 MB, grass_ground 18.0, sparse_grass 17.6, forrest_ground_01 13.1, brown_mud_leaves_01 18.3 (mulch beds like the real yard) | None |
| Grass and shrubs as geometry | Poly Haven models, CC0 (blend + 2k textures) | grass_medium_02 5.9 MB, grass_bermuda_01 8.3, grass_medium_01 21.2, shrub_02 7.2, shrub_01 18.2; trees are heavy (island_tree_01 138 MB) | None |
| Shirts, jackets and shoes for other people and lookalikes | MPFB asset packs (direct zips) | shirts01 23 MB (CC0), shirts02 167 MB, shirts03 68 MB, shoes01 79 MB (CC0), shoes02 100 MB, shoes03 47 MB | None |
| Realistic skin | MPFB skins packs, CC0 | skins01 99 MB, skins02 72 MB, skins03 130 MB | None |
| More scenes, props, clothing | BlenderKit free tier (already used by `fetch_scenes.py`) | search per need | None for free assets |
| Photoreal people for a realism check | Renderpeople free models | a few rigged and posed scans | None stated |

Not needed now: paid scan libraries and character add-ons (MPFB and the packs above cover a 100-400 px tall person).

## Lighting and shading compared with the real video (2026-12-03)
How every render here is lit: one sun lamp plus a single flat sky colour (`window_twin.py`, `walk_scene.py`, `render_shirt.py`); "overcast" is a dim, wide sun under a grey sky. No sky image (HDRI), so no sky gradient, no cloud-shaped light and no realistic bounce from surroundings. The window twin also uses the Standard view transform and a flat ground with two-colour noise.

`sim/shirt_render/light_check.py` measures the clear-glass video (IMG_2415, 81 frames) and 60 window-twin renders with the camera response fitted to the shirt's blue (as scored):

| Measure | Real video | Window twin | Reading |
|---|---|---|---|
| Frame brightness p2 / p50 / p98 (8-bit) | 40 / 101 / 222 | 131 / 242 / 255 | Renders washed out: the exposure that makes the shirt match blows the scene out, so the lawn is far too bright next to the shirt |
| Grass hue / saturation / brightness | 88 / 51% / 34% | 96 / 35% / 71% | Rendered lawn too light and too pale |
| Grass sun-to-shade spread (p90/p10) | 2.13 | 1.57 | Too little shade on the lawn |
| Grass fine detail | 0.25 | 0.01 | No grass texture at all |
| Shirt light spread (p90/p10) | 2.57 | 2.36 | Close |
| Share of the shirt in shade | 22% | 14% | Renders a little flatter |

Reading: the person and shirt are lit about right; the setting is not. The lawn reflects roughly twice what real grass does relative to the shirt, has no texture and too little shade, so after exposure matching the background around every crop is near white. Real grass, a sky image and the matching exposure are the next things to fix in the window twin.

**Applied 2026-12-04:** the window twin now takes a Poly Haven sky and a tinted Poly Haven lawn (`window_twin.py --sky sunny --ground lawn --sun-az 295,345`). Grass detail 0.01 to 0.20 (real 0.25), grass brightness 71% to 49% (real 34%), median frame brightness 242 to 136 (real 101), lawn shade spread 1.57 to 1.75 (real 2.13). The sunlit white wall still clips. Classifier results: [[references/drone-synthetic-shirt-data]] (fifth round).

**Scene test brought up to date (2026-12-04, `sim/shirt_render/env_test.py`):** the earlier 70 stills (10 per downloaded scene, 2026-12-02/03) used the hand-made shirt textures, the generic cut, close-fitting painted legs, the cap hair, the scripted walk and 1280 x 720. Now: photo textures and the fitted cut (`people.py` defaults to `out/real` when present); MPFB trousers on everyone (8 long styles, colour per still); short MPFB hair or the cap (no long hair); relaxed motion-capture poses; the target role moves between the long-sleeve people each still; 1536 x 864 at 66 degrees (Camera Module 3 standard, tracking resolution); `--out` keeps new runs apart from the old `test/` folder; `--plain` gives the old people. A smoke test (2 stills, Pine Ridge) found trouser tops showing as open tubes from above when a pose lifted the hem; trousers now keep their waistband and are pulled in under the shirt instead of being cut below the hem. Still per scene: each downloaded scene's own lighting only (one sky each); no solo-target renders in any downloaded scene.
