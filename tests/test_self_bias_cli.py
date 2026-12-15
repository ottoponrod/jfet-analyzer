"""Tests for the Step 6 self-bias CLI integration."""

import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import matplotlib  # noqa: E402

matplotlib.use("Agg")

from cli import main  # noqa: E402


class TestSelfBiasCli(unittest.TestCase):
    def run_cli(self, tmp: str, filename: str, argv: list[str]):
        output = Path(tmp) / filename
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            code = main([*argv, "--output", str(output)])
        return code, stdout.getvalue(), output

    def test_valid_qpoint_returns_zero_with_labeled_values(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, printed, output = self.run_cli(
                tmp,
                "valid.png",
                [
                    "--vdd",
                    "15",
                    "--rd",
                    "2",
                    "--rs",
                    "1",
                    "--idss",
                    "8",
                    "--vp",
                    "-4",
                ],
            )

            self.assertEqual(code, 0)
            self.assertTrue(output.exists())
            self.assertIn("IDQ (mA): 2.000", printed)
            self.assertIn("VGSQ (V): -2.000", printed)
            self.assertIn("VDSQ (V): 9.000", printed)
            self.assertIn("status: VALID", printed)

    def test_low_vdd_returns_warning_not_success(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, printed, output = self.run_cli(
                tmp,
                "warning.png",
                [
                    "--vdd",
                    "6",
                    "--rd",
                    "2",
                    "--rs",
                    "1",
                    "--idss",
                    "8",
                    "--vp",
                    "-4",
                ],
            )

            self.assertEqual(code, 1)
            self.assertTrue(output.exists())
            self.assertIn("status: WARNING", printed)
            self.assertNotIn("status: VALID", printed)

    def test_zero_rs_returns_error_without_plot(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, printed, output = self.run_cli(
                tmp,
                "bad.png",
                [
                    "--vdd",
                    "15",
                    "--rd",
                    "2",
                    "--rs",
                    "0",
                    "--idss",
                    "8",
                    "--vp",
                    "-4",
                ],
            )

            self.assertEqual(code, 2)
            self.assertFalse(output.exists())
            self.assertIn("ERROR:", printed)

    def test_negative_rd_returns_error_without_plot(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, printed, output = self.run_cli(
                tmp,
                "negative.png",
                [
                    "--vdd",
                    "15",
                    "--rd",
                    "-1",
                    "--rs",
                    "1",
                    "--idss",
                    "8",
                    "--vp",
                    "-4",
                ],
            )

            self.assertEqual(code, 2)
            self.assertFalse(output.exists())
            self.assertIn("ERROR:", printed)

    def test_step5_command_without_bias_flags_still_works(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, printed, output = self.run_cli(
                tmp, "legacy.png", ["--idss", "8", "--vp", "-4"]
            )

            self.assertEqual(code, 0)
            self.assertTrue(output.exists())
            self.assertIn("8.000", printed)

    def test_changing_idss_changes_qpoint(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, printed, _ = self.run_cli(
                tmp,
                "idss10.png",
                ["--idss", "10", "--vp", "-4"],
            )

            self.assertEqual(code, 0)
            self.assertIn("IDQ (mA): 2.147", printed)
            self.assertNotIn("IDQ (mA): 2.000", printed)


if __name__ == "__main__":
    unittest.main()
