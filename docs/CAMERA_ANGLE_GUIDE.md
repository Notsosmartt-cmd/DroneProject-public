# Measure the camera's angle with marks on a wall

You need no protractor. At 2 m from a wall every 3.5 cm is one degree, so a tape measure does the work. One picture gives the camera's turn to the left, its tilt and what is left of its roll. Allow about 20 minutes.

**Which tilt to aim for:** about 25 degrees below level (22 to 28 is fine), with a diagram and the reason in `docs/qav250-reference/camera-tilt-diagram.png`.

**You do not need to turn the drone.** To use turns you would have to know how far you turned it, which is the thing that needs a protractor. Instead the drone stays still, a string shows exactly where its nose points, and the picture shows where the camera points.

## What you need

- A tape measure (metric), about 2.5 m of string, masking tape, a pen.
- A clear bit of wall and a table or box 2 m in front of it.
- A phone with a level app.
- **The propellers off and the flight battery out.** The Pi on its USB adapter, its network cable to the PC.

Focus the lens first if you can ([how](../wiki/references/drone-camera-mount-as-built.md)): turning it later changes the picture slightly. Marks of 3 to 4 cm show even when the picture is soft.

## 1. Put five marks on the wall

Measure the height of the lens above the floor with the drone on its table. Put a tape cross on the wall **at that height**: this is the centre mark. Put four more exactly **50 cm** from it, middle to middle:

```
                 TOP
                  +
                  |  50 cm
                  |
   LEFT  +--------+--------+  RIGHT
           50 cm  |  50 cm
                  |  50 cm
                  +
               BOTTOM
```

Use the level app for the left-right line and let the up-down line hang from a string with a weight, so the cross is upright. Left and right are as you see them facing the wall.

## 2. Point the nose at the centre mark

1. Tape one end of the string to the **middle of the centre mark**.
2. Pull it tight, back over the top of the drone.
3. Turn the drone until the string passes **exactly midway between the two front motor shafts** and **exactly midway between the two rear motor shafts**. Measure both pairs: 2 mm off at one end is about half a degree.
4. Lay the phone on the flat top plate and shim under the legs until it reads level, both ways. Check the string again.

The string is now the line the nose points along.

## 3. Measure three things (centimetres)

| What | Call it |
|---|---|
| From the front of the lens to the centre mark, along the string (close to 200) | distance |
| How far the lens sits to one side of the string, seen from above. **Right of the string is plus, left is minus** (seen from behind the drone) | lens-right |
| How far the lens is below the centre mark's height (0 if you matched it; above is minus) | lens-drop |

## 4. Take the picture

In one terminal, start the camera page and leave it running:

```powershell
bash tools/pi_camera_view/view.sh --quality 90
```

Open http://192.168.50.2:8080/ and check that all five marks are in the picture, with good light and nobody in front of the camera. Then, in another terminal, with your own three numbers:

```powershell
python -I tools/pi_camera_view/mount_angle.py --distance 200 --lens-right 0 --lens-drop 0
```

A window opens with the picture upright. Click the middle of each mark in the order it asks for (centre, left, right, top, bottom), then press Enter. `u` undoes a click.

It answers like this:

> The camera points 5.0 degrees to the left of the nose, 1.5 degrees down; 0.4 degrees of roll left over.

## 5. Do it three times

Pick the drone up, set it down, line it up with the string again and repeat from step 2. The three turns should agree within about 1 degree. If they do not, the string is the usual reason. The answers are saved in `sources/downloads/camera_captures/mount_angle/`; the average of the three is the value to use.

**A check by eye:** if the camera is turned left, the centre mark sits to the **right** of the middle of the picture. With the lens on the string at 2 m, its offset in centimetres on the wall, divided by 3.5, is the turn in degrees.

## While you are there

- Is the carbon plate under the lens in the picture? It would show along the bottom edge of the upright picture.
- Measure how far the lens is **ahead of** and **above** the middle of the Pixhawk.

## What happens with the numbers

The turn goes into the node and the simulator (problem F14), the tilt and the lens's width into the flight profile (F6). Measure again if the tape shifts or the camera is touched.

---
The tool was tested on 200 made-up mounts with every click 2 pixels off: the turn and tilt came back within 0.2 degrees (`--selftest`). It has not been used on the real wall yet; the string and the tape measure will be the larger error, about half a degree.

## A quicker check from ordinary photos (added 2026-12-11)

If the wall marks are too much, vertical edges in ordinary photos give the tilt to about 4 to 5 degrees from one picture (the fit's own scatter is smaller than the real error), and about 2 to 3 averaged over several shots from different walls (`tools/pi_camera_view/estimate_tilt.py`, finding 146). Take them with the Photo button of the live page, with the lens focused and the angle left alone between shots.

1. **The drone level.** Top plate on a table, a phone on it reading 0.0 degrees both ways (slip something under the legs). The tilt is measured from gravity, so a tilted drone is a wrong answer.
2. **A wall with two door or window frames,** 2.5 to 4 m away, one in the left half of the picture and one in the right, each long enough to run across a third of the picture. Three photos.
3. **The same wall from 2 m and from 4 m.** The answers should agree within about 1.5 degrees; if they do not, one of the edges is not vertical.
4. **A room corner** (the line where two walls meet, plus a door frame on one of them), 3 m away, the corner near the middle of the picture. Two photos.
5. **A tall bookcase, a fridge or a wardrobe,** straight on, 2 to 3 m away, both sides in the picture. Two photos.
6. **Outdoors if you can:** from a window or door, a house corner, a utility pole or a tall building edge, 10 m or more away, two of them 20 degrees apart or more in the picture. Two photos.
7. **Optional, the best single one:** the wall-marks picture above (`mount_angle.py`), with a tape line on the wall at exactly the lens's height.

Not useful: close-ups under 1.5 m, soft pictures, a leaning monitor or ladder, edges only on one side of the picture, a picture where the angle was touched in between. Write down the time you last changed the angle.

## Measuring the mount itself with a card and a string (added 2026-12-12)

Diagram: `docs/qav250-reference/camera-tilt-photo-setup.png`. Hold a stiff card flat against the front of the lens, rising from it, tie a string with a weight (a nut) to the card's top and let it hang free. Seen from the side the string is vertical and the card leans with its top forward by the camera's tilt, so **tilt = atan(gap / drop)**: the gap is the level distance from the string to the lens front, the drop is the height of the string's tie point above the lens. With a 100 mm drop, a 29 mm gap is 16 degrees and 47 mm is 25; one millimetre is about 0.6 degrees. Measure with a ruler, and photograph it from straight out from the drone's side (1.5 to 2 m, phone at the lens's height and level, zoomed 2 x, within 15 degrees of square-on), from the left and then the right, three photos each, with the drone level (a phone on the top plate reads 0.0). Do not press on the camera; the board is only taped. A picture taken from above, behind or in front, or with no vertical reference in it, cannot be turned into an angle.

