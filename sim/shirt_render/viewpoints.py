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
