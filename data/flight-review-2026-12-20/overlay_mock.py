"""A mock-up of a new overlay for the flight video, drawn on the clean video from what the Pi recorded at that moment. Nothing on the drone; OpenCV only, as the Pi has it.
    python overlay_mock.py FROM_S TO_S OUT [STILL_S ...]     seconds of the video of flight 41 (FLIGHT=40: the first follow)"""
import csv, math, os, subprocess, sys
import cv2, numpy as np
fl = os.environ.get("FLIGHT", "41"); B = "G:/DroneProject/sim/flights/real/"
D, run, vid, off, fol = {"41": (B + "field_2026-12-20_pole/", "run_20261219_213742", "002_20261219_213856", 80.15, 95.34), "40": (B + "field_2026-12-20_follow/", "run_20261219_211732", "001_20261219_211815", 46.84, 62.85)}[fl]
R = list(csv.DictReader(open(D + run + ".csv"))); V = list(csv.DictReader(open(D + run + "_vision.csv"))); g = lambda r, k: float(r[k]) if r.get(k) not in ("", None, "nan") else math.nan
rt = np.array([g(r, "t_s") for r in R]); vt = np.array([g(v, "rx_s") for v in V]); done = np.array([g(v, "done_s") for v in V]); p = np.load(D + "path.npz"); spd = np.hypot(p["vn"], p["ve"])
try:
    from pyulog import ULog
except ImportError:
    ULog = None
bat = np.load(D + "battery.npz") if os.path.exists(D + "battery.npz") else None
# The owner, 2026-12-20: the first design (strips, scale, corners) was too much; the look of the drone's own video stays (flight_recorder.cpp: 480 x 640, the same box, letters and corner),
# only the words become useful numbers.
W, H = 480, 640; K = W / 960; GREEN, RED, AMBER, WHITE = (60, 220, 60), (60, 60, 230), (40, 210, 230), (255, 255, 255)
def text(im, s, x, y, c):
    cv2.putText(im, s, (x, y), cv2.FONT_HERSHEY_SIMPLEX, .45, (0, 0, 0), 3); cv2.putText(im, s, (x, y), cv2.FONT_HERSHEY_SIMPLEX, .45, c, 1)
def draw(im, t):
    r = R[int(np.argmin(np.abs(rt - t)))]; v = V[int(np.argmin(np.abs(vt - t)))]; k = np.flatnonzero((vt > t - 1) & (vt <= t)); fps = len(k); lat = 1000 * np.nanmedian(done[k] - vt[k]) if len(k) else 0
    st = r["state"]; seen = v["locked_seen"] == "1"; rng = g(r, "follow_range_m"); rng = rng if rng == rng else g(r, "range_m")
    for tr in filter(None, v["tracks"].split("|")):
        f = tr.split(":"); mine = f[0] == v["locked_id"]
        if f[5] != "1": continue
        cx, cy, w, h = [float(x) * K for x in f[1:5]]; a, b, c, d = int(cx - w / 2), int(cy - h / 2), int(cx + w / 2), int(cy + h / 2); pr = float(f[7]) if len(f) > 9 and f[7] else None
        cv2.rectangle(im, (a, b), (c, d), GREEN if mine else RED, 3 if mine else 1)
        if mine: text(im, "YOU" + (" %d%%" % round(100 * pr) if pr is not None else ""), max(2, a), max(14, b - 5), GREEN)
    on = st in ("tracking", "lost", "holding")
    if seen: line, col = "IN SIGHT" + ("  %.1f m" % rng if rng == rng else ""), GREEN
    elif on:
        j = int(np.argmin(np.abs(rt - t)))
        while j > 0 and R[j]["state"] in ("lost", "holding"): j -= 1
        line, col = "SEARCHING  %d s" % round(t - rt[j]), AMBER
    else: line, col = "NOT IN SIGHT", RED
    people = sum(1 for tr in filter(None, v["tracks"].split("|")) if tr.split(":")[5] == "1")     # the boxes drawn, as the drone counts them (P11)
    text(im, line + "   %d %s" % (people, "person" if people == 1 else "people"), 6, H - 28, col)
    text(im, "%s  %.1f m up  %.1f m/s  %d fps  %.0f ms  %.1f V" % ("FOLLOW" if on else "HOVER", g(r, "alt_seen_m"), np.interp(t, p["t"], spd), fps, lat, np.interp(t, bat["t"], bat["v"])), 6, H - 10, WHITE)
    return im
if __name__ == "__main__":
    a, b, out = float(sys.argv[1]), float(sys.argv[2]), sys.argv[3]; stills = [float(x) for x in sys.argv[4:]]; z = np.load(D + "video_measured.npz")["pts"]; ts = z - z[0]; cap = cv2.VideoCapture(D + vid + "/clear.ts"); cv2.setNumThreads(2)
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "%dx%d" % (W, H), "-r", "14", "-i", "-", "-c:v", "libx264", "-threads", "2", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE); i = -1; n = 0; tk = []
    while True:
        if not cap.grab(): break
        i += 1
        if i >= len(ts) or ts[i] > b: break
        if ts[i] < a: continue
        im = cv2.resize(cap.retrieve()[1], (W, H), interpolation=cv2.INTER_AREA); c0 = cv2.getTickCount(); draw(im, ts[i] + off); tk.append((cv2.getTickCount() - c0) / cv2.getTickFrequency() * 1000); ff.stdin.write(im.tobytes()); n += 1
        for s in stills:
            if abs(ts[i] - s) < .036: cv2.imwrite(out[:-4] + "_%05.1f.jpg" % s, im, [cv2.IMWRITE_JPEG_QUALITY, 92])
    ff.stdin.close(); ff.wait(); print(out, n, "pictures; drawing took %.1f ms each in the middle here (with the logs looked up)" % np.median(tk))
