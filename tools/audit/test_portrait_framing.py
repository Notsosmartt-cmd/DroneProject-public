"""Verify centered horizontal reframing and censored vertical boxes."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from portrait_framing import synthetic


class PortraitFramingTest(unittest.TestCase):
    def test_clipped_source_boxes(self):
        with tempfile.TemporaryDirectory() as scratch:
            batch = Path(scratch)
            scene = batch / "frames" / "example"
            scene.mkdir(parents=True)
            boxes = ([10, 20, 25, 50], [5, 12, 14, 40], [50, 0, 65, 20])
            metadata = dict(width=120, height=80, images=[
                dict(split="train", has_target=True, people=[dict(target=True, box_full=box, distance_m=3)])
                for box in boxes
            ])
            (scene / "meta.json").write_text(json.dumps(metadata), encoding="utf-8")
            totals = next(row for row in synthetic(batch) if row["band"] == "all")
        self.assertEqual(totals["projected_targets"], 3)
        self.assertEqual(totals["landscape_side_edge"], 0)
        self.assertEqual(totals["portrait_new_side_edge_or_outside"], 2)
        self.assertEqual(totals["portrait_entirely_outside_horizontal"], 1)
        self.assertEqual(totals["portrait_vertical_unknown"], 1)


if __name__ == "__main__":
    unittest.main()
