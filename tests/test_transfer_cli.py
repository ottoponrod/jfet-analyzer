"""Tests for the Step 5 transfer CLI and plot."""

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


class TestTransferCli(unittest.TestCase):
    def test_success_writes_plot_and_prints_labeled_table(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "curve.png"
            stdout = io.StringIO()
            with contextlib.redirect_stdout(stdout):
                code = main(
                    ["--idss", "8", "--vp", "-4", "--output", str(out)]
                )
            printed = stdout.getvalue()

            self.assertEqual(code, 0)
            self.assertTrue(out.exists())
            self.assertGreater(out.stat().st_size, 0)
            self.assertIn("VGS (V)", printed)
            self.assertIn("ID (mA)", printed)
            self.assertIn("8.000", printed)

    def test_invalid_vp_returns_error_without_plot(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.png"
            stdout = io.StringIO()
            with contextlib.redirect_stdout(stdout):
                code = main(
                    ["--idss", "8", "--vp", "4", "--output", str(bad)]
                )

            self.assertEqual(code, 2)
            self.assertFalse(bad.exists())
            self.assertIn("ERROR:", stdout.getvalue())

    def test_steps_below_two_returns_error_without_plot(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "steps1.png"
            stdout = io.StringIO()
            with contextlib.redirect_stdout(stdout):
                code = main(
                    [
                        "--idss",
                        "8",
                        "--vp",
                        "-4",
                        "--steps",
                        "1",
                        "--output",
                        str(bad),
                    ]
                )

            self.assertEqual(code, 2)
            self.assertFalse(bad.exists())
            self.assertIn("ERROR:", stdout.getvalue())


if __name__ == "__main__":
    unittest.main()
