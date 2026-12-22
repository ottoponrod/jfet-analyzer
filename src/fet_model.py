"""N-channel FET transfer models for JFET, d-MOSFET and e-MOSFET (Lab 06)."""

import math

from validation import ValidationError, validate_transfer_params

DEVICE_FAMILIES = ("jfet", "dmosfet", "emosfet")


def validate_device_params(
    device: str,
    idss_ma: float | None = None,
    vp_v: float | None = None,
    vt_v: float | None = None,
    k_ma_per_v2: float | None = None,
) -> dict[str, float]:
    """Return validated device parameters in mA / V / mA/V^2 units."""
    if device not in DEVICE_FAMILIES:
        raise ValidationError("device must be one of jfet, dmosfet, emosfet")
    if device in ("jfet", "dmosfet"):
        if idss_ma is None:
            raise ValidationError("IDSS must be a finite positive value in mA")
        if vp_v is None:
            raise ValidationError("VP must be a finite negative value in V")
        return validate_transfer_params(float(idss_ma), float(vp_v))

    if vt_v is None or not math.isfinite(float(vt_v)) or float(vt_v) <= 0:
        raise ValidationError("VT must be a finite positive value in V")
    if k_ma_per_v2 is None or not math.isfinite(float(k_ma_per_v2)) or float(k_ma_per_v2) <= 0:
        raise ValidationError("K must be a finite positive value in mA/V^2")
    return {"vt_v": float(vt_v), "k_ma_per_v2": float(k_ma_per_v2)}


def cutoff_bound(device: str, params: dict[str, float]) -> float:
    """Return the VGS threshold below which the device is in cutoff."""
    if device not in DEVICE_FAMILIES:
        raise ValidationError("device must be one of jfet, dmosfet, emosfet")
    return float(params["vt_v"]) if device == "emosfet" else float(params["vp_v"])


def transfer_current(device: str, params: dict[str, float], vgs_v: float) -> float:
    """Return drain current in mA at VGS using the N-channel DC model."""
    if not math.isfinite(vgs_v):
        raise ValidationError("VGS must be a finite value in V")
    bound = cutoff_bound(device, params)
    if device == "emosfet":
        validate_device_params(device, vt_v=params["vt_v"], k_ma_per_v2=params["k_ma_per_v2"])
        if vgs_v <= bound:
            return 0.0
        return float(params["k_ma_per_v2"]) * (vgs_v - bound) ** 2

    validate_device_params(device, idss_ma=params["idss_ma"], vp_v=params["vp_v"])
    if device == "jfet" and vgs_v > 0.0:
        raise ValidationError("JFET VGS > 0 is outside the N-channel Shockley model")
    if vgs_v <= bound:
        return 0.0
    return float(params["idss_ma"]) * (1.0 - vgs_v / bound) ** 2


def region_margin(device: str, params: dict[str, float], vgs_v: float, vds_v: float) -> float:
    """Return VDS - (VGS - VP) or VDS - (VGS - VT); >= 0 means saturation."""
    return float(vds_v) - (float(vgs_v) - cutoff_bound(device, params))


def sample_transfer(
    device: str,
    params: dict[str, float],
    vgs_min: float,
    vgs_max: float,
    steps: int = 121,
) -> list[dict[str, float]]:
    """Return evenly spaced (VGS, ID) points for the transfer characteristic."""
    if steps < 2 or not all(math.isfinite(x) for x in (vgs_min, vgs_max)) or vgs_min > vgs_max:
        raise ValidationError("Transfer sampling range is invalid")
    return [
        {
            "vgs_v": vgs_min + (vgs_max - vgs_min) * i / (steps - 1),
            "id_ma": transfer_current(device, params, vgs_min + (vgs_max - vgs_min) * i / (steps - 1)),
        }
        for i in range(steps)
    ]
