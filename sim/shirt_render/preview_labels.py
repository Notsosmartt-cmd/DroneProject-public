"""Draw the labels on every still of a version 3 batch and write a browsable gallery (for looking, not for training).

    python preview_labels.py BATCH_DIR [OUT_DIR]        default OUT_DIR: BATCH_DIR/preview

Reads BATCH_DIR/det/<split>/labels/<scene>__<still>.txt (written by prepare_v3.py: every visible person, class and visible
box) and the frames. Each still is saved at 1280 px wide with boxes: green = target, red = not target, yellow = can't tell.
Writes OUT_DIR/<scene>/<still>.jpg, one page per scene (OUT_DIR/<scene>.html) and OUT_DIR/index.html with counts, plus a
crops page per label (OUT_DIR/crops_<label>.html, from BATCH_DIR/crops). Open index.html in a browser.
"""
import csv
import html
import sys
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import cv2

CLASSES = ["cant_tell", "not_target", "target"]
COLOUR = {"target": (60, 200, 60), "not_target": (60, 60, 230), "cant_tell": (0, 210, 240)}
NAMES = {"target": "target", "not_target": "not target", "cant_tell": "can't tell"}


def draw(task):
    frame_path, label_path, out_path = task
    im = cv2.imread(str(frame_path))
    h, w = im.shape[:2]
    counts = Counter()
    for line in label_path.read_text().split("\n"):
        if not line.strip():
            continue
        c, x, y, bw, bh = line.split()
        cls = CLASSES[int(c)]
        counts[cls] += 1
        x0, y0 = int((float(x) - float(bw) / 2) * w), int((float(y) - float(bh) / 2) * h)
        x1, y1 = int((float(x) + float(bw) / 2) * w), int((float(y) + float(bh) / 2) * h)
        cv2.rectangle(im, (x0, y0), (x1, y1), COLOUR[cls], 2)
        cv2.putText(im, NAMES[cls], (x0, max(14, y0 - 5)), cv2.FONT_HERSHEY_SIMPLEX, 0.55, COLOUR[cls], 2)
    scale = 1280 / w
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out_path), cv2.resize(im, (1280, int(h * scale)), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 88])
    return counts


def page(title, body):
    return (f"<!doctype html><meta charset='utf-8'><title>{html.escape(title)}</title><style>body{{font:14px sans-serif;margin:16px;"
            f"background:#111;color:#ddd}}a{{color:#9cf}}.g{{display:flex;flex-wrap:wrap;gap:6px}}.g figure{{margin:0;width:420px}}"
            f".g img{{width:420px}}.c img{{width:128px;height:128px}}figcaption{{font-size:12px}}</style><h1>{html.escape(title)}</h1>{body}")


def main():
    batch = Path(sys.argv[1]).resolve()
    out = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else batch / "preview"
    tasks, by_scene = [], defaultdict(list)
    for label_path in sorted(batch.glob("det/*/labels/*.txt")):
        split = label_path.parent.parent.name
        scene, still = label_path.stem.split("__")
        frame = batch / "frames" / scene / f"{still}.png"
        if frame.exists():
            tasks.append((frame, label_path, out / scene / f"{still}.jpg"))
            by_scene[scene].append((still, split))
    with ThreadPoolExecutor(16) as pool:
        counts = list(pool.map(draw, tasks))
    per_still = {(t[2].parent.name, t[2].stem): c for t, c in zip(tasks, counts)}
    rows = []
    for scene, stills in sorted(by_scene.items()):
        figs = []
        total = Counter()
        for still, split in sorted(stills):
            c = per_still[(scene, still)]
            total += c
            cap = f"{still} ({split}): " + ", ".join(f"{n} {NAMES[k]}" for k, n in sorted(c.items()))
            figs.append(f"<figure><a href='{scene}/{still}.jpg'><img loading='lazy' src='{scene}/{still}.jpg'></a>"
                        f"<figcaption>{html.escape(cap)}</figcaption></figure>")
        (out / f"{scene}.html").write_text(page(scene, "<p><a href='index.html'>all scenes</a> · green target, red not target, "
                                                "yellow can't tell</p><div class='g'>" + "".join(figs) + "</div>"), encoding="utf-8")
        rows.append(f"<tr><td><a href='{scene}.html'>{scene}</a></td><td>{len(stills)}</td>"
                    + "".join(f"<td>{total[k]}</td>" for k in ("target", "not_target", "cant_tell")) + "</tr>")
    crop_links = []
    index_csv = batch / "crops" / "index.csv"
    if index_csv.exists():
        crops = defaultdict(list)
        for r in csv.DictReader(open(index_csv)):
            if r["file"]:
                crops[r["label"]].append(r)
        for label, items in sorted(crops.items()):
            cells = "".join(f"<figure><img loading='lazy' src='{(batch / 'crops' / r['split'] / label / r['file']).as_uri()}' "
                            f"title='{html.escape(r['file'])}'><figcaption>{html.escape(r['role'])}, {r['split']}</figcaption></figure>"
                            for r in items)
            (out / f"crops_{label}.html").write_text(page(f"crops: {NAMES.get(label, label)} ({len(items)})",
                                                          "<p><a href='index.html'>back</a></p><div class='g c'>" + cells + "</div>"),
                                                     encoding="utf-8")
            crop_links.append(f"<li><a href='crops_{label}.html'>{NAMES.get(label, label)}</a>: {len(items)} crops</li>")
    body = ("<p>Every still with each person's visible box and label (green target, red not target, yellow can't tell). Labels come "
            "from the identification pass and the rule in pool.json, not from the eye.</p><table border=1 cellpadding=4><tr><th>scene"
            "</th><th>stills</th><th>target</th><th>not target</th><th>can't tell</th></tr>" + "".join(rows) + "</table>"
            "<h2>Crops the classifier sees</h2><ul>" + "".join(crop_links) + "</ul>")
    (out / "index.html").write_text(page(f"Labels: {batch.parent.parent.name} / batch {batch.name}", body), encoding="utf-8")
    print(out / "index.html", len(tasks), "stills")


if __name__ == "__main__":
    main()
