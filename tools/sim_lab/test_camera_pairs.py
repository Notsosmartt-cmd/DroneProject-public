"""Check the allowed camera changes and a few analytic projection cases."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from loss_projection import matched_frame, torso_position
from report_camera_pairs import compare_inputs, incomplete_pairs


class CameraComparisonTests(unittest.TestCase):
    def test_allow_only_camera_changes(self):
        landscape = dict(scenario={"camera": "profile", "seed": 11, "case": "crossing"},
                         camera={"image": [1280, 960]}, target_height_m=1.72, commit="abc",
                         assets={"sim/gazebo/camera_models/mono_cam/model.sdf": "aaaa"},
                         runtime={"node_binary": "bbbb"})
        portrait = deepcopy(landscape)
        portrait["scenario"]["camera"] = "asbuilt"
        portrait["camera"]["image"] = [960, 1280]
        portrait["assets"] = {"sim/gazebo/camera_models_asbuilt/mono_cam/model.sdf": "cccc"}
        self.assertEqual(compare_inputs(landscape, portrait)[1], [])
        portrait["scenario"]["seed"] += 1
        portrait["runtime"]["node_binary"] = "changed"
        self.assertEqual(compare_inputs(landscape, portrait)[1], ["runtime.node_binary", "scenario.seed"])

    def test_require_pairs_keeps_scored_course_failures(self):
        captured = {"capture": "captured", "scored": True, "outcome": "target lost"}
        pairs = [dict(seed=11, case=case, unexpected=[], landscape=captured, portrait=captured)
                 for case in ("normal", "crossing")]
        self.assertEqual(incomplete_pairs(pairs, [11]), [])
        pairs[0]["portrait"] = {"capture": "running", "scored": False}
        self.assertEqual(incomplete_pairs(pairs, [11, 12]),
                         [(11, "normal"), (12, "crossing"), (12, "normal")])
        self.assertEqual(incomplete_pairs(pairs, [12]),
                         [(11, "crossing"), (11, "normal"), (12, "crossing"), (12, "normal")])

    def test_projection_and_pose_matching(self):
        camera = {"image": [1280, 960], "hfov_deg": 90, "tilt_down_deg": 0}
        level = [0, 0, 1.2, 1, 0, 0, 0]
        self.assertEqual(torso_position(level, [4, 0, 1], camera, [0, 0, 0]), "torso-in-frame")
        self.assertEqual(torso_position(level, [4, 5, 1], camera, [0, 0, 0]), "outside-horizontal")
        self.assertEqual(torso_position(level, [-4, 0, 1], camera, [0, 0, 0]), "behind-or-near-clip")
        turned = [0, 0, 1.2, 0.707107, 0, 0, 0.707107]
        self.assertEqual(torso_position(turned, [0, 4, 1], camera, [0, 0, 0]), "torso-in-frame")
        self.assertEqual(matched_frame(["first", "last"], [0.01, 0.04], 0.037, 0.034), "last")
        self.assertIsNone(matched_frame(["first", "last"], [0.01, 0.04], 0.09, 0.034))


if __name__ == "__main__":
    unittest.main()
