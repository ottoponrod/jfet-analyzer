"""Plotting helpers for the Step 5 transfer characteristic."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402


def save_transfer_plot(
    curve: list[dict[str, float]],
    path: str | Path,
    qpoint: dict | None = None,
    load_line: list[dict[str, float]] | None = None,
) -> Path:
    """Save ID (mA) vs VGS (V), optionally with Q-point and self-bias line."""
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)

    vgs_v = [row["vgs_v"] for row in curve]
    id_ma = [row["id_ma"] for row in curve]
    idss_ma = curve[-1]["id_ma"]
    vp_v = curve[0]["vgs_v"]

    fig, ax = plt.subplots()
    ax.plot(vgs_v, id_ma, marker="o", markersize=3, linewidth=1.5)
    if load_line:
        ax.plot(
            [row["vgs_v"] for row in load_line],
            [row["id_ma"] for row in load_line],
            linestyle="--",
            linewidth=1.5,
            label="Self-bias load line",
        )
    if qpoint is not None:
        ax.plot(
            [qpoint["vgsq_v"]],
            [qpoint["idq_ma"]],
            marker="o",
            markersize=8,
            color="tab:red",
            linestyle="None",
            label="Q-point",
        )
    ax.set_xlabel("VGS (V)")
    ax.set_ylabel("ID (mA)")
    ax.set_title(
        f"JFET Transfer Characteristic (IDSS={idss_ma:g} mA, VP={vp_v:g} V)"
    )
    ax.grid(True, linestyle="--", alpha=0.5)
    if qpoint is not None or load_line is not None:
        ax.legend()
    fig.tight_layout()
    fig.savefig(out)
    plt.close(fig)
    return out


def format_result(result: dict[str, float | str]) -> str:
    """Format a self-bias result with units and status, 3 decimals for values."""
    return "\n".join(
        [
            f"IDQ (mA): {result['idq_ma']:.3f}",
            f"VGSQ (V): {result['vgsq_v']:.3f}",
            f"VD (V): {result['vd_v']:.3f}",
            f"VS (V): {result['vs_v']:.3f}",
            f"VDSQ (V): {result['vdsq_v']:.3f}",
            f"status: {result['status']}",
            f"message: {result['message']}",
        ]
    )
