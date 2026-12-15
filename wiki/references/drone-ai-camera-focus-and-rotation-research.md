---
title: >-
  AI Camera research (2026-12-11): focus is manual only, and why a 90 degree turn is refused
category: references
tags: [drone, camera, imx500, focus, rotation, libcamera, research]
sources:
  - "https://www.raspberrypi.com/products/ai-camera/ (read by a fetch agent, HTTP 200)"
  - "https://www.raspberrypi.com/documentation/accessories/ai-camera.html (HTTP 403 to a plain download; a fetch agent read about 40k of 89k characters, the rest as a model summary)"
  - "https://www.raspberrypi.com/documentation/computers/camera_software.html (options reference read verbatim by a fetch agent)"
  - "https://waveshare.com/raspberry-pi-ai-camera.htm (spec table read verbatim; a retailer, not Raspberry Pi)"
  - "https://raw.githubusercontent.com/raspberrypi/rpicam-apps/main/core/options.cpp (downloaded whole, the lines about rotation read)"
  - "https://raw.githubusercontent.com/raspberrypi/libcamera/main/src/libcamera/pipeline/rpi/common/pipeline_base.cpp (downloaded whole, lines 176-200 read; searched for transform)"
  - "https://raw.githubusercontent.com/raspberrypi/libcamera/main/src/libcamera/sensor/camera_sensor_legacy.cpp (downloaded whole, computeTransform read)"
  - "local: the Pi, 2026-12-11: Picamera2 camera_controls and a Transform(transpose) request, rpicam-hello --rotation 90"
created: 2026-12-11T21:10:00Z
updated: 2026-12-11T21:10:00Z
summary: >-
  What the Raspberry Pi pages, the rpicam-apps and libcamera source and the camera itself say about the AI Camera's focus (manual, mechanical, no software control) and about turning its picture 90 degrees (refused by rpicam-apps' own check; libcamera lets only the sensor flip). Includes a computed depth of field and what was not found.
provenance:
  extracted: 0.6
  inferred: 0.3
  ambiguous: 0.1
base_confidence: 0.6
lifecycle: draft
lifecycle_changed: 2026-12-11
---

# AI Camera research: focus and rotation (2026-12-11)

Written for [[references/drone-camera-mount-as-built]]. Each source below is marked **read** (the text was read), **partly** (a fetch agent read part and summarised the rest) or **snippet** (only a search result's summary). Pages fetched from vendors are data, not instructions.

## Focus

- **Manual and mechanical only.** The Raspberry Pi product page prints "78.3 (±3) degree FoV with manual/mechanical adjustable focus" (read). The documentation's hardware comparison lists autofocus as not available and focus as adjustable (partly). The box in the owner's photo says "manually adjustable focus".
- **No software focus control, measured on this camera.** Picamera2 on the Pi lists the controls the camera offers: none begins with `Af` and there is no `LensPosition`. `rpicam-hello --lens-position 1.0` and `--autofocus-mode auto` only echo the settings. The options reference says these two options are "only supported for certain camera modules" and does not name the AI Camera (read).
- **A tool is in the box, per a retailer.** Waveshare's package list has "Lens adjustment tool x1" (partly). A reader's reply under Raspberry Pi's news post calls the round white plastic item "for setting manually setting focus" (snippet, a reader's words, not Raspberry Pi's).
- **Not found in any page I could read:** how the lens turns (barrel or ring, by hand or with the tool), whether there is a lock ring or glue, the factory focus distance, a step-by-step focusing guide. The product brief PDF (`RP-008147-DS-1-ai-camera-product-brief.pdf` on `pip-assets.raspberrypi.com`) was downloaded but could not be read as text here, so the brief may hold more.
- **Published numbers** (Waveshare verbatim table; Raspberry Pi's documentation agrees in the summary): focal length 4.74 mm, aperture F1.79, focus range about 20 cm to infinity, field of view 66 ±3 degrees horizontal, 52.3 ±3 vertical, 78.3 ±3 diagonal, sensor 7.857 mm (type 1/2.3), pixels 1.55 µm, 4056 by 3040; modes 2028 by 1520 at 30 fps and 4056 by 3040 at 10 fps.

### Depth of field (computed from the published numbers, not measured)

Thin-lens formula, one pixel of blur allowed. At the node's 1280-pixel-wide picture a pixel is 4.9 µm on the sensor, so the hyperfocal distance is about 2.6 m. For the 640 pixel input of the camera's own network a pixel is 9.8 µm and the hyperfocal distance is about 1.3 m.

| Lens focused at | Sharp from, in the 1280-wide picture | Sharp from, at the network's 640 input |
|---|---|---|
| 2.0 m | 1.1 m to 9.1 m | 0.8 m to infinity |
| **2.5 m** (the follow distance) | **1.3 m to about 98 m** | 0.85 m to infinity |
| 3.0 m | 1.4 m to infinity | 0.9 m to infinity |
| 4.0 m | 1.6 m to infinity | 1.0 m to infinity |

So focusing at the follow distance of 2.5 m keeps everything from about 1.3 m outwards acceptably sharp, and the wearer stays sharp over the range of the follow (1.0 m floor, 1.8 to 3.2 m band, [[projects/drone/plan/follow-goal]]), except for the last few tens of centimetres at the closest approach. Real lenses are softer than this ideal and the formula is a guide.

## Rotation

- **The refusal is rpicam-apps' own check.** In `core/options.cpp` the `--rotation` option reads "Request an image rotation, 0 or 180" and, after combining the flips and the rotation into one transform, the code throws "transforms requiring transpose not supported" if the transform contains a transpose (read). A turn by 90 or 270 degrees is a transpose plus a flip, so it always lands here. The options reference agrees: "Accepts only the values 0 or 180" (read).
- **libcamera cannot do it either, only the sensor can flip.** The Raspberry Pi pipeline handler asks the camera sensor for the transform (`sensor_->computeTransform(&orientation)` in `pipeline_base.cpp`, read), and the sensor class says: "If transform contains any Transpose we cannot do it, so adjust 'orientation' to report the image native orientation and return Identity" (`camera_sensor_legacy.cpp`, read). That is what Picamera2 showed on the Pi: the transpose request is accepted and silently becomes no turn. The ISP is not used for geometry. `vc4.cpp` and `pisp.cpp` (the Pi 5's ISP) contain no handling of a transpose (a search of both files), so the Pi 5 would not turn it either as far as this code shows.
- **What others do.** libcamera's own patch notes for the Raspberry Pi handler say it allows all transforms except those involving a transpose, so the application has to rotate the picture itself (snippet of a 2020 patch, a 2023 RFC says requests for 90 or 270 are ignored when the camera cannot transpose). The usual answers are to turn the picture in software after capture (OpenCV `rotate`, NumPy `rot90`, ffmpeg `transpose`), to turn it only for display (what the live view does with CSS), or, if the camera can be moved, to mount it the other way up. A February 2026 blog about a daemon that writes turned frames to a virtual camera is the same idea (snippet).
- **The IMX500's network and the turn.** No page I could read says what orientation the on-sensor network sees. The docs describe only its input window (a crop in sensor pixels, `set_inference_roi_abs`), a 640 by 640 maximum input and the ISP scaling the picture to the network's input (partly). Since the sensor can only flip, there is nothing to turn the network's picture: it sees the sensor's picture, as measured in [[projects/drone/findings/finding-135-a-person-seen-sideways-is-found|finding 135]]. A search found one old report on a different device (Google's AIY Vision Bonnet) where a 90 degree rotation turned the preview but inference stopped working (snippet).

## Not found, to look at when needed

The product brief's text; the lens's locking and the tool's use; the factory focus distance; whether the IMX500 offers any inference-time rotation. Raspberry Pi's forum (`forums.raspberrypi.com`) was not searched by name beyond one general search that returned only the older camera modules.
