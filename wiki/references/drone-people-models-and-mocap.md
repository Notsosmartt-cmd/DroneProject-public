---
title: >-
  Free people models and motion capture for the Blender renders
category: references
tags: [drone, blender, synthetic-data, mpfb, mocap]
sources:
  - https://static.makehumancommunity.org/assets/assetpacks.html
  - https://static.makehumancommunity.org/mpfb/docs/rigging_posing/mixamo.html
  - https://renderpeople.com/free-3d-model/
  - https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset
  - https://www.ianxmason.com/100style
  - https://github.com/orangeduck/100style-retarget
  - https://rancidmilk.itch.io/free-character-animations
  - https://www.rokoko.com/mocap/free-mocap-assets
  - https://github.com/KBSBAUDRICE/Retarget
created: 2026-12-03T00:00:00Z
updated: 2026-12-03T12:00:00Z
summary: >-
  Where to get free rigged people, clothes, hair and motion clips for the shirt renders in Blender 5.3 with MPFB, and the simplest free ways to put motion capture on an MPFB body.
provenance:
  extracted: 0.7
  inferred: 0.25
  ambiguous: 0.05
base_confidence: 0.6
lifecycle: draft
lifecycle_changed: 2026-12-03
---

# Free people models and motion capture for the Blender renders

> Read 2026-12-03. Downloaded 2026-12-03: six MPFB packs and the Bandai Namco set (below). Rows marked (S) come from search summaries, not the page itself. The owner treats licences as no concern for this at-home project; they are listed for reference only. Hub: [[projects/drone/drone-project-overview]]. Render work: [[references/drone-synthetic-shirt-data]].

Why: the rendered people are MPFB bodies with a scripted walk and look stiff and alike. At 5-15 m they are 100-400 px tall, so variety of build, clothes, hair and natural movement matters more than close detail.

## People
| Source | What is there | Format | Account | Notes |
|---|---|---|---|---|
| MPFB asset packs (makehumancommunity.org) | 65 packs: shirts01-03, pants01-03, shoes, dresses, suits, hats, glasses, hair01-03, skins01-03, beards, poses. shirts02 is 13 items, 167 MB | MPFB native, rigged with the body | None, direct zip | Best fit: MPFB is already installed. hair02 is heavy. CC0 / CC-BY |
| MakeHuman user asset repository | A few thousand assets | MPFB native | None | Browsing closed 2026-10-21; files still online, listed in `assets.json` |
| Renderpeople free | 1 rigged, 1 animated, several posed scans | FBX (10-15k quads, 8k textures); posed ones have .blend | None stated | Photoreal; too few for variety. Good as a realism check |
| Mixamo | About 100 characters (S) | FBX, rigged | Adobe ID | Mostly stylised; its value is the auto-rigger and the clips |
| ActorCore free (S) | A few scans, about 30 motions | FBX | Reallusion account | Good scans, few of them |
| Sketchfab | Varies; filter "downloadable + rigged" | glb / FBX | Free account | Check each model; many are posed only |

Weak or not useful: AXYZ free (posed only), Ready Player Me (closed 2026-01-31), MB-Lab (archived), Quaternius (low poly). BlendSwap 16674's low-poly man (blend/8012) was set aside on 2026-12-02 only because the environment list was for places, not characters; it is low poly in any case.

## Motion capture
| Source | Motions | Format | Account | Notes |
|---|---|---|---|---|
| Bandai Namco Research motion dataset (GitHub) | Set 2: 2,902 clips at 30 fps (walk, walk-turn left/right, run, wave, raise one or both hands) in 7 styles; set 1: 175 clips in 15 styles | BVH | None | Professional actors, cleaned. Best for walking and turning |
| 100STYLE | 100 styles of forward, back and sideways walk and run, idle, transitions; 60 fps | BVH; full set about 16 GB | None | Gait variety; some styles silly |
| 100STYLE retargeted (orangeduck) | Same clips on one skinned rig | FBX + BVH | None | Easier to use; no fingers |
| CMU via RancidMilk (itch.io) | 2,000+ CMU clips: crouch, kneel, look around, reach | FBX, 441 MB (motion only) | None | Widest range of actions; some jitter |
| CMU raw via cgspeed (S) | 2,500+ clips at 120 fps | BVH | None | Same data |
| Mixamo | About 2,400 clips (S): walks, idles, kneel, crouch, look around | FBX | Adobe ID | Works straight onto MPFB (below) |
| Rokoko free library | 263 clips, types not listed | FBX (S) | Sign-up form | Unknown mix |

Not useful: Truebones (free codes ended), AMASS (account and SMPL-X, no MPFB route), Quaternius UAL (stylised).

## Putting motion on an MPFB body (Blender 5.3)
1. **Mixamo, built into MPFB:** set the rig type to Mixamo, export a "reduced doll" FBX, rig it on Mixamo, download clips without skin, import with automatic bone orientation, then "map mixamo > snap to mixamo". MPFB has no BVH importer.
2. **Retarget extension** (GitHub fork of Expy Kit, for Blender 5): any FBX or BVH; Bandai, 100STYLE and CMU each need one saved bone-name map. Untested here.
3. **By hand:** File > Import > BVH, match hip height, Copy Rotation constraints per bone, Bake Action.
4. Rokoko's add-on needs a login and its Blender 5 support is unconfirmed; Diffeomorphic's BVH retargeter targets Blender 4.1.

## Suggested start
MPFB packs for clothes, hair and skins on varied MPFB bodies; Bandai Namco set 2 for walking, turning and raised arms; CMU (RancidMilk) for crouching and kneeling. First retarget route to try: MPFB's Mixamo rig with Mixamo clips; for BVH sets, the Retarget extension with one saved map per source.

## Downloaded and in use (2026-12-03)
| What | From | Size | Where it lives |
|---|---|---|---|
| MPFB hair01, hair02, hair03 (60 hairstyles) | files.makehumancommunity.org asset_packs | 217, 68, 38 MB zips | unpacked into MPFB's user data folder (`%APPDATA%/Blender Foundation/Blender/5.3/extensions/.user/blender_org/mpfb/data/hair`); zips in `sources/downloads/mpfb_packs/zips/` |
| MPFB pants01, pants02, pants03 (25 trousers and shorts) | same | 20, 125, 46 MB zips | same folder, `data/clothes` |
| Bandai Namco Research motion dataset 1 and 2 | GitHub master zip | 300 MB zip; 3,077 BVH clips | `sources/downloads/bandai_motion/` |

All of it is data (OBJ, PNG, MHCLO, MHMAT, BVH); nothing from the motion repository's `src/` or `utils/` was run. `sources/downloads/` is git-ignored.

**How it is used**
- `people.py`: a person spec can name `hair_asset` and `pants_asset` (.mhclo paths). MPFB fits them to the body and skins them to the rig; trousers take the person's legs colour and are trimmed above the shirt hem so they cannot poke through the shirt; hair keeps its alpha cards, tinted to the hair colour.
- `mocap_poses.py` reads the BVH files (its own reader, forward kinematics), keeps joint positions only, facing -Y, Z up, and writes `out/mocap_poses.json`: 1,122 walk, 2,820 walk-turn and 7,752 standing poses. Standing frames come from the raise-hand, wave, bow, bye and guide clips while the actor stands still before or after the gesture (hips under 0.1 m/s, hands below the hips, back within 15 degrees of upright); the walking clips never stand still. In all 187 walking clips the hips move the way the body faces, so the BVH `_L` joints are the actor's left.
- `Person.mocap()` points each MPFB bone along the matching body segment and turns hips and chest to match the line across them. This needs no rest-pose match (the Bandai BVH offsets are in each joint's own frame, so its rest skeleton is not a usable T-pose) and no retarget add-on. Not carried over: bone twist, clavicles, hands, head turn.
- The window copy of the footage uses `punkduck_alpha7_curly` hair and `elvs_male_trouser` trousers, the closest by eye to the person in the real back views (dark curly shoulder-length hair, loose khaki trousers).
