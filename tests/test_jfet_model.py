"""Tests for the JFET transfer model (Step 5)."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from jfet_model import transfer_current  # noqa: E402
from validation import ValidationError, validate_transfer_params  # noqa: E402


class TestTransferCurrent(unittest.TestCase):
    def test_zero_vgs_returns_idss(self):
        self.assertAlmostEqual(transfer_current(8.0, -4.0, 0.0), 8.0, places=6)

    def test_vgs_at_vp_is_cutoff(self):
        self.assertAlmostEqual(transfer_current(8.0, -4.0, -4.0), 0.0, places=6)

    def test_vgs_below_vp_is_cutoff(self):
        self.assertAlmostEqual(transfer_current(8.0, -4.0, -5.0), 0.0, places=6)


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


if __name__ == "__main__":
    unittest.main()
