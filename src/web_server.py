"""Python stdlib HTTP server for the Lab 06 FET Bias & Q-Point Analyzer."""

import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from bias_solver import solve_qpoint
from cases import CASES
from validation import ValidationError

ROOT = Path(__file__).resolve().parents[1]
WEB_DIR = ROOT / "web"
STATIC_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
    ".svg": "image/svg+xml",
}


class Lab06Handler(BaseHTTPRequestHandler):
    server_version = "Lab06FetAnalyzer/1.0"

    def log_message(self, format, *args):  # noqa: A002
        """Keep test/output logs clean."""

    def _send_json(self, status: int, payload: dict) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _send_file(self, path: Path) -> None:
        content_type = STATIC_TYPES.get(path.suffix.lower(), "application/octet-stream")
        body = path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        if path == "/api/cases":
            self._send_json(200, {"cases": list(CASES.values())})
            return
        if path.startswith("/api/"):
            self._send_json(404, {"status": "ERROR", "message": "ไม่พบ API ที่ระบุ"})
            return
        name = "index.html" if path in ("/", "") else Path(path).name
        if ".." in path or not name or Path(name).suffix.lower() not in STATIC_TYPES:
            self._send_json(404, {"status": "ERROR", "message": "ไม่พบไฟล์ที่ระบุ"})
            return
        candidate = (WEB_DIR / name).resolve()
        if candidate.parent != WEB_DIR.resolve() or not candidate.is_file():
            self._send_json(404, {"status": "ERROR", "message": "ไม่พบไฟล์ที่ระบุ"})
            return
        self._send_file(candidate)

    def do_POST(self) -> None:
        path = urlparse(self.path).path
        if path != "/api/analyze":
            self._send_json(404, {"status": "ERROR", "message": "ไม่พบ API ที่ระบุ"})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > 1_000_000:
                raise ValidationError("ต้องส่ง JSON body สำหรับการคำนวณ")
            raw = self.rfile.read(length).decode("utf-8")
            payload = json.loads(raw)
            if not isinstance(payload, dict):
                raise ValidationError("Input ต้องเป็น JSON object")
            result = solve_qpoint(payload)
            self._send_json(200, result)
        except (ValidationError, ValueError, KeyError, TypeError, UnicodeDecodeError) as exc:
            self._send_json(400, {"status": "ERROR", "message": str(exc)})


def make_server(host: str = "127.0.0.1", port: int = 8000) -> ThreadingHTTPServer:
    return ThreadingHTTPServer((host, port), Lab06Handler)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Lab 06 FET Bias & Q-Point Analyzer Web UI")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args(argv)
    server = make_server(args.host, args.port)
    print(f"Lab 06 FET Analyzer: http://{args.host}:{server.server_address[1]}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nปิดเซิร์ฟเวอร์แล้ว")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
