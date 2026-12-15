"""Check normalized framing and missing truth in both camera orientations."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from camera_metrics import measure, window


class CameraMetricsTest(unittest.TestCase):
    def test_normalized_boxes(self):
        for width, height in [(1280, 960), (960, 1280)]:
            with self.subTest(camera=(width, height)):
                samples = [
                    {"truth": f"wearer:1:{width*.4}:{height*.1}:{width*.6}:{height*.9}", "locked_seen": "1"},
                    {"truth": f"wearer:1:{width*.5}:-5:{width*.75}:{height*.7}", "locked_seen": "1"},
                    {"truth": f"wearer:0:{width*.87}:10:{width*.94}:100", "locked_seen": "0"},
                    {"truth": "decoy:1:20:30:40:50|wearer:1:bad:40:50:80", "locked_seen": "1"},
                ]
                self.assertEqual(window(samples, "wearer", width, height), {
                    "frames": 4, "missing_truth": 1, "visible": 2, "fully_framed_visible": 1,
                    "visible_edge_cut": 1, "projected_center_in_middle_60": 2,
                    "locked_seen": 3, "frames_with_truth": 3,
                })

    def test_active_and_restricted_denominators(self):
        samples = [dict(rx_s=str(time), stamp_s=str(2 * time), truth="", locked_seen="0")
                   for time in (0, 3, 14, 15, 20, 21, 22)]
        controls = [dict(t_s=str(time), state=state) for time, state in (
            (1, "idle"), (3, "tracking"), (16, "lost"), (21, "holding"), (22, "stopped"))]
        summary = measure(samples, controls, "wearer", {"image": [960, 1280]})
        self.assertEqual(summary["full_follow"]["frames"], 5)
        self.assertEqual(summary["seconds_12_to_18"]["frames"], 3)
        self.assertEqual(summary["full_follow"]["missing_truth"], 5)
        self.assertIsNone(measure(samples, controls[:1], "wearer", {"image": [960, 1280]})["full_follow"])


if __name__ == "__main__":
    unittest.main()
