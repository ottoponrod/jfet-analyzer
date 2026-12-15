"""Command-line entry point for the JFET transfer and self-bias analysis."""

import argparse
from pathlib import Path

from jfet_model import generate_transfer_curve
from report import format_result, save_transfer_plot
from self_bias import build_self_bias_line, solve_self_bias
from validation import ValidationError


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Generate ID (mA) vs VGS (V) with a JFET self-bias Q-point."
    )
    parser.add_argument("--vdd", type=float, default=15.0, help="VDD in V (must be > 0)")
    parser.add_argument("--rd", type=float, default=2.0, help="RD in kΩ (must be > 0)")
    parser.add_argument("--rs", type=float, default=1.0, help="RS in kΩ (must be > 0)")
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
        result = solve_self_bias(
            args.vdd, args.rd, args.rs, args.idss, args.vp
        )
        curve = generate_transfer_curve(args.idss, args.vp, args.steps)
        load_line = build_self_bias_line(args.idss, args.vp, args.rs)
        output = save_transfer_plot(
            curve, args.output, qpoint=result, load_line=load_line
        )
    except ValidationError as exc:
        print(f"ERROR: {exc}")
        return 2

    print("VGS (V)    ID (mA)")
    print("-------------------")
    for row in (curve[0], curve[-1]):
        print(f"{row['vgs_v']:9.3f} {row['id_ma']:9.3f}")
    print(format_result(result))
    print(f"Plot saved: {output}")
    return 0 if result["status"] == "VALID" else 1


if __name__ == "__main__":
    raise SystemExit(main())
