# the chip's own timing for each result; numbers only, no picture kept.  python3 chip_kpi.py NETWORK.rpk FPS SECONDS
import sys, time, types
sys.modules["cv2"] = types.ModuleType("cv2")   # not installed on the Pi and not needed for timing
import numpy as np
from picamera2 import Picamera2
from picamera2.devices import IMX500
net, fps, secs = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
t0 = time.time(); imx = IMX500(net); cam = Picamera2(imx.camera_num)
cam.start(cam.create_video_configuration(main={"size": (1280, 960), "format": "YUV420"}, controls={"FrameRate": fps}, buffer_count=8))
while imx.get_outputs(cam.capture_metadata()) is None:
    if time.time() - t0 > 240: print("no result in 240 s"); sys.exit()
load = time.time() - t0; n = r = 0; dnn, dsp, gaps, ts = [], [], [], []; last = None; t = time.time()
while time.time() - t < secs:
    m = cam.capture_metadata(); n += 1
    if imx.get_outputs(m) is not None:
        r += 1; k = imx.get_kpi_info(m); s = m["SensorTimestamp"] / 1e6
        if k: dnn.append(k[0]); dsp.append(k[1])
        if last: gaps.append(s - last)
        last = s
el = time.time() - t
f = lambda v: f"{np.median(v):.1f} (5-95%: {np.percentile(v,5):.1f}-{np.percentile(v,95):.1f})" if len(v) else "-"
print(f"{net.split('/')[-2] if net.endswith('network.rpk') else net.split('/')[-1]} at {fps:g} fps: frames {n/el:.1f}/s, results {r/el:.1f}/s, between results {f(gaps)} ms, network {f(dnn)} ms, after-work on the chip {f(dsp)} ms, first result after {load:.0f} s")
