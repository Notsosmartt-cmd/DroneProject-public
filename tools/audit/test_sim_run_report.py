"""Verify the offline marks using saved local runs and a missing-truth case."""
import filecmp
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sim_run_report import read_attempt

ROOT = Path(__file__).resolve().parents[2]
PLACES = ROOT / "sim" / "flights" / "places"
PROFILE = ROOT / "sim" / "flight_profile.json"


class SavedRunTests(unittest.TestCase):
    def setUp(self):
        if not (PLACES / "cross5").exists():
            self.skipTest("saved Gazebo evidence is local")
        self.profile = json.loads(PROFILE.read_text(encoding="utf-8"))

    def test_cross5_and_stable_report(self):
        with tempfile.TemporaryDirectory() as scratch:
            output = [Path(scratch) / name for name in ("first.json", "second.json")]
            for path in output:
                subprocess.run([sys.executable, "-I", str(Path(__file__).with_name("sim_run_report.py")),
                                str(PLACES / "cross5"), "--profile", str(PROFILE), "--output", str(path)],
                               check=True)
            self.assertTrue(filecmp.cmp(*output, shallow=False))
            attempts = json.loads(output[0].read_text())
        self.assertEqual(len(attempts), 10)
        self.assertTrue(all(r["outcome"] == "ran to the end" and not r["issues"] for r in attempts))
        self.assertEqual(sum(r["legacy_course"]["locked_at_15s"] for r in attempts), 2)
        for field, expected in [("legacy_forward_min_m", -0.37), ("horizontal_min_m", 0.02),
                                ("body_over_head_proxy_min_m", 1.32)]:
            self.assertEqual(round(min(r[field] for r in attempts), 2), expected)

    def test_failed_attempts_are_retained(self):
        never = read_attempt(PLACES / "pi_tuned/place_nogps_180_300_1", self.profile)
        self.assertEqual(never["outcome"], "never started following")
        self.assertIsNone(never["horizontal_min_m"])
        self.assertIn("no joined active interval", never["issues"])
        ended = [read_attempt(p, self.profile) for p in (PLACES / "course_cross").glob("place_*")]
        self.assertEqual(sum(r["outcome"].startswith("target lost") for r in ended), 5)

    def test_missing_truth_is_reported(self):
        source = PLACES / "cross5/place_gps_200_250_1"
        with tempfile.TemporaryDirectory() as scratch:
            incomplete = Path(scratch)
            for path in [source / "result.json", *source.glob("run_*.csv")]:
                shutil.copyfile(path, incomplete / path.name)
            report = read_attempt(incomplete, self.profile)
        self.assertEqual(report["outcome"], "ran to the end")
        self.assertIn("missing simulator truth", report["issues"])
        self.assertIsNone(report["horizontal_min_m"])


if __name__ == "__main__":
    unittest.main()
