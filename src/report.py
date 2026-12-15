"""Plotting helpers for the Step 5 transfer characteristic."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402


def save_transfer_plot(
    curve: list[dict[str, float]], path: str | Path
) -> Path:
    """Save ID (mA) vs VGS (V) with exact axis labels and return the path."""
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)

    vgs_v = [row["vgs_v"] for row in curve]
    id_ma = [row["id_ma"] for row in curve]
    idss_ma = curve[-1]["id_ma"]
    vp_v = curve[0]["vgs_v"]

    fig, ax = plt.subplots()
    ax.plot(vgs_v, id_ma, marker="o", markersize=3, linewidth=1.5)
    ax.set_xlabel("VGS (V)")
    ax.set_ylabel("ID (mA)")
    ax.set_title(
        f"JFET Transfer Characteristic (IDSS={idss_ma:g} mA, VP={vp_v:g} V)"
    )
    ax.grid(True, linestyle="--", alpha=0.5)
    fig.tight_layout()
    fig.savefig(out)
    plt.close(fig)
    return out
