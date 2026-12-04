"""Turn reviewed stock-detector boxes on real footage into labels and classifier crops.

    python -I real_label.py DATA_DIR

DATA_DIR holds frames/frames_index.csv (from the person scan) and review.csv, written by hand after looking at
contact sheets: frame, decision, note. Decisions:
    reject       the detector box is wrong; no label, no crop
    no_shirt     the box is right but the shirt is not in it (legs only); labelled, kept out of the shirt scores
    out_of_view  no box and the wearer is not in the frame (empty label: a real background frame)
    missed       no box although the wearer is in view (no label written; listed so a box can be drawn later)
Frames with a box and no review line are taken as correct. Every person in this footage wears the shirt, so each kept
box is class 1 (target), as in the rendered data (0 person, 1 target).

Writes DATA_DIR/labels/: yolo/<frame>.txt, crops/target/<frame>.jpg (the box padded to a square, like the rendered
crops) and index.csv.
"""
import csv
import sys
from pathlib import Path

import cv2

from effects import square


def main():
    data = Path(sys.argv[1]).resolve()
    rows = list(csv.DictReader(open(data / "frames" / "frames_index.csv")))
    review = {r["frame"]: r for r in csv.DictReader(open(data / "review.csv"))} if (data / "review.csv").exists() else {}
    out = data / "labels"
    (out / "yolo").mkdir(parents=True, exist_ok=True)
    (out / "crops" / "target").mkdir(parents=True, exist_ok=True)
    index, counts = [], {}
    for r in rows:
        decision = review.get(r["frame"], {}).get("decision", "")
        has_box = int(r["stock_det_people_1280"]) > 0
        if r["folder"] == "background":
            status = "background"
        elif has_box:
            status = "reject" if decision == "reject" else "target"
        else:
            status = decision or "unreviewed"
        counts[(r["video"], status)] = counts.get((r["video"], status), 0) + 1
        label = out / "yolo" / f"{Path(r['frame']).stem}.txt"
        crop_name, edge, box_h = "", "", ""
        if status == "target":
            w, h = int(r["img_w"]), int(r["img_h"])
            x0, y0, x1, y1 = (int(r[k]) for k in ("x1", "y1", "x2", "y2"))
            label.write_text(f"1 {(x0 + x1) / 2 / w:.6f} {(y0 + y1) / 2 / h:.6f} {(x1 - x0) / w:.6f} {(y1 - y0) / h:.6f}\n")
            im = cv2.imread(str(data / "frames" / r["video"] / r["folder"] / r["frame"]))
            crop_name = r["frame"]
            cv2.imwrite(str(out / "crops" / "target" / crop_name), square(im[y0:y1, x0:x1]), [cv2.IMWRITE_JPEG_QUALITY, 95])
            edge = int(x0 <= 2 or y0 <= 2 or x1 >= w - 3 or y1 >= h - 3)
            box_h = y1 - y0
        elif status in ("background", "out_of_view"):
            label.write_text("")
        elif label.exists():
            label.unlink()
        index.append({"frame": r["frame"], "video": r["video"], "t_s": r["t_s"], "status": status, "crop": crop_name,
                      "box_h_px": box_h, "img_h": r["img_h"], "touches_edge": edge,
                      "shirt_in_box": "" if status != "target" else int(decision != "no_shirt"),
                      "note": review.get(r["frame"], {}).get("note", "")})
    with open(out / "index.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(index[0]))
        w.writeheader()
        w.writerows(index)
    for k in sorted(counts):
        print(*k, counts[k])


if __name__ == "__main__":
    main()
