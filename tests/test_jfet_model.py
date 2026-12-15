"""Tests for the JFET transfer model (Step 5)."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from jfet_model import generate_transfer_curve, transfer_current  # noqa: E402
from validation import ValidationError, validate_transfer_params  # noqa: E402


class TestTransferCurrent(unittest.TestCase):
    def test_zero_vgs_returns_idss(self):
        self.assertAlmostEqual(transfer_current(8.0, -4.0, 0.0), 8.0, places=6)

    def test_vgs_at_vp_is_cutoff(self):
        self.assertAlmostEqual(transfer_current(8.0, -4.0, -4.0), 0.0, places=6)

    def test_vgs_below_vp_is_cutoff(self):
        self.assertAlmostEqual(transfer_current(8.0, -4.0, -5.0), 0.0, places=6)

    def test_positive_vgs_is_rejected(self):
        with self.assertRaises(ValidationError):
            transfer_current(8.0, -4.0, 0.1)

    def test_nan_vgs_is_rejected(self):
        with self.assertRaises(ValidationError):
            transfer_current(8.0, -4.0, float("nan"))


class TestValidateTransferParams(unittest.TestCase):
    def test_positive_vp_is_rejected(self):
        with self.assertRaises(ValidationError):
            validate_transfer_params(8.0, 4.0)

    def test_zero_vp_is_rejected(self):
        with self.assertRaises(ValidationError):
            validate_transfer_params(8.0, 0.0)

    def test_negative_idss_is_rejected(self):
        with self.assertRaises(ValidationError):
            validate_transfer_params(-8.0, -4.0)

    def test_zero_idss_is_rejected(self):
        with self.assertRaises(ValidationError):
            validate_transfer_params(0.0, -4.0)

    def test_nan_idss_is_rejected(self):
        with self.assertRaises(ValidationError):
            validate_transfer_params(float("nan"), -4.0)

    def test_infinite_vp_is_rejected(self):
        with self.assertRaises(ValidationError):
            validate_transfer_params(8.0, float("-inf"))


class TestGenerateTransferCurve(unittest.TestCase):
    def test_curve_spans_vp_to_zero_with_bounded_current(self):
        curve = generate_transfer_curve(8.0, -4.0)

        self.assertEqual(len(curve), 41)
        self.assertEqual(curve[0], {"vgs_v": -4.0, "id_ma": 0.0})
        self.assertEqual(curve[-1], {"vgs_v": 0.0, "id_ma": 8.0})
        self.assertTrue(all(0.0 <= row["id_ma"] <= 8.0 for row in curve))
        self.assertTrue(
            all(a["vgs_v"] < b["vgs_v"] for a, b in zip(curve, curve[1:]))
        )

    def test_changing_idss_changes_last_point(self):
        self.assertAlmostEqual(
            generate_transfer_curve(10.0, -4.0)[-1]["id_ma"], 10.0, places=6
        )

    def test_steps_below_two_is_rejected(self):
        with self.assertRaises(ValidationError):
            generate_transfer_curve(8.0, -4.0, steps=1)


if __name__ == "__main__":
    unittest.main()
