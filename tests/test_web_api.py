"""Tests for the stdlib HTTP API (Lab 06 Task 3)."""

import http.client
import json
import sys
import threading
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from web_server import make_server  # noqa: E402


class TestWebApi(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = make_server("127.0.0.1", 0)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=5)

    def request(self, method, path, body=None):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        headers = {"Content-Type": "application/json"} if body is not None else {}
        conn.request(method, path, body=json.dumps(body) if body is not None else None, headers=headers)
        resp = conn.getresponse()
        data = resp.read().decode("utf-8")
        status = resp.status
        conn.close()
        return status, data

    def test_cases_endpoint(self):
        status, data = self.request("GET", "/api/cases")
        self.assertEqual(status, 200)
        payload = json.loads(data)
        self.assertEqual(len(payload["cases"]), 9)
        self.assertEqual(payload["cases"][0]["case"], "EE01")
        self.assertEqual(payload["cases"][-1]["case"], "EE09")

    def test_analyze_ee02_and_sensitivity_no_cache(self):
        status, data = self.request("POST", "/api/analyze", {"case": "EE02"})
        self.assertEqual(status, 200)
        r = json.loads(data)
        self.assertEqual(r["status"], "VALID")
        self.assertTrue(r["model_valid"])
        self.assertAlmostEqual(r["q"]["idq_ma"], 2.0, places=3)
        self.assertAlmostEqual(r["q"]["vgsq_v"], -2.0, places=3)
        self.assertAlmostEqual(r["q"]["vdsq_v"], 9.0, places=3)
        for key in ("equation", "substitution", "explanation_th", "transfer_curve", "bias_line", "drain_load_line"):
            self.assertIn(key, r)
        status2, data2 = self.request("POST", "/api/analyze", {"case": "EE02", "vdd_v": 6})
        r2 = json.loads(data2)
        self.assertEqual(status2, 200)
        self.assertEqual(r2["status"], "WARNING")
        self.assertFalse(r2["model_valid"])
        self.assertAlmostEqual(r2["q"]["vdsq_v"], 0.0, places=3)
        self.assertIn("VDS", r2["message"])

    def test_api_bad_request_400(self):
        for body in [
            {"case": "EE02", "vp_v": 0},
            {"case": "EE02", "device": "emosfet", "bias": "self"},
            {"device": "jfet", "bias": "feedback"},
            {"case": "EE09", "rs_kohm": 1},
            {"case": "EE01", "vg_v": 0.5},
        ]:
            with self.subTest(body=body):
                status, data = self.request("POST", "/api/analyze", body)
                self.assertEqual(status, 400)
                payload = json.loads(data)
                self.assertEqual(payload["status"], "ERROR")
                self.assertTrue(payload["message"])
                self.assertNotIn("q", payload)

    def test_analyze_device_bias_without_case(self):
        status, data = self.request("POST", "/api/analyze", {
            "device": "jfet", "bias": "self", "vdd_v": 15, "rd_kohm": 2,
            "rs_kohm": 1.5, "idss_ma": 8, "vp_v": -4,
        })
        self.assertEqual(status, 200)
        r = json.loads(data)
        self.assertEqual(r["status"], "VALID")
        self.assertEqual(r["case"], "EE02")
        self.assertAlmostEqual(r["q"]["idq_ma"], 1.509, places=2)
        self.assertAlmostEqual(r["q"]["vdsq_v"], 9.720, places=2)

    def test_invalid_json_400_and_not_found(self):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        conn.request("POST", "/api/analyze", body="{bad", headers={"Content-Type": "application/json"})
        resp = conn.getresponse()
        self.assertEqual(resp.status, 400)
        self.assertEqual(json.loads(resp.read().decode("utf-8"))["status"], "ERROR")
        conn.close()
        status, _ = self.request("GET", "/api/unknown")
        self.assertEqual(status, 404)
        status, _ = self.request("GET", "/../src/cli.py")
        self.assertIn(status, (400, 404))

    def test_static_index_served(self):
        status, data = self.request("GET", "/")
        self.assertEqual(status, 200)
        self.assertIn("Lab 06", data)


if __name__ == "__main__":
    unittest.main()
