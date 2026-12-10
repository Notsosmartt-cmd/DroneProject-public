"""Coverage of the viewpoint grid and of weather by target crops (vision track steps 9 and 10; spec point 4).

    python -I tools/audit/cell_coverage.py BATCH_DIR [--need 30]

Reads BATCH_DIR/crops/index.csv (prepare_v3.py, version 3.2 on: a "cell" column) and counts target crops per grid cell
(distance band x camera height x heading of the target), per distance and height band, per heading step, and per
weather, for the training and test splits. Prints the cells and groups under --need.
"""
import csv
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "sim" / "shirt_render"))
from viewpoints import CELLS, DISTANCE_M, HEADING_DEG, HEIGHT_M  # noqa: E402


def main():
    args = sys.argv[1:]
    need = int(args[args.index("--need") + 1]) if "--need" in args else 30
    batch = Path(args[0])
    rows = [r for r in csv.DictReader(open(batch / "crops" / "index.csv")) if r["file"] and r["label"] == "target"]
    for split in ("train", "test"):
        part = [r for r in rows if r["split"] == split]
        cells = Counter(int(r["cell"]) for r in part if r.get("cell") not in ("", None))
        nocell = sum(1 for r in part if r.get("cell") in ("", None))
        dist = Counter(DISTANCE_M[CELLS[c][0]] for c in cells.elements())
        height = Counter(HEIGHT_M[CELLS[c][1]] for c in cells.elements())
        # the target's own facing, from its crop (the cell's heading is the lead person's, who is the target when there is one)
        head = Counter(int(((float(r["heading_to_camera_deg"]) + 180) % 360) // 30) for r in part)
        weather = Counter(r["weather"] for r in part)
        print(f"== {split}: {len(part)} target crops ({nocell} from stills with no grid cell)")
        print(f"   grid cells with a target crop: {len(cells)} of {len(CELLS)}; with at least {need}: {sum(v >= need for v in cells.values())}")
        print("   by distance band:", {f"{a:.0f}-{b:.0f} m": dist[(a, b)] for a, b in DISTANCE_M})
        print("   by camera height:", {f"{a:.1f}-{b:.1f} m": height[(a, b)] for a, b in HEIGHT_M})
        print("   by facing (30-degree steps from -180):", [head[k] for k in range(12)])
        print("   by weather:", dict(weather.most_common()), f"(under {need}: {[w for w, n in weather.items() if n < need]})")


if __name__ == "__main__":
    main()
