"""The second pass against the first, and the pool real_drone_2026-12-19_20 written out (test only, private).   python -I tools/audit/drone_pool.py
Reads work/boxes.csv, work/pass1.csv (by eye, RULES.md), work/pass2.csv; writes labels.csv, crops/test/<label>/ and crops/index.csv as the pool
real_2026-12-12 has them. `held` and `no_person` stay in labels.csv only."""
import csv
import shutil
from collections import Counter
from pathlib import Path

D = Path(__file__).resolve().parents[2] / "sources/downloads/real_drone_2026-12-19_20"
read = lambda p: list(csv.DictReader(open(D / p, encoding="utf-8")))  # noqa: E731
box, one, two = read("work/boxes.csv"), {r["id"]: r for r in read("work/pass1.csv")}, read("work/pass2.csv")
for k in ("label", "view"):
    print(f"second pass, {k}: {sum(r[k] == one[r['id']][k] for r in two)} of {len(two)} the same;", dict(Counter(f"{one[r['id']][k]} then {r[k]}" for r in two if r[k] != one[r["id"]][k])))
if (D / "crops").exists():
    shutil.rmtree(D / "crops")
rows = []
for b in box:
    r = {**b, **{k: one[b["id"]][k] for k in ("label", "who", "view", "pose", "heart", "part")}}
    r["light"] = {"bench": "indoors", "follow": "daylight", "pole": "daylight"}.get(b["clip"], "night" if b["clip"] in ("flew5", "flew6", "nolift") else "dusk")
    rows.append(r)
with open(D / "labels.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(rows[0]))
    w.writeheader()
    w.writerows(rows)
kept = [r for r in rows if r["label"] in ("target", "not_target", "cant_tell")]
for r in kept:
    (D / "crops/test" / r["label"]).mkdir(parents=True, exist_ok=True)
    shutil.copy2(D / "work/crops" / f"{r['id']}.jpg", D / "crops/test" / r["label"] / f"{r['id']}.jpg")
with open(D / "crops/index.csv", "w", newline="", encoding="utf-8") as f:
    cols = ["file", "split", "label", "who", "overlap", "edge", "height", "video", "second", "light", "view", "pose", "heart", "part"]
    w = csv.DictWriter(f, cols)
    w.writeheader()
    w.writerows({**{k: r.get(k, "") for k in cols}, "file": f"{r['id']}.jpg", "split": "test", "video": r["clip"], "second": r["t_s"]} for r in kept)
print(len(rows), "labelled,", len(kept), "in the pool:", dict(Counter((r["who"], r["label"]) for r in kept)))
print("the wearer, light and view:", dict(Counter((r["light"], r["view"]) for r in kept if r["who"] == "wearer")))
