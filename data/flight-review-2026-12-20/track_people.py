"""Every person in a clean flight video, each with a track id (YOLO11n at 1280, ByteTrack), for the second person of the rebuilt follows (S46).
python -I data/flight-review-2026-12-20/track_people.py FOLDER VIDEO OUT    (from the repo root) writes FOLDER/OUT.npz: pts; per picture up to 6
people, rows of id, x1, y1, x2, y2, confidence (NaN where fewer). Private, beside the video."""
import subprocess, sys, cv2, numpy as np
from ultralytics import YOLO
D, f, out = sys.argv[1], sys.argv[1] + sys.argv[2], sys.argv[3]
pts = [float(x.strip().strip(",")) for x in subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "packet=pts_time", "-of", "csv=p=0", f], capture_output=True, text=True).stdout.split() if x.strip().strip(",")]
m = YOLO("sources/downloads/yolo/yolo11n.pt"); c = cv2.VideoCapture(f); P = []
while True:
    ok, im = c.read()
    if not ok:
        break
    r = m.track(im, imgsz=1280, conf=.25, classes=[0], persist=True, tracker="bytetrack.yaml", verbose=False)[0].boxes
    rows = np.full((6, 6), np.nan)
    if len(r):
        ids = r.id.cpu().numpy() if r.id is not None else np.full(len(r), -1.0)
        a = np.c_[ids, r.xyxy.cpu().numpy(), r.conf.cpu().numpy()]; a = a[np.argsort(-(a[:, 3] - a[:, 1]) * (a[:, 4] - a[:, 2]))][:6]; rows[:len(a)] = a
    P.append(rows)
P = np.array(P); np.savez(D + out + ".npz", pts=np.array(sorted(pts)), people=P)
print(out, len(P), "pictures; two or more people in", int((np.isfinite(P[:, 1, 0])).sum()), "; ids", len(set(P[:, :, 0][np.isfinite(P[:, :, 0])].astype(int).tolist())))
