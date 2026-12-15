"""N-channel JFET transfer characteristic (Step 5)."""

from validation import ValidationError, validate_transfer_params


def transfer_current(idss_ma: float, vp_v: float, vgs_v: float) -> float:
    """Return ID in mA for a given VGS in V, or 0 below pinch-off."""
    params = validate_transfer_params(idss_ma, vp_v)
    if vgs_v <= vp_v:
        return 0.0
    if vgs_v > 0:
        raise ValidationError("VGS must be in the range VP <= VGS <= 0")
    return params["idss_ma"] * (1.0 - vgs_v / params["vp_v"]) ** 2
