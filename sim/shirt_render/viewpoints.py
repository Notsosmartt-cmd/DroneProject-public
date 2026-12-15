"""Viewpoints by plan, not by chance (vision track step 10; version 3.2 generator).

Version 3.1 drew the camera 4-18 m from the group and 3-8 m above it at random, and the target's facing from four
headings. Here every still takes one cell of a grid that covers the flights the roadmap plans:
- distance from the group: 4-8, 8-12, 12-18 and 18-28 m (the search sees the wearer small and far);
- camera height above the group: 2-3.5 m (among trunks, the forest checkpoints), 3.5-6, 6-9 (Stages 4 and 5 fly at
  5 m and more with the wearer 8-10 m out) and 9-13 m;
- the target's facing relative to the camera: twelve 30-degree steps (spec point 4 asks for 30 target crops per heading).
That is 4 x 4 x 12 = 192 cells. Each process walks a shuffled copy of the grid from its own start number, so a batch's
stills fill the cells evenly and a seed gives the same cells again. A cell whose camera place cannot be found in the
scene is recorded as failed and the still draws the next cell.
"""
import itertools
import random

DISTANCE_M = [(4.0, 8.0), (8.0, 12.0), (12.0, 18.0), (18.0, 28.0)]
HEIGHT_M = [(2.0, 3.5), (3.5, 6.0), (6.0, 9.0), (9.0, 13.0)]
HEADING_DEG = [(-180.0 + 30.0 * k, -150.0 + 30.0 * k) for k in range(12)]       # 0 = facing the camera, +-180 = back to it
CELLS = list(itertools.product(range(len(DISTANCE_M)), range(len(HEIGHT_M)), range(len(HEADING_DEG))))


class Grid:
    def __init__(self, seed):
        self.order = CELLS[:]
        random.Random(seed).shuffle(self.order)

    def cell(self, i):
        """The cell for still number i (and for retries, i + k * len(CELLS) walks on to other cells)."""
        d, h, a = self.order[i % len(self.order)]
        return {"index": CELLS.index((d, h, a)), "distance_m": DISTANCE_M[d], "height_m": HEIGHT_M[h], "heading_deg": HEADING_DEG[a]}


# ---- version 3.5 (agreed 2026-12-10): the near band (row 1, C13) and camera places from what was flown (row 2, C5) ----
# The close follow flies 2.5 m behind the wearer at 2 m up: 3.2 m from the camera, which the grid above (from 4 m)
# never draws. The near band adds 1.5-4 m from the group, paired only with the two lowest height bands (a camera 9 m up
# and 2 m out looks straight down, which nothing flies).
NEAR_DISTANCE_M = (1.5, 4.0)
NEAR_CELLS = [("near", h, a) for h in (0, 1) for a in range(len(HEADING_DEG))]


class GridV35(Grid):
    """The version 3.2 grid plus the near band: 192 + 24 cells, walked the same way."""

    def __init__(self, seed):
        self.order = CELLS[:] + NEAR_CELLS
        random.Random(seed).shuffle(self.order)

    def cell(self, i):
        d, h, a = self.order[i % len(self.order)]
        index = (CELLS + NEAR_CELLS).index((d, h, a))
        return {"index": index, "distance_m": NEAR_DISTANCE_M if d == "near" else DISTANCE_M[d], "height_m": HEIGHT_M[h],
                "heading_deg": HEADING_DEG[a], "near": d == "near"}


class Flown:
    """Camera places drawn from the joint table of what the drone flew in Gazebo (tools/flown_viewpoints.py, merged by
    flown_table.py into flown_v35.json): a (distance, camera height, facing) cell by its share of flight time, then a
    point inside it. Facing is folded (0 faces the camera, 180 back to it); the side is drawn at random."""

    def __init__(self, path, seed):
        import json
        table = json.loads(open(path, encoding="utf-8").read())
        self.rows = [r for r in table["joint"] if r["share"] > 0]
        self.rng = random.Random(seed + 7)

    @staticmethod
    def _range(text):
        lo, hi = (float(v) for v in text.split("-"))
        return lo, hi

    def cell(self, i):
        r = self.rng.choices(self.rows, [x["share"] for x in self.rows])[0]
        d_lo, d_hi = self._range(r["distance_m"])
        h_lo, h_hi = self._range(r["camera_height_m"])
        f_lo, f_hi = self._range(r["facing_deg"])
        f_hi = min(f_hi, 180.0)
        sign = -1 if self.rng.random() < 0.5 else 1
        heading = (sign * f_lo, sign * f_hi) if sign > 0 else (sign * f_hi, sign * f_lo)
        return {"index": f"flown {r['distance_m']}/{r['camera_height_m']}/{r['facing_deg']}", "distance_m": (max(1.5, d_lo), max(1.6, d_hi)),
                "height_m": (max(1.5, h_lo), max(1.6, h_hi)), "heading_deg": heading, "flown": True}
