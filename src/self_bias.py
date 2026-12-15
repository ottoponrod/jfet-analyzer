"""N-channel JFET self-bias Q-point solver (Step 6)."""

from jfet_model import transfer_current
from validation import (
    ValidationError,
    validate_bias_params,
    validate_transfer_params,
)


def solve_self_bias(
    vdd_v: float,
    rd_kohm: float,
    rs_kohm: float,
    idss_ma: float,
    vp_v: float,
    tolerance_ma: float = 1e-6,
) -> dict[str, float | str]:
    """Solve VGS = -ID*RS with Shockley and return the physical Q-point."""
    bias = validate_bias_params(vdd_v, rd_kohm, rs_kohm)
    validate_transfer_params(idss_ma, vp_v)
    vdd = bias["vdd_v"]
    rd = bias["rd_kohm"]
    rs = bias["rs_kohm"]

    def residual(vgs_v: float) -> float:
        return transfer_current(idss_ma, vp_v, vgs_v) - (-vgs_v / rs)

    low, high = vp_v, 0.0
    if residual(low) >= 0 or residual(high) <= 0:
        raise ValidationError("Self-bias equation has no physical bracket")

    for _ in range(200):
        if (high - low) / rs <= tolerance_ma:
            break
        mid = (low + high) / 2.0
        value = residual(mid)
        if value == 0:
            break
        if value < 0:
            low = mid
        else:
            high = mid

    idq_ma = -(low + high) / (2.0 * rs)
    vgsq_v = -idq_ma * rs
    vd_v = vdd - idq_ma * rd
    vs_v = idq_ma * rs
    vdsq_v = vdd - idq_ma * (rd + rs)

    if vdsq_v >= vgsq_v - vp_v:
        status = "VALID"
        message = "Saturation OK: VDS >= VGS - VP"
    else:
        status = "WARNING"
        message = "Model not applicable: VDS < VGS - VP"

    return {
        "idq_ma": idq_ma,
        "vgsq_v": vgsq_v,
        "vd_v": vd_v,
        "vs_v": vs_v,
        "vdsq_v": vdsq_v,
        "status": status,
        "message": message,
    }


def build_self_bias_line(
    idss_ma: float, vp_v: float, rs_kohm: float
) -> list[dict[str, float]]:
    """Return two points for ID = -VGS/RS, clipped at IDSS or VP."""
    validate_bias_params(1.0, 1.0, rs_kohm)
    validate_transfer_params(idss_ma, vp_v)
    vgs_end = max(vp_v, -idss_ma * rs_kohm)
    return [
        {"vgs_v": 0.0, "id_ma": 0.0},
        {"vgs_v": vgs_end, "id_ma": -vgs_end / rs_kohm},
    ]
