"""Tests for Web UI static assets and wiring (Lab 06 Task 4)."""

import http.client
import sys
import threading
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from web_server import make_server  # noqa: E402


class TestWebUiAssets(unittest.TestCase):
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

    def get(self, path):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        conn.request("GET", path)
        resp = conn.getresponse()
        data = resp.read().decode("utf-8")
        conn.close()
        return resp.status, data

    def test_all_assets_served_and_wired(self):
        for path, needle in [
            ("/styles.css", "grid"),
            ("/app.js", "/api/analyze"),
        ]:
            with self.subTest(path=path):
                status, data = self.get(path)
                self.assertEqual(status, 200)
                self.assertIn(needle, data)
        _, html = self.get("/")
        for token in [
            "EE01", "EE09", 'id="q-results"', 'id="chart-transfer"',
            'id="chart-drain"', 'id="schematic"', "styles.css", "app.js",
        ]:
            with self.subTest(token=token):
                self.assertIn(token, html)

    def test_app_js_has_svg_graph_and_schematic_renderers(self):
        status, js = self.get("/app.js")
        self.assertEqual(status, 200)
        for token in [
            "drawTransfer", "drawDrain", "drawSchematic",
            "transfer_curve", "bias_line", "drain_load_line",
            "/api/cases", "explanation_th", "WARNING", "CUTOFF", "URLSearchParams", "clipPath",
        ]:
            with self.subTest(token=token):
                self.assertIn(token, js)


if __name__ == "__main__":
    unittest.main()
