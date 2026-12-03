**Version 2: shared fabric, any body, balanced crops. Started 2026-12-02** (render and processing times below) with Blender 5.3 and MPFB 2.0.18 on an RTX 5060 Ti, two copies. Nothing here is real footage. Textures use the owner's shirt photos and a retailer's product photo (sleeve lettering), so the images stay on this machine and out of git.

## Changes from version 1
- Every top is cut from the same cloth. The hardest lookalike (`blue_long_exact`) is the shirt itself with the print removed, same shade range; checked to render pixel for pixel like a print-free shirt.
- Any of eight long-sleeve bodies can wear the shirt or a lookalike, so body shape carries no information.
- Training "other" crops are about two thirds blue tops and one third other colours.

## Unchanged, still weak
Camera height 2.5 to 6 m, aimed near the scene centre from 3.5 to 14 m back, fixed 66 degree field of view, no roll. People are rarely hidden. Simple ground, trees and walls; procedural walk; no cloth motion.

## Contents
| Folder | What it is |
|---|---|
| `scenes/` | Rendered scenes with processed frames and labels (class 0 person, 1 target); `test*` folders are held out |
| `crops/` | Person crops sorted into target and other, with `index.csv` |
| `model/` | Classifier, scores of this and the first model on this test set, blank-shirt check, real-photo check |
