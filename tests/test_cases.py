"""Tests for the EE01-EE09 preset table (Lab 06 Task 2)."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from cases import CASES, SUPPORTED_PAIRS, case_id_for, get_case  # noqa: E402


class TestCases(unittest.TestCase):
    def test_nine_cases_and_pairs(self):
        self.assertEqual(set(CASES), {f"EE{i:02d}" for i in range(1, 10)})
        self.assertEqual(len(SUPPORTED_PAIRS), 9)
        expected = {
            "EE01": ("jfet", "fixed"),
            "EE02": ("jfet", "self"),
            "EE03": ("jfet", "divider"),
            "EE04": ("dmosfet", "fixed"),
            "EE05": ("dmosfet", "self"),
            "EE06": ("dmosfet", "divider"),
            "EE07": ("emosfet", "fixed"),
            "EE08": ("emosfet", "divider"),
            "EE09": ("emosfet", "feedback"),
        }
        for cid, pair in expected.items():
            with self.subTest(case=cid):
                self.assertEqual((CASES[cid]["device"], CASES[cid]["bias"]), pair)
                self.assertEqual(case_id_for(*pair), cid)

    def test_reference_inputs(self):
        self.assertEqual(get_case("EE03")["params"]["r1_kohm"], 400.0)
        self.assertEqual(get_case("EE06")["params"]["rs_kohm"], 0.2)
        self.assertEqual(get_case("EE08")["params"]["k_ma_per_v2"], 0.5)
        self.assertEqual(get_case("EE09")["params"]["vdd_v"], 12.0)
        self.assertEqual(get_case("EE09")["params"]["rg_kohm"], 100.0)


if __name__ == "__main__":
    unittest.main()
