---
title: >-
  AI Camera mount as built (2026-12-11): rolled 90 degrees, no tilt, turned a little left
category: references
tags: [drone, camera, mount, imx500, hardware]
sources:
  - "conversation:2026-12-11 (the owner's description of the mount)"
  - "local: wiki/projects/drone/build-photos/2026-12-11_193315_camera-mount-*.jpg and 2026-12-11_193315_camera-test-scene-*.jpg"
  - "local: the camera's own frames of 2026-12-11 19:13 to 19:17 (wiki/projects/drone/build-photos/2026-12-11_1913*, _1916*, _1917*)"
  - "local: sim/flight_profile.json, node/src/main.cpp, node/src/control/target_geometry.hpp"
created: 2026-12-11T19:50:00Z
updated: 2026-12-11T19:50:00Z
summary: >-
  How the AI Camera sits on the frame today: rolled 90 degrees to the left, no downward tilt, turned slightly left, taped on. What that does to the flight geometry and to the on-camera detector, and what the node and the flight profile still assume instead.
provenance:
  extracted: 0.7
  inferred: 0.2
  ambiguous: 0.1
base_confidence: 0.6
lifecycle: draft
lifecycle_changed: 2026-12-11
---

# AI Camera mount as built (2026-12-11)

The owner fixed the Raspberry Pi AI Camera (Sony IMX500) to the frame on 2026-12-11 with tape, in the little room there is. Nothing here was measured with a tool: it is the owner's report, the photos and the camera's own frames. Hub: [[projects/drone/drone-project-overview]]. Where it is tracked: [[projects/drone/problems/H5-the-camera-is-not-here-and-its|H5]] (the mount), [[projects/drone/problems/F6-the-cameras-lens-its-tilt-and-the|F6]] (lens and tilt to measure), the build tracker's 2026-12-11 rows and photos ([[projects/drone/drone-build-tracker]]).

What has to change because of it, in order: [[projects/drone/plan/camera-mount-changes|what the mount changes]].

**2026-12-20: the tilt is in doubt.** The first real follow's video puts the lens about 10 degrees down on the bench, not 22 ([[projects/drone/problems/F27-the-program-takes-the-camera-to-look|F27]]).

## As built

| Item | As built | Source |
|---|---|---|
| Roll | **Rolled 90 degrees to the left** (anticlockwise, seen from behind the drone) because there was no room to mount it upright. The top of the picture points to the drone's left, so **the world's up is at the picture's right edge and the ground at its left edge.** | owner; checked on the camera's frames |
| Turning the picture upright | Rotate it **90 degrees anticlockwise** (the right edge goes to the top). Checked on the 19:17 frame: the can's text then reads normally, so it is a pure rotation, not a mirror. | frame of 2026-12-11 19:17 |
| Downward tilt | **None**: the lens looks level with the airframe. The flight profile assumes 25 degrees down (`tilt_down_deg`). | owner; not measured |
| Turn | **Slightly to the left of the nose.** Parts behind the camera board tilted it when it was fixed. The toy the owner expected straight ahead is cut off at the picture's bottom edge, which is the drone's right (with the roll above, picture bottom = drone's right). | owner; the frames |
| Focus | Not set for any flight distance. The hand ring is untouched as far as is known; the test frames were out of focus on objects a short way off. | frames |
| Lens | Published: 66.3 degrees horizontal (plus or minus 3), 4:3 (`sim/flight_profile.json`). The box says "76-degree field of view" without saying which direction; Raspberry Pi's product page says 78.3 (±3) degrees and the retailer table gives 66 ±3 horizontal, 52.3 ±3 vertical, 78.3 ±3 diagonal, so the box's figure is a diagonal one (a 66.3 degree wide 4:3 view is 78.5 degrees on the diagonal, by arithmetic). None of it is measured on this lens ([[references/drone-ai-camera-focus-and-rotation-research]]). | box photo; profile |
| Place | At the front end of the Pi, the board standing on its edge against a carbon plate, held with pink tape; the ribbon cable runs back to the Pi. | photos 2026-12-11 19:33 |

A note on the words: the owner wrote that the floor is at the picture's right and the sky at its left. The recorded frames show the reverse (sky and wall at the right, table at the left), which is also what "rolled to the left" gives. The frames are taken as the record.

## What the roll does (from the published lens)

- **The picture's long side is now the world's vertical.** View: about 66 degrees up and down, about 52 degrees left and right. The profile assumes the opposite (52 up and down, 66 left and right).
- **Sideways coverage at the follow distance is smaller.** At 2.5 m the picture is 2.45 m wide (3.27 m upright); at 1 m it is 0.98 m wide. A person stepping sideways at 1.5 m/s at 2.5 m moves about 34 degrees a second and would leave a 26-degree half-view in about 0.8 s unless the drone turns with them (the goal's turn limit is 60 degrees a second).
- **Up and down coverage is larger.** With the drone 2 m up and no tilt, the lowest point in the picture on the wearer's line is 0.37 m above the ground at 2.5 m, 0.69 m at 2 m, 1.02 m at 1.5 m. A tilt of 10 degrees down shows the feet from 2.5 m and a tilt of 15 degrees from 2 m. The nose-down pitch of a forward flight adds a few degrees.
- **Everything the node reads from the picture's x and y is swapped.** The wearer's bearing (yaw) is now the picture's vertical position, and the wearer's height is the picture's horizontal extent. The node has no rotation setting: its picture size (`image_width`, `image_height`), its lens tilt (`camera_pitch_deg`) and its lens angles assume the upright 1280 by 960 picture.
- **The camera's own detector cannot be fixed in software.** The IMX500 runs its network on the sensor's picture before anything reaches the Pi. The sensor can flip 180 degrees; it cannot turn 90, and the inference window only crops. So the model sees every person lying on their side. Only the Pi's own models can be fed a turned picture, and the Pi's ISP cannot turn it either (a transpose is refused). Turning the whole 1280 by 960 picture costs 2.2 to 11 ms on the Pi, so the node should not do it: it turns the boxes (about 2 ns), the crops it reads (0.05 to 0.3 ms) and the shrunken picture for the Pi's detector (0.12 ms) ([[projects/drone/findings/finding-136-turning-the-whole-camera-picture-costs|finding 136]]).
- **Measured cost of the sideways view** ([[projects/drone/findings/finding-135-a-person-seen-sideways-is-found|finding 135]], float models on the simulated test sets): at the follow distance (2.5 to 6 m) the stock YOLO11n finds the wearer in 100% of frames upright and 58% sideways; the version 3.2 fine-tuned detector 69% upright and 0% sideways. At 8 to 15 m the stock model drops from 94-100% to 60% at 8-10 m and 7% at 12-15 m. A frame turned back upright restores the upright figures, but only the Pi's models can be given one. Problems logged: [[projects/drone/problems/D11-the-cameras-own-detector-sees-people-sideways|D11]] (the camera's detector), [[projects/drone/problems/F10-the-node-cannot-read-a-camera-rolled|F10]] (the node's roll setting).

## Do not

- Do not feed these frames to the geometry, the tracker or the Pi's detector without turning them 90 degrees anticlockwise first.
- Do not edit `sim/flight_profile.json` (picture size, lens angles, tilt) until the owner has chosen between remounting upright and keeping the roll. Either way the profile is the one place to change, followed by `--sync`, `--check` and a new baseline flight (the working rules).
- Do not read the on-camera detector's results on this mount as the detector's real recall: the sideways view is a different test.

## Options

**The owner cannot move the camera at all (2026-12-11), so the roll stays** and option 1 is out. Of the other two, option 2 is the likely first step (software only, the upright figures hold); the choice between them and the order of work are not decided.

1. ~~**Remount upright, with a downward tilt.**~~ Out: the camera cannot be moved. (It would have needed no software change.)
2. **Keep the roll, move detection to the Pi** and turn the picture in software before the node. Costs the Pi's cores the camera would have saved (the Pi's detector used 2.9 of 4 cores, [[references/drone-pi4-bench-metrics]]); the node needs a roll setting, a portrait picture size and the lens angles swapped; the profile and the simulator camera need the same roll.
3. **Keep the roll and keep the on-camera detector,** retrained and re-exported on pictures turned the same way. A change to the training recipes and a re-export; new data versions wait for the owner's yes (`docs/DATA_POOLS.md`).

## Live view on the PC

`bash tools/pi_camera_view/view.sh` (or `--detect` to draw the stock on-sensor detector's boxes) starts `tools/pi_camera_view/camera_stream.py` on the Pi; open `http://192.168.50.2:8080/` on the PC. The browser turns the picture upright (`?roll=0` shows the raw sensor picture). Measured 2026-12-11: 15.0 frames a second at 1280 by 960 over the cable, a frame every 66 ms (longest gap 75 ms), about 40 KB a frame, the camera tool using about 30% of one core; first picture 1.7 s after the page opens. The camera is held only while a browser watches (released 3 s after the last one leaves), and only one process can hold it: close the page before the node, a recording or another test. The stream is for looking and for setting the lens focus; it is not a way to run the node.

**Record and Photo buttons (2026-12-11).** The page has a Record / Stop button and a Photo button. Files are saved **on the Pi in `/home/drone/camera_captures/`** (the SD card), named with the PC's clock: `<YYYYMMDD_HHMMSS>_rec.avi` (the stream's JPEG frames copied into an AVI without re-encoding, plus `_rec.json` with the size, frame count and the frame rate used) and `<YYYYMMDD_HHMMSS>_photo.jpg` (the stream's current frame at the stream's size, 1280 by 960, not a full-resolution still). They are saved **as the sensor sees them (sideways), not turned**. The page's "saved files" link lists them with download links. From the PC, `bash tools/pi_camera_view/fetch_captures.sh` copies new files to `sources/downloads/camera_captures/` in this repo (git-ignored) and makes `_upright` copies (turned 90 degrees anticlockwise, the video re-encoded as MJPEG). A recording keeps the camera open even if the page is closed, stops by itself after 600 s (`--max-record-s`) or when the Pi has under 0.5 GB free, and refuses to start under 1.5 GB free. Size: about 80 KB a frame at the default quality 80 (1.2 MB/s, 72 MB a minute), 160 KB at quality 90. Tested 2026-12-11 on the real camera: a 4.75 s recording started from a command with no page open gave 71 frames at 14.95 fps (ffprobe: 71 frames, 4.75 s, 1280 by 960), the button test gave 128 frames in 8.53 s (15.0 fps), the download link served a photo, and the upright copy of a recording came out 960 by 1280 and upright. The test files were deleted afterwards. Keep wiki-worthy pictures by copying them into `wiki/projects/drone/build-photos/` with a time-stamped name and a photo-log line.

## Focusing

**Focus is manual and mechanical only.** The camera offers no focus control to software (no `AfMode`, no `LensPosition`, checked on the Pi), so the lens is turned by hand; a lens adjustment tool is listed in the box by one retailer. How the lens turns, whether it has a lock and the factory setting are not in any page that could be read ([[references/drone-ai-camera-focus-and-rotation-research]]). The numbers on the focus meter below are a guide and the picture is the judge.

**Where to focus:** at about 2.5 m, the follow distance. From the published lens (4.74 mm, F1.79) that keeps everything from about 1.3 m outwards acceptably sharp in the node's 1280-wide picture (computed, not measured).

**How to know it is focused:** the live view (`bash tools/pi_camera_view/view.sh --quality 90`, then `http://192.168.50.2:8080/`) shows a yellow box in the middle of the picture, a sharpness number for it, the best number so far and a ten-second graph, and an enlarged copy of the box. The number is the variance of the Laplacian of the box's brightness: it is high when edges are crisp and low when they are soft, and it is only comparable between readings of the same scene in the same light.

1. Print `tools/pi_camera_view/focus_chart_A4_landscape.png` at 100% on A4 landscape (checks are 5 mm; regenerate with `tools/pi_camera_view/make_focus_chart.py`). Stand it flat 2.5 m in front of the lens (a wall, a board), lit evenly with no glare on the paper, so that it fills the yellow box. The picture is sideways in the sensor but the page shows it upright: move the chart until it sits in the box.
2. Click "reset best". Turn the lens a small step (about an eighth of a turn) with your fingertips or the tool from the box. Wait a second for the number to settle. If it rose, keep going the same way; if it fell, go the other way.
3. Go past the peak until the number falls, then come back to the peak. At focus the enlarged box shows clean black and white checks and the star's spokes reach close to the centre; out of focus they turn grey.
4. Stop at 95% or more of the best number. Do not touch the lens afterwards. If there is a lock ring, tighten it lightly; if the lens does not turn with light pressure, stop and do not force it, and do not press on the lens glass or pull the board.
5. Check with the chart (or a page of print) at about 1.5 m and 5 m: the checks should still show as checks. Write the sharpness reading at 2.5 m in the tracker's test log with the date, so a later reading can show whether the focus has shifted.

The current picture is out of focus: the bear's fur in the box reads about 2 on the meter, a blurred value (2026-12-11, 20:40).

## Tilt: the angle to aim for (calculated 2026-12-11)

**Set the lens about 25 degrees below level (22 to 28 is fine).** The angle to measure is the tilt: between level and where the lens points, with the drone level (not the roll and not the turn to the left). Diagram, with the wedge and the check: `docs/qav250-reference/camera-tilt-diagram.png` (regenerate with `tools/pi_camera_view/make_tilt_diagram.py`).

- **Why:** on this rolled mount the picture's up and down is the sensor's long side, 66.3 degrees (33.15 either side of where the lens points). The follow goal has the lens 2.0 m up and the wearer 1.8 m, 1.8 to 3.2 m behind (`sim/flight_profile.json`, rung r25): the wearer then spans 3.6 degrees below level (the head at 3.2 m) to 48.0 degrees (the feet at 1.8 m). The middle of that is 25.8 degrees. At 25 degrees the picture covers 8.1 degrees above level to 58.1 below, which leaves 11.7 degrees at the top and 10.1 at the bottom: room for the drone to pitch about 10 degrees either way (hard braking or accelerating at 2 m/s2 leans it about 11) before the head or the feet leave the picture.
- **Other tilts** (head 3.6 to feet 48 degrees): level (0) cuts the feet off from 3.06 m ahead, so at 2.5 m and nearer; 10 degrees still cuts them off at 1.8 m; 15 degrees has no room for any pitch; 30 and 35 have room for only 7 and 2 degrees; 40 loses the head at 3.2 m.
- **Another place:** the lens 1.8 m up with the wearer 2.5 to 4.0 m behind (finding 143's closest place that held) centres at 18 degrees, with room for 15; a tilt of 20 to 25 degrees serves both places.
- **Side effect:** at 25 degrees only 8 degrees of the picture, 14% of its height, is above level, against half of it when level, so a bright sky is much less of the picture ([[projects/drone/plan/camera-mount-changes]], item 11).
- **Not covered:** with the lens 1.0 m from the wearer (the floor of the follow when they stop dead) the feet are 63 degrees down, past the bottom of the picture at any tilt that still holds the head at 3.2 m. The software side of a cut-off wearer is F13.
- **How to set it:** the board tilts about its bottom edge so its top moves forward. For a 25 mm tall board a wedge 0.42 x 25 = 11 mm thick at the top and nothing at the bottom does it. The size and the pivot assume the board stands on its bottom edge; how the real board is held is not recorded, so use the card-and-phone check and adjust.
- **How to check it:** (1) drone on a table, top plate level on a phone; (2) a flat card against the front of the lens, the phone stood against the card: the card leans from straight up by the tilt, its top forward when the lens looks down; (3) in the upright live view, a tape line on a far wall at exactly the lens's height sits about 14% of the picture's height below the top edge at 25 degrees (50% when level). Then the wall method of `docs/CAMERA_ANGLE_GUIDE.md` measures the tilt and the turn to the left from a picture.
- **If the tilt cannot be changed,** the answer is the place to fly and the software (F13, finding 143), not the camera.
- **Status:** calculated from the published lens and the flight profile; nothing here was measured on the drone, and the real lens may differ a little from the published figure.

### Tilt as changed (estimated from photos, 2026-12-11 23:30)

After the owner angled the camera down without a way to measure it, the tilt was read from vertical edges in the photos ([[projects/drone/findings/finding-146-the-cameras-tilt-read-from-the|finding 146]], tool `tools/pi_camera_view/estimate_tilt.py`). **About 16 degrees down** (likely 11 to 20: the left and right halves of the picture disagree, 15.5 against 10.5, and lens distortion could add a few degrees) from a room photo at 23:14 with door frames in it; the close-up toy-and-can photos of 23:22 allow 15 to 30 degrees and are weak. That is about 9 degrees short of the 25 aimed at: a wedge about 4 mm thicker at the top of a 25 mm board (25 x (sin 25 - sin 16)). To pin it to 1 to 2 degrees, take a photo of a wall with door or window frames from 2 m or more with the lens focused, or use the wall-marks method of `docs/CAMERA_ANGLE_GUIDE.md`.

**How it is held now (photos of 2026-12-11 23:24):** the board is wrapped in pink tape with a lump of black putty or glue behind it, between the board and the block under the fan plate, and the carbon plate reaches forward under the lens ([[projects/drone/drone-build-tracker]], photo log, `2026-12-11_232444_camera-mount-after-tilt-01..07`). They do not give a better angle than the picture-based estimate above. To add tilt, put more material behind the top of the board; check the bottom edge of the upright live view for the plate.

**Measuring the tilt from the mount (2026-12-12):** a card held flat on the lens front with a plumb string tied to its top gives tilt = atan(gap / drop) with a ruler, about 0.6 degrees per millimetre of gap at a 100 mm drop; or photograph it straight out from the drone's side (1.5 to 2 m, phone at lens height, zoomed, within 15 degrees of square-on). Diagram `docs/qav250-reference/camera-tilt-photo-setup.png`, steps in `docs/CAMERA_ANGLE_GUIDE.md`. The seven hand-held photos of 2026-12-11 could not be turned into an angle because they had no vertical in them and were not square-on.

**Measured with a card and string (2026-12-12, [[projects/drone/findings/finding-148-a-card-and-string-measurement-puts|finding 148]]):** a gap of about 33 mm on a standard playing card (88.9 mm long, held long side vertical, confirmed by the owner) is about **22 degrees down**, give or take 2. That replaces the picture-based 16 as the best estimate: the picture method agrees once an ordinary barrel distortion of the lens is allowed for. 22 is inside the 22 to 28 aimed at, at its low end (room for 7 degrees of drone pitch instead of 10 at 25); about 1.3 mm more wedge at the top of the 25 mm board would make 25.
