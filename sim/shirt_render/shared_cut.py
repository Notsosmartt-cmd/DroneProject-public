"""Cut the strangers' crops that hold a piece of the wearer and were left out by the shared-crop rule, into a batch of their own.

    python -I sim/shirt_render/shared_cut.py BATCH_DIR [--detector sources/downloads/yolo/yolo11n.pt]       e.g. .../v3.7_.../batches/first

Row 3 of the next data version (wiki: plan/data-version-next). Nothing is rendered: the rows of BATCH_DIR/crops/index.csv with reason
"shared crop", not the target, target_share over 0, split train, are looked up in the saved stills, found again by the same detector and
labelled by the version's own label rule (prepare_v3.label_of). They go to <pool>/batches/shared1/crops/train/<label>, with an index.csv
whose column wearer_part says whether the stranger fills more of the box than the wearer ("less") or not ("more"). BATCH_DIR is only read.
People are found in the same groups of 16 stills as the first cut: a group of mixed shapes is padded to a square, a still alone is not, and
the boxes differ. The new measures must match the old index (same box, same shares), or the cut stops with nothing written."""
import csv
import json
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cv2  # noqa: E402
from effects import square  # noqa: E402
from prepare_v3 import POOL, decode, iou, label_of, measures, others, readable  # noqa: E402

REPO = Path(__file__).resolve().parents[2]


def main():
    argv = sys.argv[1:]
    weights = REPO / "sources/downloads/yolo/yolo11n.pt"
    if "--detector" in argv:
        i = argv.index("--detector")
        weights = Path(argv[i + 1])
        del argv[i:i + 2]
    batch = Path(argv[0]).resolve()
    rule = json.loads((batch.parent.parent / "pool.json").read_text())["label_rule"]
    dest = batch.parent / "shared1"
    if dest.exists():
        sys.exit(f"{dest} is there already")
    want = defaultdict(list)
    for r in csv.DictReader(open(batch / "crops" / "index.csv", encoding="utf-8")):
        if r["reason"] == "shared crop" and r["target"] == "False" and float(r["target_share"] or 0) > 0 and r["split"] == "train":
            want[r["scene"], r["still"]].append(r)
    from ultralytics import YOLO
    det = YOLO(str(weights))
    ex = batch / "excluded_stills.json"
    skip = json.loads(ex.read_text())["stills"] if ex.exists() else {}
    metas, groups, rows, off, pictures = {}, {}, [], [], []
    for (scene, still), rs in sorted(want.items()):
        folder = batch / "frames" / scene
        if scene not in metas:
            metas[scene] = [m for m in json.loads((folder / "meta.json").read_text())["images"] if m["file"] not in skip.get(scene, [])]
        k = next(k for k, m in enumerate(metas[scene]) if m["file"] == still)
        g = k // 16 * 16
        if (scene, g) not in groups:
            groups.clear()
            fr = list(POOL.map(lambda m: cv2.imread(str(folder / f"{m['file']}.png")), metas[scene][g:g + 16]))
            groups[scene, g] = fr, det.predict(fr, imgsz=1280, conf=0.25, classes=[0], verbose=False)
        m, frame, found = metas[scene][k], groups[scene, g][0][k - g], groups[scene, g][1][k - g]
        ids, area, printed = decode(folder / f"id_{still[6:]}.png")
        boxes = found.boxes.xyxy.cpu().numpy()
        people = [p for p in m["people"] if p.get("pixels", 0) > 0]
        used, match = set(), {}
        for v, d, j in sorted(((iou(boxes[d], p["box_visible"]), d, j) for d in range(len(boxes)) for j, p in enumerate(people)), reverse=True):
            if v >= 0.5 and d not in used and j not in match:
                used.add(d)
                match[j] = d
        code = next(q["code"] for q in m["people"] if q["target"])
        for r in rs:
            j = next(j for j, p in enumerate(people) if p["body"] == r["body"])
            if j not in match:
                off.append((scene, still, r["body"], "not found again"))
                continue
            p, box = people[j], boxes[match[j]]
            mm = {**measures(box, p["code"], ids, area, printed), **others(box, p["code"], ids, code)}
            if abs(mm["side_px"] - float(r["side_px"])) > 3 or any(abs(mm[k] - float(r[k])) > 0.02 for k in ("own_share", "target_share", "top_other_share")):
                off.append((scene, still, r["body"], "another box"))
                continue
            mc = {**mm, "transmittance": p.get("transmittance", 1.0), "blur_px": float(r["blur_px"] or 0), "contrast_loss": float(r["contrast_loss"] or 0),
                  "heading_deg": p["heading_to_camera_deg"]}
            cls = label_of(mc, False, rule, p["role"])
            part = "less" if mm["own_share"] > mm["target_share"] else "more"
            new = {**r, **mm, "wearer_part": part, "readable_128": round(readable(mc, rule), 1), "reason": ""}
            if cls == "band":
                rows.append({**new, "file": "", "label": "", "reason": "print band (kept out of training)"})
                continue
            name = f"{scene}__{still}__{p['body']}.jpg"
            out = dest / "crops" / "train" / cls / name
            x0, y0, x1, y1 = box.astype(int)
            pictures.append((out, square(frame[max(0, y0):y1, max(0, x0):x1])))
            rows.append({**new, "file": name, "label": cls})
    n = sum(len(v) for v in want.values())
    print(batch.parent.parent.name, "wanted", n, "cut", sum(bool(r["file"]) for r in rows), "in the print band", sum(not r["file"] for r in rows), "off", off)
    if len(off) > 0.05 * n:
        sys.exit("more than 5% were not found again as they were: not the same cut")
    for out, im in pictures:
        out.parent.mkdir(parents=True, exist_ok=True)
        cv2.imwrite(str(out), im, [cv2.IMWRITE_JPEG_QUALITY, 95])
    counts = Counter(f"{r['label'] or 'band'}, wearer {r['wearer_part']}" for r in rows)
    print(dict(counts))
    keys = sorted({k for r in rows for k in r})
    with open(dest / "crops" / "index.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, keys)
        w.writeheader()
        w.writerows(rows)
    (dest / "batch.json").write_text(json.dumps({"made": datetime.now().isoformat(timespec="seconds"), "by": "shared_cut.py", "from": batch.name,
        "what": "strangers' crops holding a piece of the wearer, left out of the first cut by the shared-crop rule; no new render", "counts": counts,
        "not cut again": off}, indent=1))


main()
