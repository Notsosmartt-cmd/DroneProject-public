"""Count what a training set holds before it is trained (wiki plan page data-version-process, rule 8). Exit 1 when a mark is missed.

    python -I tools/audit/mix_check.py RECIPE.json [RECIPE.json ...]      a recipe's training stills, its drop rules and shares applied
    python -I tools/audit/mix_check.py --batch POOL BATCH SPLIT           one batch, e.g. v3.6.2 modtest test

Plain: the wearer upright, nothing worn, front or side, nothing in front, nobody placed beside. Marks for a recipe: at least 385
plain target crops (none of version 3.2's lost) and at least half of all target crops plain. For a batch: nothing fails, it is a count.
"""
import csv
import json
import sys
import zlib
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SR = REPO / "sim" / "shirt_render"
sys.path.insert(0, str(SR))
from pools import rule_matches  # noqa: E402

POOLS = json.loads((SR / "data_pools.json").read_text(encoding="utf-8"))["pools"]


def rows(pool, batch, split):
    f = SR / POOLS[pool]["path"] / "batches" / batch / "crops" / "index.csv"
    root = f.parent
    out = [{**r, "pool": pool} for r in csv.DictReader(open(f, encoding="utf-8")) if r["split"] == split and r["label"] and r["file"]]
    gone = [r["file"] for r in out if not (root / split / r["label"] / r["file"]).exists()]        # counted from the files, not the index alone
    if gone:
        sys.exit(f"{pool}/{batch}: {len(gone)} crops of the index are not on disk, e.g. {gone[0]}")
    return out


def view(r):
    h = abs(float(r["heading_to_camera_deg"] or 0))
    return "front" if h < 60 else "side" if h < 120 else "back"


def plain(r):
    return (r.get("state") or "walk") in ("walk", "turn", "stand") and not r.get("worn") and view(r) != "back" and r.get("covered", "0") != "1" and r.get("beside") != "yes"


def report(name, R):
    T = [r for r in R if r["label"] == "target"]
    n, p = max(1, len(T)), sum(map(plain, T))
    band = lambda r: "under 4 m" if float(r["distance_m"]) < 4 else "4-7" if float(r["distance_m"]) < 7 else "7-11" if float(r["distance_m"]) < 11 else "over 11"  # noqa: E731
    pct = lambda c, m: ", ".join(f"{k} {v} ({100 * v / m:.0f}%)" for k, v in sorted(c.items()))  # noqa: E731
    print(f"{name}\n  stills {len({(r['pool'], r['scene'], r['still']) for r in R})}; crops {dict(Counter(r['label'] for r in R))}")
    print(f"  target crops: plain {p} ({100 * p / n:.0f}%); views {pct(Counter(map(view, T)), n)}; distance {pct(Counter(map(band, T)), n)}")
    if any(r.get("job") for r in T):
        J = sorted({r["job"] for r in R if r.get("job")})
        print("  by job, target crops (and what they show):")
        upright = lambda r: plain({**r, "heading_to_camera_deg": 0})  # noqa: E731   (version 3.7: plain from any side)
        shows = {"core": plain, "plain": upright, "follow": lambda r: view(r) == "back" and float(r["distance_m"]) < 4.5, "close": lambda r: float(r["distance_m"]) < 4.5, "back": lambda r: view(r) == "back", "beside": lambda r: r.get("beside") == "yes",
                 "cover": lambda r: r.get("covered") == "1", "pose": lambda r: r["state"] not in ("walk", "turn", "stand") or bool(r["worn"])}
        for j in J:
            X = [r for r in T if r.get("job") == j]
            print(f"     {j:7s} {len(X):4d}   shows it {sum(map(shows[j], X)):4d}   stills {len({(r['scene'], r['still']) for r in R if r.get('job') == j})}")
    return p, len(T)


def recipe_rows(path):
    d, out = json.loads(Path(path).read_text(encoding="utf-8")), []
    for s in d["train"]:
        for b in s["batches"]:
            for r in rows(s["pool"], b, s["split"]):
                if s.get("share") is not None and zlib.crc32(f"{b}/{r['scene']}/{r['still']}".encode()) % 1000 >= s["share"] * 1000:
                    continue
                for q in d.get("relabel", []):
                    if q["pool"] == s["pool"] and q["from"] == r["label"] and "train" in q.get("roles", ("train",)) and rule_matches(r, q["where"]):
                        r["label"] = q["to"]
                        break
                if r["label"] != "drop":
                    out.append(r)
    return d["name"], out


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "--batch":
        report(f"{a[1]} {a[2]} {a[3]}", rows(a[1], a[2], a[3]))
        return
    bad = 0
    for f in a:
        name, R = recipe_rows(f)
        p, n = report(name, R)
        miss = ([f"plain {p}, at least 385 wanted"] if p < 385 else []) + ([f"plain {100 * p / max(1, n):.0f}% of the target crops, at least 50% wanted"] if p < 0.5 * n else [])
        print("  MISSED: " + "; ".join(miss) if miss else "  marks met")
        bad += bool(miss)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
