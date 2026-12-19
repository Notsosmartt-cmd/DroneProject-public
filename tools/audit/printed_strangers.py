"""Two strangers in dark tops with a white print (mall, clip 2647), answered by each shirt model in the node's logs, and what the node's answer
was while the lock sat on a stranger (finding 243, point 7; problem C30).   python -I tools/audit/printed_strangers.py
The real clips are a reference only: nothing is picked or tuned on them. Who they are was looked at by eye: a sweater with a graphic across
the chest (seconds 25 to 33) and a hoodie with a print on the back (70 to 77), the track run v37_s1 or v37_s2 had locked there."""
import csv
import glob
from pathlib import Path

RL = Path(__file__).resolve().parents[2] / "sources/downloads/real_lock/models"
WHO = {"sweater": range(25, 34), "hoodie": range(70, 78)}


def rows(name, clip="IMG_2647"):
    out = {}
    for r in csv.DictReader(open(glob.glob(str(RL / name / "x" / clip / "*_vision.csv"))[0], newline="")):
        if int(r["seq"]) % 10 == 0 and r.get("tracks"):
            out[int(r["seq"]) // 10] = (r["locked_id"], {t.split(":")[0]: t.split(":") for t in r["tracks"].split("|")})
    return out


ref = [rows("v37_s1_notorso"), rows("v37_s2_notorso")]
spot = {}
for who, secs in WHO.items():
    for s in secs:
        for d in ref:
            i, t = d.get(s, ("", {}))
            if i in t and t[i][5] == "1" and float(t[i][4]) < 100:
                spot[who, s] = [float(v) for v in t[i][1:5]]
                break
print("a second each:", {w: [s for a, s in spot if a == w] for w in WHO})
for n in ["now_notorso", "v32_s2", "v32_s3", "v32_s4", "v32_s5"] + [f"v37_s{i}_notorso" for i in range(1, 6)]:
    d, line = rows(n), []
    for w in WHO:
        p = []
        for (a, s), (x, y, _, h) in spot.items():
            if a == w:
                near = [t for t in d.get(s, ("", {}))[1].values() if t[5] == "1" and abs(float(t[1]) - x) < .2 * h and abs(float(t[2]) - y) < .2 * h]
                if near:
                    p.append(float(min(near, key=lambda t: abs(float(t[1]) - x))[7]))
        line.append(f"{w}: target on {sum(v > .5 for v in p)} of {len(p)}")
    print(f"  {n:15s} " + " | ".join(line))
