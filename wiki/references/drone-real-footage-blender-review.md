---
title: Real footage as a Blender reference
category: references
tags: [drone, blender, data]
sources:
  - "conversation:2026-12-12"
  - "docs/SHIRT_BUILD_SPEC.md"
  - "sim/shirt_render/people.py"
created: 2026-12-13T02:55:00Z
updated: 2026-12-13T02:55:00Z
summary: >-
  How the shirt was reconstructed and which real scenes can reveal limits in cloth, movement, visibility and lighting.
base_confidence: 0.8
lifecycle: draft
lifecycle_changed: 2026-12-13
---

# Real footage as a Blender reference

Start with [[projects/drone/findings/finding-166-the-shirt-model-agreed-with-132|finding 166]] for files, counts and the model comparison. These are proposed comparisons. No new render version was started. Script names below are relative to `sim/shirt_render/`.

## What the first recordings supplied

The 20 flat-lay and detail photos in `sources/downloads/target_shirt_2026-12-03/` established the asset. `make_textures_real.py` rectified tile intersections, used paper in 2423 to estimate the tile reflectance, removed broad indoor illumination and cut panels from 2422 and 2428. The output includes plain versions and base colour. Local folds remain baked into the maps. `shirt_profile.py` and `shirt_outline.py` checked dimensions and shape. `shirt_lettering.py` addressed sleeve placement. See `docs/SHIRT_BUILD_SPEC.md`.

The two phone videos supplied 253 scored crops of the wearer. `window_twin.py` helped compare glass, brightness, grass detail and blur. The early comparisons exposed poor back views. Those identity scores cannot be compared directly to finding 166, which asks whether identifying details show. The current direction in `docs/DATA_QUALITY_SPEC.md` keeps phone footage as reference. See [[references/drone-data-versions|version history]].

## What to compare first

**Visibility and pose.** At 2643 seconds 40, 64, 96 and 104, inspect the bent body, arm position and play equipment. Compare with open turns in 2645 around 6–20 s. The playground and parking lot differ in lighting, distance, motion and framing together. The gap in finding 166 cannot isolate any one cause. In a paired Blender check keep pose, camera, light and seed fixed, then add a post, rail or slide separately. Save colour, person and print masks. Compare visible torso and sleeve area, detector box changes and final padded crops at model size. Check label changes against what is actually legible.

**Another person walking past.** Use 2642 around 90–135 s for overlapping bodies, 2646 around 55–80 s for railings and foreground objects and 2648 around 57–63 s for a horizontal obstruction. Review the continuous MOVs before assigning event boundaries. Separate one person's print appearing inside another's box from a solid object hiding the print. `prepare_v3.py` drops boxes above `max_overlap` (0.20 in v3.5, measured as other people’s share of the box). Count drops as well as kept examples. A more crowded scene can yield fewer useful crops. Keep mixed cases separate for evaluation pending [[projects/drone/problems/C10-a-person-crossing-in-front-of-the|C10]], deferred from v3.5. Related [[projects/drone/problems/C19-people-cut-by-the-frame-or-half|C19]].

**Body, hair and cloth.** MPFB bodies, trousers, short hair options, accessories and pose variants already exist. `people.py` uses rig weights for the hem and arms and shader bump for weave. The fabric does not form new physical folds. Use 2645 turns and 2643 crouches to compare cuff rotation, sleeve twisting, shoulder silhouette, hem lift and hair covering the collar. Try pose-driven corrective shapes first. A short cached cloth simulation could serve as a comparison for elbow and waist folds. Check that the colour and identification passes use the same deformed mesh. Keep existing photo-derived lettering and compare flatter fabric colour maps under moving light to detect baked shadows. Check the same garment fit on other tops. Longer hair was previously set aside. Treat it as a possible coverage check, independent of shirt label.

**Motion.** `env_video.py:pose_people` applies motion-capture joints and places the rig on the ground. A still pose does not guarantee believable transitions. Compare original video at normal speed with a short side view of the rig. Inspect planted feet for sliding, weight transfer, torso twist, arm swing, hand contact, self-intersection and sleeve movement through stop, turn and crouch. Use uncut video for timing. The one-second samples cannot establish foot contact or motion blur. See [[projects/drone/problems/C20-the-test-crops-hold-no-target-with|C20]].

**Light and camera.** Compare the same material in dappled shade (2642 around 367–420 s), low outdoor light (2645) and mixed indoor lighting (2646). Use the local Poly Haven skies and surfaces, Cycles sun and area lights, canopy shadows, window light and floor bounce. Compare shadow softness, clipped highlights and print-to-cloth contrast at matched crop sizes. Phone auto-exposure and white balance make absolute colour calibration unreliable. Use [[projects/drone/findings/finding-156-the-real-cameras-look-measured-and|156]] for measured sensor softness and noise. Avoid applying the filter twice. [[projects/drone/findings/finding-159-the-8-bit-turned-detector-passes|159]] covers the earlier detector comparison.

## Local tools and acceptance checks

On December 12 a background startup with auto-execution disabled confirmed Blender 5.3.0 at `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`, MPFB initialized, Cycles enabled and OptiX enumerating the RTX 5060 Ti. This checked availability only. No scene render or throughput test ran. Existing assets include the seven outdoor environments, composed streets, yards and woodland, and motion data. A mall or playground could first be represented by simple geometry for light and cover.

Keep any approved comparison small and paired. Check `check_id_pass.py`, contact sheets and rejected crops before scaling. [[projects/drone/findings/finding-106-version-3-5s-pilot-loses-targets-to|106]] shows how a new label rule shifted the class mix. Report class counts by pose and cover, then compare at matched false acceptance on the existing held-out stills and video sets across seeds. Test similar blue garments with different prints separately ([[projects/drone/problems/C22-a-blue-long-sleeve-with-another-print|C22]]). The reviewed mall negatives cannot establish that this case is solved. Reusing these clips to shape renders makes them development references. Preserve separate sessions for future independent tests.
