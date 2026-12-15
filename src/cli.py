"""Command-line entry point for the Step 5 transfer characteristic."""

import argparse
from pathlib import Path

from jfet_model import generate_transfer_curve
from report import save_transfer_plot
from validation import ValidationError


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Generate the JFET transfer characteristic ID (mA) vs VGS (V)."
    )
    parser.add_argument("--idss", type=float, default=8.0, help="IDSS in mA (must be > 0)")
    parser.add_argument("--vp", type=float, default=-4.0, help="VP in V (must be < 0)")
    parser.add_argument(
        "--steps", type=int, default=41, help="number of sweep points (>= 2)"
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("outputs/transfer_curve.png"),
        help="output PNG path",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    try:
        curve = generate_transfer_curve(args.idss, args.vp, args.steps)
        output = save_transfer_plot(curve, args.output)
    except ValidationError as exc:
        print(f"ERROR: {exc}")
        return 2

    print("VGS (V)    ID (mA)")
    print("-------------------")
    for row in (curve[0], curve[-1]):
        print(f"{row['vgs_v']:9.3f} {row['id_ma']:9.3f}")
    print(f"Plot saved: {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
