"""Flight videos under names that say when and what (the Pi's clock is wrong away from the network, so its folder names are off by minutes).

    python tools/name_flight_videos.py          makes what is missing, checks picture counts, writes the list
Reads data/flight_videos.csv: start (true local time), what, the folder the Pi gave it, the flight log. Writes sim/flights/real/videos/START_what_clear.mp4
and _detect.mp4 (the same pictures, not encoded again; private, not in git) and fills in length, pictures, size and the original's SHA-256.
"""
import csv
import hashlib
import os
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIST, REAL = ROOT / "data/flight_videos.csv", ROOT / "sim/flights/real"


def probe(p):
    o = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v", "-show_entries", "stream=nb_read_packets:format=duration", "-of", "default=nw=1:nk=1", str(p)], capture_output=True, text=True).stdout.split()
    return int(o[0]), float(o[-1])


rows = list(csv.DictReader(open(LIST, encoding="utf-8")))
(REAL / "videos").mkdir(exist_ok=True)
for r in rows:
    src = REAL / r["original"]
    out = REAL / "videos" / f"{r['start'].replace(' ', '_').replace(':', '-')}_{r['what']}_{src.stem}.mp4"
    t = time.mktime(time.strptime(r["start"], "%Y-%m-%d %H:%M:%S"))
    if not out.exists():
        utc = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t))
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(src), "-c", "copy", "-movflags", "+faststart", "-metadata", f"creation_time={utc}", "-metadata", f"title={r['start']} {r['what']}", str(out)], check=True)
        os.utime(out, (t, t))
    n, s = probe(src)
    m, _ = probe(out)
    assert n == m, f"{out.name}: {m} pictures, the original has {n}"
    r.update(named="videos/" + out.name, seconds=f"{s:.0f}", pictures=n, megabytes=f"{src.stat().st_size / 1e6:.1f}", sha256_original=hashlib.sha256(src.read_bytes()).hexdigest())
with open(LIST, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["start", "what", "view", "original", "log", "named", "seconds", "pictures", "megabytes", "sha256_original"])
    w.writeheader()
    w.writerows(rows)
print(len(rows), "videos, picture counts equal")
