# Target shirt: build spec for the 3D model

What the rendered shirt must match, written from measurements of the real shirt (flat-lay photos on 32.8 cm floor tiles, scale from a US Letter sheet, 2026-12-03; tile size ±4%). The model is built from these numbers and checked against the photos' outlines, not tuned by eye. Measurement method and history: `wiki/references/drone-synthetic-shirt-data.md`; outline method: `wiki/references/drone-3d-model-methods-from-videos.md`.

## 1. Overview
Oversized long-sleeve T-shirt, cobalt knit with a spray-wash fade, drop shoulders, ribbed crew collar, plain hem and cuffs. White barbed-wire heart with a cross on the front; white gothic lettering down the outer side of each sleeve, wrapping over the fold. Plain back. Worn loose: hangs straight over the hips.

## 2. Proportions (laid flat)
| Part | Size | As % of length (front neckline to hem, 61.5 cm) |
|---|---|---|
| Length, top of back collar to hem | 70.2 cm | 114% |
| Back neck above front neckline seam | 7 cm | 11% |
| Width at the armpits (24 cm below the front neckline) | 60.2 cm | 98% |
| Width at the hem | 54.2 cm (52.4-55.7 across photos) | 88% |
| Sleeve, side seam to cuff | 51-54 cm (median 54 with the cuff run-off photo excluded) | 83-88% |
| Sleeve width near the seam / mid / cuff | 24 / 17-20 / 12 cm | 39 / 28-33 / 20% |
| Heart print | 44.3 x 38.0 cm, top 18.3 cm below the top of the back collar | 72 x 62% |

## 3. Parts
1. Body: one tube, front and back panels, side seams; widest at the armpits, narrowing slightly to the hem.
2. Sleeves: 2, drop-shoulder, tapering to the cuff.
3. Rib bands: 4 (collar, hem, 2 cuffs) at about 1.7 cm thick in the model.
4. Prints: 1 heart (front), 2 sleeve lettering strips (outer side of each sleeve, both faces), 0 on the back.

## 4. Colours (sRGB hex)
| Material | Hex | Source |
|---|---|---|
| Cloth, base (reflectance, indoor photos with the light removed) | #041A4C | `out/real/base.json` |
| Rib bands | #031745 | same |
| Cloth as filmed in sun, clear glass (H 218, S 70%, V 33%) | #192F54 | IMG_2415 median |
| Cloth as filmed, hazy glass (H 222, S 45%, V 19%) | #1A2130 | IMG_2416 median |
| Prints | near white, slightly cool | photos; not yet measured as a number |
No part glows.

## 5. Moving parts
Sleeves bend at the elbow and swing with the arms; the hanging part below the hips moves partly with the thighs (skin weights in `people.py`); the cloth itself does not simulate folds.

## 6. Where the sources disagree
- Lower-body width: 55.7 cm (IMG_2422), 52.4 cm (IMG_2423), 60.3 cm (IMG_2428, back, taken over a wider band). The outline check uses the median of the three per centimetre.
- Sleeve length: IMG_2422's right sleeve runs off the photo (46.2 cm); the others give 51.2-54.3 cm.
- Trust the straightened flat-lay photos over the worn video for size; trust the video for colour as filmed.

## 7. Model values and check (2026-12-03)
`sim/shirt_render/people.py` constants after the outline loop (`shirt_profile.py` measures the 3D shirt as if laid flat; `shirt_outline.py` scores the overlap with the photos' outlines):

| Constant | Before | Now |
|---|---|---|
| CHEST_SCALE, CHEST_FROM, CHEST_TO | 1.0, 0.17, 0.34 m | 1.2, 0.10, 0.24 m |
| HEM_A, HEM_B (hem ellipse) | 0.215, 0.150 m | 0.1849, 0.129 m |
| Hem below hips | could tuck inward (ballooned once fitted) | hangs straight or flares, never tucks in |
| SLEEVE_END, SLEEVE_TAPER, SLEEVE_TAPER_FROM | 0.91, 0.020, 0.35 | 1.13, 0.040, 0.1 |

| Outline overlap (IoU) | Before | Now |
|---|---|---|
| Body, armpits to hem | 0.909 | 0.919 |
| Sleeves | 0.744 | 0.877 |

Remaining difference: the model body's hips are wider than the real shirt's lower half (model 58-61 cm flat against 54-56 cm), because the 3D shirt cannot hang narrower than the body under it. A slimmer body build for the target, or a worn-outline check against the video, is the next step for the body; sleeves end a little past the wrist, as an oversized sleeve does.
