"""Tests for the Step 6 JFET self-bias solver."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from self_bias import solve_self_bias  # noqa: E402
from validation import ValidationError, validate_bias_params  # noqa: E402


class TestValidateBiasParams(unittest.TestCase):
    def test_valid_params_return_unit_labeled_keys(self):
        self.assertEqual(
            validate_bias_params(15.0, 2.0, 1.0),
            {"vdd_v": 15.0, "rd_kohm": 2.0, "rs_kohm": 1.0},
        )

    def test_zero_and_nonfinite_params_are_rejected(self):
        bad_cases = [
            (0, 2, 1),
            (-1, 2, 1),
            (15, 0, 1),
            (15, -1, 1),
            (15, 2, 0),
            (15, 2, -1),
            (float("inf"), 2, 1),
            (15, 2, float("nan")),
        ]
        for bad in bad_cases:
            with self.subTest(bad=bad), self.assertRaises(ValidationError):
                validate_bias_params(*bad)


class TestSolveSelfBias(unittest.TestCase):
    def test_physical_root_and_valid_region(self):
        result = solve_self_bias(15.0, 2.0, 1.0, 8.0, -4.0)

        self.assertAlmostEqual(result["idq_ma"], 2.0, places=6)
        self.assertAlmostEqual(result["vgsq_v"], -2.0, places=6)
        self.assertAlmostEqual(result["vd_v"], 11.0, places=6)
        self.assertAlmostEqual(result["vs_v"], 2.0, places=6)
        self.assertAlmostEqual(result["vdsq_v"], 9.0, places=6)
        self.assertEqual(result["status"], "VALID")
        self.assertTrue(result["message"])
        self.assertNotAlmostEqual(result["idq_ma"], 8.0, places=3)

    def test_low_vdd_gives_warning_not_success(self):
        result = solve_self_bias(6.0, 2.0, 1.0, 8.0, -4.0)

        self.assertAlmostEqual(result["idq_ma"], 2.0, places=6)
        self.assertAlmostEqual(result["vdsq_v"], 0.0, places=6)
        self.assertEqual(result["status"], "WARNING")

    def test_changing_idss_changes_qpoint(self):
        result = solve_self_bias(15.0, 2.0, 1.0, 10.0, -4.0)

        self.assertGreater(result["idq_ma"], 2.0)
        self.assertLess(result["vgsq_v"], -2.0)

    def test_invalid_bias_params_are_rejected(self):
        bad_cases = [
            (0, 2, 1),
            (-1, 2, 1),
            (15, 0, 1),
            (15, -1, 1),
            (15, 2, 0),
            (15, 2, -1),
            (float("inf"), 2, 1),
            (15, 2, float("nan")),
        ]
        for bad in bad_cases:
            with self.subTest(bad=bad), self.assertRaises(ValidationError):
                solve_self_bias(*bad, 8.0, -4.0)


if __name__ == "__main__":
    unittest.main()
