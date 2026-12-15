"""N-channel JFET transfer characteristic (Step 5)."""

import math

from validation import ValidationError, validate_transfer_params


def transfer_current(idss_ma: float, vp_v: float, vgs_v: float) -> float:
    """Return ID in mA for a given VGS in V, or 0 below pinch-off."""
    params = validate_transfer_params(idss_ma, vp_v)
    if not math.isfinite(vgs_v):
        raise ValidationError("VGS must be a finite value in V")
    if vgs_v <= vp_v:
        return 0.0
    if vgs_v > 0:
        raise ValidationError("VGS must be in the range VP <= VGS <= 0")
    return params["idss_ma"] * (1.0 - vgs_v / params["vp_v"]) ** 2


def generate_transfer_curve(
    idss_ma: float, vp_v: float, steps: int = 41
) -> list[dict[str, float]]:
    """Sample ID(VGS) from VP to 0 inclusive."""
    validate_transfer_params(idss_ma, vp_v)
    if steps < 2:
        raise ValidationError("steps must be at least 2")
    curve: list[dict[str, float]] = []
    for index in range(steps):
        vgs_v = vp_v + (0.0 - vp_v) * index / (steps - 1)
        curve.append(
            {"vgs_v": vgs_v, "id_ma": transfer_current(idss_ma, vp_v, vgs_v)}
        )
    return curve
