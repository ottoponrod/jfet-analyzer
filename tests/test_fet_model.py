"""Tests for the 3-family FET transfer model (Lab 06 Task 1)."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from fet_model import (  # noqa: E402
    cutoff_bound,
    region_margin,
    sample_transfer,
    transfer_current,
    validate_device_params,
)
from validation import ValidationError  # noqa: E402


class TestFetModel(unittest.TestCase):
    def test_shockley_jfet_and_dmosfet(self):
        p = validate_device_params("jfet", idss_ma=8, vp_v=-4)
        self.assertEqual(p, {"idss_ma": 8.0, "vp_v": -4.0})
        self.assertAlmostEqual(transfer_current("jfet", p, 0.0), 8.0)
        self.assertAlmostEqual(transfer_current("jfet", p, -2.0), 2.0)
        self.assertAlmostEqual(transfer_current("jfet", p, -4.0), 0.0)
        self.assertAlmostEqual(transfer_current("dmosfet", p, 1.0), 12.5)

    def test_emosfet_square_law_and_cutoff(self):
        p = validate_device_params("emosfet", vt_v=2, k_ma_per_v2=1)
        self.assertEqual(p, {"vt_v": 2.0, "k_ma_per_v2": 1.0})
        self.assertAlmostEqual(transfer_current("emosfet", p, 4.0), 4.0)
        self.assertAlmostEqual(transfer_current("emosfet", p, 2.0), 0.0)
        self.assertAlmostEqual(transfer_current("emosfet", p, 1.0), 0.0)

    def test_domain_and_parameter_errors(self):
        p = validate_device_params("jfet", idss_ma=8, vp_v=-4)
        with self.assertRaisesRegex(ValidationError, "VGS > 0"):
            transfer_current("jfet", p, 0.5)
        with self.assertRaisesRegex(ValidationError, "IDSS"):
            validate_device_params("dmosfet", idss_ma=0, vp_v=-4)
        with self.assertRaisesRegex(ValidationError, "VP"):
            validate_device_params("jfet", idss_ma=8, vp_v=1)
        with self.assertRaisesRegex(ValidationError, "VT"):
            validate_device_params("emosfet", vt_v=-1, k_ma_per_v2=1)
        with self.assertRaisesRegex(ValidationError, "K"):
            validate_device_params("emosfet", vt_v=2, k_ma_per_v2=0)

    def test_cutoff_bound_region_margin_and_sampling(self):
        p = validate_device_params("jfet", idss_ma=8, vp_v=-4)
        q = validate_device_params("emosfet", vt_v=2, k_ma_per_v2=1)
        self.assertEqual(cutoff_bound("jfet", p), -4.0)
        self.assertEqual(cutoff_bound("emosfet", q), 2.0)
        self.assertAlmostEqual(region_margin("jfet", p, -2.0, 9.0), 7.0)
        self.assertAlmostEqual(region_margin("emosfet", q, 4.0, 4.0), 2.0)
        pts = sample_transfer("jfet", p, -4.0, 0.0, steps=5)
        self.assertEqual(len(pts), 5)
        self.assertAlmostEqual(pts[0]["id_ma"], 0.0)
        self.assertAlmostEqual(pts[-1]["id_ma"], 8.0)


if __name__ == "__main__":
    unittest.main()
