"""Tests for Step 6 self-bias plot overlays and result formatting."""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import matplotlib  # noqa: E402

matplotlib.use("Agg")

from jfet_model import generate_transfer_curve  # noqa: E402
from report import format_result, save_transfer_plot  # noqa: E402
from self_bias import build_self_bias_line, solve_self_bias  # noqa: E402
from validation import ValidationError  # noqa: E402


class TestBuildSelfBiasLine(unittest.TestCase):
    def test_line_stops_at_vp_when_idss_current_is_high(self):
        self.assertEqual(
            build_self_bias_line(8.0, -4.0, 1.0),
            [
                {"vgs_v": 0.0, "id_ma": 0.0},
                {"vgs_v": -4.0, "id_ma": 4.0},
            ],
        )

    def test_line_stops_at_idss_when_rs_is_small(self):
        line = build_self_bias_line(8.0, -4.0, 0.1)

        self.assertAlmostEqual(line[-1]["vgs_v"], -0.8, places=6)
        self.assertAlmostEqual(line[-1]["id_ma"], 8.0, places=6)

    def test_invalid_line_inputs_are_rejected(self):
        bad_cases = [
            (8.0, -4.0, 0.0),
            (8.0, -4.0, -1.0),
            (8.0, -4.0, float("nan")),
            (0.0, -4.0, 1.0),
            (8.0, 4.0, 1.0),
        ]
        for bad in bad_cases:
            with self.subTest(bad=bad), self.assertRaises(ValidationError):
                build_self_bias_line(*bad)


class TestPlotOverlays(unittest.TestCase):
    def test_qpoint_and_load_line_change_the_saved_plot(self):
        curve = generate_transfer_curve(8.0, -4.0)
        result = solve_self_bias(15.0, 2.0, 1.0, 8.0, -4.0)
        line = build_self_bias_line(8.0, -4.0, 1.0)

        with tempfile.TemporaryDirectory() as tmp:
            plain = save_transfer_plot(curve, Path(tmp) / "plain.png")
            overlaid = save_transfer_plot(
                curve, Path(tmp) / "overlaid.png", qpoint=result, load_line=line
            )

            self.assertTrue(overlaid.exists())
            self.assertGreater(overlaid.stat().st_size, 0)
            self.assertNotEqual(plain.read_bytes(), overlaid.read_bytes())


class TestFormatResult(unittest.TestCase):
    def test_valid_result_shows_labeled_values(self):
        result = solve_self_bias(15.0, 2.0, 1.0, 8.0, -4.0)

        text = format_result(result)

        self.assertIn("IDQ", text)
        self.assertIn("2.000", text)
        self.assertIn("VDSQ", text)
        self.assertIn("VALID", text)

    def test_warning_result_does_not_claim_valid(self):
        result = solve_self_bias(6.0, 2.0, 1.0, 8.0, -4.0)

        text = format_result(result)

        self.assertIn("WARNING", text)
        self.assertNotIn("status: VALID", text)


if __name__ == "__main__":
    unittest.main()
