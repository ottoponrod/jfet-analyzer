"""Entry point: python app.py → Lab 06 FET Bias & Q-Point Analyzer Web UI."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from web_server import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
