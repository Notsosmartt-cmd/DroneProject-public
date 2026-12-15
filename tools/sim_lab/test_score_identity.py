"""Regression checks for uncertain moving-camera lock associations."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score_identity import association, summarize, trace


class IdentityTests(unittest.TestCase):
    def test_ambiguous_lock_and_unseen_track(self):
        track = {5: dict(box=(0, 0, 10, 10), seen=True)}
        truth = {actor: dict(box=(0, 0, 10, 10), visible=True)
                 for actor in ("target_blue", "crosser_green")}
        self.assertEqual(association(5, track, truth, 0.3, 0.1)[0], "ambiguous")
        truth["target_blue"]["visible"] = False
        self.assertEqual(association(5, track, truth, 0.3, 0.1)[0], "other")
        self.assertEqual(association(5, track, {}, 0.3, 0.1)[0], "missing-truth")
        track[5]["seen"] = False
        self.assertEqual(association(5, track, truth, 0.3, 0.1)[0], "unobserved-lock")

    def test_clock_gap_stays_unverified_and_clips_to_active_window(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "run_vision.csv"
            path.write_text("t_s,seq,stamp_s,locked_id,tracks,truth,event\n"
                            "0,0,10,-1,,,\n"
                            "0.25,1,10.25,-1,,,\n"
                            "1,2,11,-1,,,\n", encoding="utf-8")
            rows = list(trace(path, 0.3, 0.1, 0.5))
            self.assertEqual(summarize(rows, (0.125, 0.75))["seconds"],
                             {"clock-gap": 0.5, "no-lock": 0.125})


if __name__ == "__main__":
    unittest.main()
