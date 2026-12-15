"""Check that a validation false-accept ceiling handles tied scores."""
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validation_operating_point import acceptance, threshold_for_cap


class ValidationOperatingPointTest(unittest.TestCase):
    def test_tie_straddling_budget_is_rejected(self):
        negatives = np.asarray([0.9, 0.8, 0.8, 0.1], dtype=np.float32).astype(np.float64)
        score = threshold_for_cap(negatives, 0.5)
        self.assertEqual(int((negatives >= score).sum()), 1)
        self.assertEqual(int((negatives >= np.nextafter(score, -np.inf)).sum()), 3)

    def test_zero_budget_and_class_denominators(self):
        scores = np.array([0.9, 0.8, 0.8, 0.2])
        labels = np.array(["target", "not_target", "cant_tell", "cant_tell"])
        threshold = threshold_for_cap(scores[labels != "target"], 0.02)
        observed = acceptance(scores, labels, threshold)
        self.assertEqual(observed["all_negative"], {"n": 3, "accepted": 0})
        self.assertEqual(observed["ambiguous"]["n"], 2)
        self.assertEqual(observed["target"], {"n": 1, "accepted": 1})


if __name__ == "__main__":
    unittest.main()
