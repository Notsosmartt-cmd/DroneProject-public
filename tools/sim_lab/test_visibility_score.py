"""Exercise the timestamp join, proxy bins, and separate detector counts."""
import csv
import hashlib
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score_visibility import score


class FakeDetector:
    def __init__(self, _weights):
        pass

    def predict(self, images, **options):
        results = []
        for image in images:
            # All frames intentionally have a proposal, including target-absent.
            xyxy = SimpleNamespace(cpu=lambda: SimpleNamespace(tolist=lambda: [[2, 3, 9, 10]]))
            results.append(SimpleNamespace(boxes=SimpleNamespace(xyxy=xyxy)))
        return results


class VisibilityScoreTest(unittest.TestCase):
    def test_timestamp_proxy_and_absent_proposals(self):
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            fixtures, capture, output = [root / name for name in ("fixture", "capture", "score")]
            fixtures.mkdir()
            capture.mkdir()
            names = ("clear", "rail", "post", "absent")
            manifest = dict(camera={"image": [24, 32]}, sample_hz=30, cases={name: {} for name in names})
            fixture_file = fixtures / "manifest.json"
            fixture_file.write_text(json.dumps(manifest), encoding="utf-8")
            metadata = dict(fixtures=str(fixtures), fixture_manifest_sha256=hashlib.sha256(fixture_file.read_bytes()).hexdigest(),
                            fps=1, cases={}, geometry_sha256={})
            for name in names:
                truth = fixtures / f"{name}_truth.csv"
                images = capture / name
                images.mkdir()
                with truth.open("w", newline="", encoding="utf-8") as stream:
                    writer = csv.writer(stream)
                    writer.writerow(["time_s", "projection", "body_cover", "torso_blocked"])
                    for t in range(5):
                        projection = "target-absent" if name == "absent" else "outside-horizontal" if t == 3 else "torso-in-frame"
                        cover = {("rail", 1): 0.25, ("post", 0): 1.0, ("post", 1): 0.5}.get((name, t), 0.0)
                        writer.writerow([t, projection, cover, cover == 1])
                        Image.new("RGB", (24, 32)).save(images / f"f{t * 1000:07d}.ppm")
                metadata["cases"][name] = {"exit": 0, "frames": 5}
                metadata["geometry_sha256"][name] = hashlib.sha256(truth.read_bytes()).hexdigest()
            (capture / "capture.json").write_text(json.dumps(metadata), encoding="utf-8")
            with patch.dict(sys.modules, {"ultralytics": SimpleNamespace(YOLO=FakeDetector)}), patch("builtins.print"):
                score(capture, output)
            summary = json.loads((output / "summary.json").read_text(encoding="utf-8"))
            self.assertEqual(summary["cases"]["post"]["full-body-proxy"]["frames"], 1)
            self.assertEqual(summary["cases"]["rail"]["partial-body-proxy"]["frames"], 1)
            self.assertEqual(summary["cases"]["absent"]["target-absent"]["frames_with_any_proposal"], 5)
            self.assertEqual(len(summary["review_selections"]), 20)
            self.assertTrue((output / "matched_review.jpg").is_file())
            (fixtures / "rail_truth.csv").write_text("tampered", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "geometry changed"):
                score(capture, root / "tampered_score")


if __name__ == "__main__":
    unittest.main()
