"""How old is the camera chip's answer when the Pi gets it?   python3 chip_age.py NETWORK.rpk [FPS] [SWITCHES]

Two parts. (1) Each picture's age on arrival: the Pi's clock less the picture's SensorTimestamp. (2) Whether the answer that comes
with a picture is that picture's or an earlier one's: the exposure is switched between long and very short, which changes the picture
at a known frame; the raw answer changes with the frame it was worked out from. Numbers only, no picture kept, nobody needed in view."""
import json, sys, time, types
sys.modules["cv2"] = types.ModuleType("cv2")
import numpy as np
from picamera2 import Picamera2
from picamera2.devices import IMX500
net = sys.argv[1]; fps = float(sys.argv[2]) if len(sys.argv) > 2 else 14.0; switches = int(sys.argv[3]) if len(sys.argv) > 3 else 40
imx = IMX500(net); cam = Picamera2(imx.camera_num)
LONG, SHORT = {"ExposureTime": 30000, "AnalogueGain": 8.0}, {"ExposureTime": 60, "AnalogueGain": 1.0}
cam.start(cam.create_video_configuration(main={"size": (1280, 960), "format": "YUV420"}, controls={"FrameRate": fps, "AeEnable": False, **LONG}, buffer_count=8))
t0 = time.time()
while imx.get_outputs(cam.capture_metadata()) is None:
    if time.time() - t0 > 240: sys.exit("no result in 240 s")
rows = []
def grab():
    r = cam.capture_request(); now = time.clock_gettime(time.CLOCK_BOOTTIME); m = r.get_metadata()
    y = r.make_array("main")[:960:16, :1280:16]; r.release()
    o = imx.get_outputs(m)
    vec = None if o is None else np.concatenate([np.asarray(a, float).ravel()[:600] for a in o])
    rows.append((m["SensorTimestamp"] / 1e9, now, float(y.mean()), m["ExposureTime"], vec))
for _ in range(40): grab()
for k in range(switches):
    cam.set_controls(SHORT if k % 2 == 0 else LONG)
    for _ in range(22): grab()
cam.stop()
T = np.array([r[0] for r in rows]); age = np.array([r[1] - r[0] for r in rows]) * 1e3; B = np.array([r[2] for r in rows])
gap = np.diff(T) * 1e3; p = lambda v: [round(float(x), 1) for x in np.percentile(v, [5, 50, 95])]
print("pictures", len(rows), "without an answer", sum(r[4] is None for r in rows), "| between pictures ms 5/50/95", p(gap), "| age on arrival ms 5/50/95", p(age))
mid = (np.percentile(B, 10) + np.percentile(B, 90)) / 2; dark = B < mid
print("brightness dark/bright", round(float(B[dark].mean()), 1), round(float(B[~dark].mean()), 1))
lags = []; n = min(len(r[4]) for r in rows if r[4] is not None)
V = np.array([r[4][:n] if r[4] is not None else np.full(n, np.nan) for r in rows])
for i in np.flatnonzero(np.diff(dark.astype(int))) + 1:          # i: the first picture of the new brightness
    if i < 12 or i + 12 >= len(rows): continue
    old, new = np.nanmean(V[i - 8:i - 1], 0), np.nanmean(V[i + 6:i + 12], 0)
    if np.linalg.norm(new - old) < 1e-6: continue
    for d in range(-2, 7):                                       # the first answer nearer the new state than the old
        if np.linalg.norm(V[i + d] - new) < np.linalg.norm(V[i + d] - old): lags.append(d); break
print("the answer follows the picture by this many pictures:", {int(d): lags.count(d) for d in sorted(set(lags))})
print(json.dumps({"fps": fps, "age_ms": p(age), "gap_ms": p(gap), "lag_pictures": lags}))
