"""Audit check (2026-12-08): splits of version 3.1 batch a and of the cls_v3.1_a training view. Read-only.

    python -I tools/audit/data_splits.py

Prints people rows by scene and sky per split, and counts that must be zero: train or val rows from a test-only scene
or a held-out sky, stills in more than one split, crops missing on disk, crops with identical content in two splits,
and training-view files that come from the test split. Findings: wiki synthesis/drone-audit-2026-12-08.
"""
import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

root = Path(__file__).resolve().parents[2] / "sim" / "shirt_render"
batch = root / "synthetic_data" / "v3.1_2026-12-04_fixed_weather" / "batches" / "a"
TEST_SCENES = {"summer_garden", "winter_forest", "desert_highway"}
HELD = {"rural_asphalt_road", "autumn_park", "tiergarten", "misty_farm_road", "golf_course_sunrise"}

rows = list(csv.DictReader(open(batch / "crops" / "index.csv")))
print("index rows", len(rows))

print("\n== scene x split (people rows) ==")
c = Counter((r["scene"], r["split"]) for r in rows)
for k in sorted(c):
    print(f"  {k[0]:16s} {k[1]:6s} {c[k]}")

print("\n== sky x split (people rows) ==")
c = Counter((r["sky"], r["split"]) for r in rows)
for k in sorted(c):
    print(f"  {k[0]:40s} {k[1]:6s} {c[k]} {'HELD' if k[0] in HELD else ''}")

bad = [r for r in rows if r["split"] in ("train", "val") and (r["scene"] in TEST_SCENES or r["sky"] in HELD)]
print("\ntrain/val rows in a test scene or held-out sky:", len(bad))
odd = [r for r in rows if r["split"] == "test" and r["scene"] not in TEST_SCENES and r["sky"] not in HELD]
print("test rows that are neither a test scene nor a held-out sky:", len(odd))
t = [r for r in rows if r["split"] == "test"]
print("test rows: test scene", sum(r["scene"] in TEST_SCENES for r in t), "of", len(t),
      "| held-out sky", sum(r["sky"] in HELD for r in t), "| both", sum(r["scene"] in TEST_SCENES and r["sky"] in HELD for r in t))

# one still -> one split
by_still = defaultdict(set)
for r in rows:
    by_still[(r["scene"], r["still"])].add(r["split"])
print("stills in more than one split:", sum(len(v) > 1 for v in by_still.values()), "of", len(by_still))
st = Counter(next(iter(v)) for v in by_still.values())
print("stills with people rows by split:", dict(st))

# val = every tenth still?
val_idx = sorted(int(s[1].split("_")[1]) for s, v in by_still.items() if "val" in v)
print("val still numbers mod 10:", Counter(i % 10 for i in val_idx))

print("\n== labelled crops by split and label ==")
kept = [r for r in rows if r["file"]]
c = Counter((r["split"], r["label"]) for r in kept)
for k in sorted(c):
    print(f"  {k[0]:6s} {k[1]:11s} {c[k]}")

print("\n== target-role people by split: label / view ==")
def view(h):
    a = abs(float(h))
    return "front" if a < 60 else ("side" if a < 120 else "back")
for s in ("train", "val", "test"):
    tr = [r for r in kept if r["split"] == s and r["target"] == "True"]
    c = Counter((view(r["heading_to_camera_deg"]), r["label"]) for r in tr)
    print(" ", s, len(tr), dict(sorted(c.items())))

print("\n== bodies wearing the target, by split ==")
for s in ("train", "val", "test"):
    print(" ", s, dict(sorted(Counter(r["body"] for r in kept if r["split"] == s and r["target"] == "True").items())))

print("\n== test targets (label target) by weather / scene ==")
tt = [r for r in kept if r["split"] == "test" and r["label"] == "target"]
print("  weather", dict(Counter(r["weather"] for r in tt)))
print("  scene  ", dict(Counter(r["scene"] for r in tt)))
print("  stills ", len({(r['scene'], r['still']) for r in tt}))
tn = [r for r in kept if r["split"] == "test" and r["label"] == "not_target"]
print("  not_target by role", dict(Counter(r["role"] for r in tn)))
print("  not_target stills", len({(r['scene'], r['still']) for r in tn}))

print("\n== train targets by distance / side px / weather ==")
tr = [r for r in kept if r["split"] == "train" and r["label"] == "target"]
d = [float(r["distance_m"]) for r in tr]
print("  distance m: min %.1f median %.1f max %.1f" % (min(d), sorted(d)[len(d) // 2], max(d)))
sp = [int(r["side_px"]) for r in tr]
print("  crop side px: min %d median %d max %d ; under 64: %d ; under 96: %d" % (min(sp), sorted(sp)[len(sp) // 2], max(sp), sum(x < 64 for x in sp), sum(x < 96 for x in sp)))
ch = [float(r["camera_height_m"]) for r in tr]
print("  camera height m: min %.1f median %.1f max %.1f" % (min(ch), sorted(ch)[len(ch) // 2], max(ch)))
print("  weather", dict(Counter(r["weather"] for r in tr)))

# files on disk vs index
disk = Counter()
missing = 0
for r in kept:
    p = batch / "crops" / r["split"] / r["label"] / r["file"]
    if not p.exists():
        missing += 1
for s in ("train", "val", "test"):
    for cls in ("target", "not_target", "cant_tell"):
        disk[(s, cls)] = len(list((batch / "crops" / s / cls).glob("*.jpg")))
print("\nindex crops missing on disk:", missing, "| disk counts:", dict(disk))

# exact duplicate crops across splits
h = defaultdict(set)
for s in ("train", "val", "test"):
    for cls in ("target", "not_target", "cant_tell"):
        for f in (batch / "crops" / s / cls).glob("*.jpg"):
            h[hashlib.md5(f.read_bytes()).hexdigest()].add((s, cls))
cross = [v for v in h.values() if len({s for s, _ in v}) > 1]
print("exact-duplicate crop content across splits:", len(cross), "| across labels:", sum(len({c for _, c in v}) > 1 for v in h.values()))

# the training view
vj = json.loads((root / "runs" / "cls_v3.1_a" / "view.json").read_text())
print("\n== runs/cls_v3.1_a/view.json counts ==", json.dumps(vj["counts"]))
tc = root / "runs" / "cls_v3.1_a" / "train_counts.json"
print("train_counts.json:", tc.read_text().replace("\n", " "))
view_dir = root / "runs" / "cls_v3.1_a" / "view"
if view_dir.exists():
    names = defaultdict(set)
    for role in ("train", "val", "test"):
        for f in (view_dir / role).rglob("*.jpg"):
            n = f.name
            while n.startswith("dup"):
                n = n.split("_", 1)[1]
            names[n].add(role)
    print("view files in more than one role:", sum(len(v) > 1 for v in names.values()), "of", len(names))
    idx = {f"v3.1__a__{r['file']}": r for r in kept}
    leak = 0
    unknown = 0
    for n, roles in names.items():
        r = idx.get(n)
        if not r:
            unknown += 1
            continue
        if roles & {"train", "val"} and (r["scene"] in TEST_SCENES or r["sky"] in HELD or r["split"] == "test"):
            leak += 1
    print("view train/val files from test scenes, held-out skies or the test split:", leak, "| view files not in the index:", unknown)
