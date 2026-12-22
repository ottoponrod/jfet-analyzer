"""Tests for the generic FET bias Q-point solver (Lab 06 Task 2)."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from bias_solver import bias_relation, solve_qpoint, validate_request  # noqa: E402
from validation import ValidationError  # noqa: E402


class TestBiasSolver(unittest.TestCase):
    def assertQ(self, cid, exp_id, exp_vgs, exp_vds):
        r = solve_qpoint({"case": cid})
        self.assertEqual(r["status"], "VALID")
        self.assertTrue(r["model_valid"])
        self.assertAlmostEqual(r["q"]["idq_ma"], exp_id, places=2)
        self.assertAlmostEqual(r["q"]["vgsq_v"], exp_vgs, places=2)
        self.assertAlmostEqual(r["q"]["vdsq_v"], exp_vds, places=2)
        return r

    def test_all_nine_reference_cases(self):
        for cid, exp in {
            "EE01": (2.000, -2.000, 11.000),
            "EE02": (2.000, -2.000, 9.000),
            "EE03": (4.127, -1.127, 6.746),
            "EE04": (12.500, 1.000, 8.750),
            "EE05": (3.441, -1.377, 11.902),
            "EE06": (11.266, 0.747, 7.114),
            "EE07": (4.000, 4.000, 7.000),
            "EE08": (2.000, 4.000, 10.000),
            "EE09": (4.000, 4.000, 4.000),
        }.items():
            with self.subTest(case=cid):
                self.assertQ(cid, *exp)

    def test_node_voltages_and_bias_relation(self):
        r = solve_qpoint({"case": "EE08"})
        q = r["q"]
        self.assertAlmostEqual(q["vg_v"], 5.0)
        self.assertAlmostEqual(q["vs_v"], 1.0)
        self.assertAlmostEqual(q["vd_v"], 11.0)
        self.assertAlmostEqual(q["vdsq_v"], 10.0)
        self.assertAlmostEqual(q["vgsq_v"], q["vg_v"] - q["vs_v"])
        self.assertEqual(bias_relation(validate_request({"case": "EE09"})), (12.0, 2.0))
        self.assertEqual(bias_relation(validate_request({"case": "EE01"})), (-2.0, 0.0))
        self.assertEqual(bias_relation(validate_request({"case": "EE02"})), (0.0, 1.0))

    def test_rejected_physical_root(self):
        r2 = solve_qpoint({"case": "EE02"})
        self.assertIsNotNone(r2["rejected_root"])
        self.assertAlmostEqual(r2["rejected_root"]["id_ma"], 8.0, places=2)
        self.assertIn("VP", r2["rejected_root"]["reason"])
        r8 = solve_qpoint({"case": "EE08"})
        self.assertAlmostEqual(r8["rejected_root"]["id_ma"], 18.0, places=2)
        r9 = solve_qpoint({"case": "EE09"})
        self.assertAlmostEqual(r9["rejected_root"]["id_ma"], 6.25, places=2)

    def test_ee02_vdd6_warning(self):
        r = solve_qpoint({"case": "EE02", "vdd_v": 6})
        self.assertEqual(r["status"], "WARNING")
        self.assertFalse(r["model_valid"])
        self.assertAlmostEqual(r["q"]["vdsq_v"], 0.0, places=3)
        self.assertIn("VDS", r["message"])

    def test_emosfet_cutoff_and_ee07_vg_below_vt(self):
        r = solve_qpoint({"case": "EE07", "vg_v": 1})
        self.assertEqual(r["status"], "CUTOFF")
        self.assertTrue(r["model_valid"])
        self.assertEqual(r["q"]["idq_ma"], 0.0)
        self.assertAlmostEqual(r["q"]["vdsq_v"], 15.0)
        self.assertIn("VT", r["explanation_th"])

    def test_sensitivity_rs_change_moves_q(self):
        base = solve_qpoint({"case": "EE02"})
        changed = solve_qpoint({"case": "EE02", "rs_kohm": 1.5})
        self.assertLess(changed["q"]["idq_ma"], base["q"]["idq_ma"])
        self.assertLess(changed["q"]["vgsq_v"], base["q"]["vgsq_v"])
        self.assertAlmostEqual(changed["q"]["idq_ma"], 1.509, places=2)
        self.assertAlmostEqual(changed["q"]["vdsq_v"], 9.720, places=2)

    def test_graph_points_consistent_with_q(self):
        r = solve_qpoint({"case": "EE02"})
        q = r["q"]
        self.assertGreater(len(r["transfer_curve"]), 50)
        self.assertGreater(len(r["bias_line"]), 0)
        self.assertEqual(len(r["drain_load_line"]), 2)
        self.assertEqual(r["drain_load_line"][0]["vds_v"], 0.0)
        self.assertEqual(r["drain_load_line"][1]["vds_v"], 15.0)
        self.assertAlmostEqual(r["drain_load_line"][0]["id_ma"], 5.0)
        self.assertAlmostEqual(-q["vgsq_v"] / 1.0, q["idq_ma"], places=3)
        self.assertAlmostEqual((15.0 - q["vdsq_v"]) / 3.0, q["idq_ma"], places=3)

    def test_device_bias_without_case(self):
        r = solve_qpoint({
            "device": "jfet", "bias": "self", "vdd_v": 15, "rd_kohm": 2, "rs_kohm": 1,
            "idss_ma": 8, "vp_v": -4,
        })
        self.assertEqual(r["case"], "EE02")
        self.assertEqual(r["status"], "VALID")
        self.assertAlmostEqual(r["q"]["idq_ma"], 2.0, places=3)
        self.assertAlmostEqual(r["q"]["vgsq_v"], -2.0, places=3)
        self.assertAlmostEqual(r["q"]["vdsq_v"], 9.0, places=3)

    def test_invalid_inputs(self):
        with self.assertRaisesRegex(ValidationError, "VGS > 0"):
            solve_qpoint({"case": "EE01", "vg_v": 0.5})
        with self.assertRaisesRegex(ValidationError, "ไม่ตรง"):
            validate_request({"case": "EE02", "device": "emosfet", "bias": "self"})
        with self.assertRaisesRegex(ValidationError, "ไม่รองรับ"):
            validate_request({"device": "jfet", "bias": "feedback"})
        with self.assertRaisesRegex(ValidationError, "RS"):
            validate_request({"case": "EE02", "rs_kohm": 0})
        with self.assertRaisesRegex(ValidationError, "RS"):
            validate_request({"case": "EE09", "rs_kohm": 1})


if __name__ == "__main__":
    unittest.main()
