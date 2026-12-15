"""Parameter validation for the JFET transfer model."""

import math


class ValidationError(ValueError):
    """Raised when a JFET parameter is outside its physical range."""


def validate_transfer_params(idss_ma: float, vp_v: float) -> dict[str, float]:
    """Return validated transfer parameters or raise ValidationError."""
    if not math.isfinite(idss_ma) or idss_ma <= 0:
        raise ValidationError("IDSS must be a finite positive value in mA")
    if not math.isfinite(vp_v) or vp_v >= 0:
        raise ValidationError("VP must be a finite negative value in V")
    return {"idss_ma": idss_ma, "vp_v": vp_v}
