"""Generic N-channel FET bias Q-point solver (Lab 06 Task 2)."""

import math

from cases import CASES, case_id_for, get_case
from fet_model import (
    cutoff_bound,
    region_margin,
    sample_transfer,
    transfer_current,
    validate_device_params,
)
from validation import ValidationError

BIAS_METHODS = ("fixed", "self", "divider", "feedback")

PARAM_KEYS = (
    "vdd_v", "rd_kohm", "rs_kohm", "rg_kohm", "r1_kohm", "r2_kohm", "vg_v",
    "idss_ma", "vp_v", "vt_v", "k_ma_per_v2",
)

BIAS_LABELS = {
    "fixed": "Fixed Bias (VGG/Gate Supply, Source ลงกราวด์)",
    "self": "Self-Bias (Gate ลงกราวด์, VGS = −ID·RS)",
    "divider": "Voltage-Divider Bias (R1/R2 + RS)",
    "feedback": "Drain-to-Gate Feedback Bias (Gate ต่อ Drain ผ่าน RG, IG≈0)",
}

DEVICE_LABELS = {"jfet": "JFET", "dmosfet": "d-MOSFET", "emosfet": "e-MOSFET"}


def _finite(value, name: str) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValidationError(f"{name} ต้องเป็นตัวเลขที่เป็นค่าจำกัด (ไม่ใช่ NaN/Infinity)") from None
    if not math.isfinite(number):
        raise ValidationError(f"{name} ต้องเป็นตัวเลขที่เป็นค่าจำกัด (ไม่ใช่ NaN/Infinity)")
    return number


def validate_request(request: dict) -> dict:
    """Merge preset + overrides and validate all electrical/circuit constraints."""
    if not isinstance(request, dict):
        raise ValidationError("Input ต้องเป็น object")

    case_id = request.get("case")
    if case_id is not None:
        if case_id not in CASES:
            raise ValidationError("ไม่พบเคสที่ระบุ (ต้องเป็น EE01–EE09)")
        preset = get_case(case_id)
        for key in ("device", "bias"):
            if key in request and request[key] is not None and request[key] != preset[key]:
                raise ValidationError(f"{key} ไม่ตรงกับเคส {case_id}")
        merged = dict(preset["params"])
    else:
        device = request.get("device")
        bias = request.get("bias")
        if device is None or bias is None:
            raise ValidationError("ต้องระบุ case หรือ device และ bias")
        try:
            case_id = case_id_for(device, bias)
        except ValidationError:
            raise ValidationError("คู่ device/bias นี้ไม่รองรับใน Lab 06") from None
        preset = get_case(case_id)
        merged = dict(preset["params"])

    for key in PARAM_KEYS:
        if key in request and request[key] is not None:
            merged[key] = request[key]
    normalized = {key: _finite(merged.get(key, 0.0), key) for key in PARAM_KEYS}

    device = preset["device"]
    bias = preset["bias"]
    if (device, bias) not in {(entry["device"], entry["bias"]) for entry in CASES.values()}:
        raise ValidationError("คู่ device/bias นี้ไม่รองรับใน Lab 06")

    if normalized["vdd_v"] <= 0:
        raise ValidationError("VDD must be a finite positive value in V")
    if normalized["rd_kohm"] <= 0:
        raise ValidationError("RD must be a finite positive value in kΩ")
    rs = normalized["rs_kohm"]
    if rs < 0:
        raise ValidationError("RS ต้องไม่ติดลบ (kΩ)")
    if bias in ("fixed", "feedback") and rs != 0:
        raise ValidationError("RS ต้องเป็น 0 สำหรับวงจร Fixed/Feedback (Source ลงกราวด์)")
    if bias == "self" and rs <= 0:
        raise ValidationError("RS ต้องมากกว่า 0 สำหรับวงจร Self-Bias (kΩ)")
    if bias == "divider" and (normalized["r1_kohm"] <= 0 or normalized["r2_kohm"] <= 0):
        raise ValidationError("R1 และ R2 ต้องมากกว่า 0 สำหรับวงจร Voltage Divider (kΩ)")
    if bias == "feedback" and normalized["rg_kohm"] <= 0:
        raise ValidationError("RG ต้องมากกว่า 0 สำหรับวงจร Drain-to-Gate Feedback (kΩ)")
    if device == "jfet" and bias == "fixed" and normalized["vg_v"] > 0:
        raise ValidationError("JFET VGS > 0 is outside the N-channel Shockley model")

    if device == "emosfet":
        validate_device_params(
            device,
            vt_v=normalized["vt_v"],
            k_ma_per_v2=normalized["k_ma_per_v2"],
        )
    else:
        validate_device_params(
            device,
            idss_ma=normalized["idss_ma"],
            vp_v=normalized["vp_v"],
        )

    return {"case": case_id, "device": device, "bias": bias, **normalized}


def bias_relation(request: dict) -> tuple[float, float]:
    """Return (A, B) for the circuit bias relation VGS = A - B*ID."""
    bias = request["bias"]
    vdd = request["vdd_v"]
    rd = request["rd_kohm"]
    rs = request["rs_kohm"]
    if bias == "fixed":
        return request["vg_v"], 0.0
    if bias == "self":
        return 0.0, rs
    if bias == "divider":
        return vdd * request["r2_kohm"] / (request["r1_kohm"] + request["r2_kohm"]), rs
    if bias == "feedback":
        return vdd, rd
    raise ValidationError("วิธีไบอัสไม่รองรับ")


def _device_equation(device: str) -> str:
    if device == "emosfet":
        return "ID = K(VGS − VT)² (Square-law, VGS > VT; VGS ≤ VT → Cutoff)"
    return "ID = IDSS(1 − VGS/VP)² (Shockley)"


def _bias_equation(request: dict, a: float, b: float) -> str:
    bias = request["bias"]
    if bias == "fixed":
        return f"VGS = VG = {a:.3f} V"
    if bias == "self":
        return f"VGS = −ID·RS; ID = ({a:.3f} − VGS)/{b:.3f}"
    if bias == "divider":
        return (
            f"VG = VDD·R2/(R1+R2) = {a:.3f} V; "
            f"VGS = VG − ID·RS; ID = ({a:.3f} − VGS)/{b:.3f}"
        )
    return (
        f"IG≈0 → VG ≈ VD = VDD − ID·RD; "
        f"VGS = {a:.3f} − {b:.3f}·ID; ID = ({a:.3f} − VGS)/{b:.3f}"
    )


def _substitution(request: dict) -> str:
    parts = [f"VDD={request['vdd_v']:.3f} V", f"RD={request['rd_kohm']:.3f} kΩ", f"RS={request['rs_kohm']:.3f} kΩ"]
    bias = request["bias"]
    if bias == "fixed":
        parts.append(f"VG={request['vg_v']:.3f} V")
    if bias == "divider":
        parts.extend([f"R1={request['r1_kohm']:.3f} kΩ", f"R2={request['r2_kohm']:.3f} kΩ"])
    if bias == "feedback":
        parts.append(f"RG={request['rg_kohm']:.3f} kΩ (IG≈0)")
    if request["device"] == "emosfet":
        parts.extend([f"VT={request['vt_v']:.3f} V", f"K={request['k_ma_per_v2']:.3f} mA/V²"])
    else:
        parts.extend([f"IDSS={request['idss_ma']:.3f} mA", f"VP={request['vp_v']:.3f} V"])
    return ", ".join(parts)


def _find_rejected_root(request: dict, a: float, b: float, idq: float):
    """Analytic second root of the quadratic intersection, with physical rejection reason."""
    if b == 0:
        return None
    bound = cutoff_bound(request["device"], request)
    if request["device"] == "emosfet":
        u = a - bound
        qa, qb, qc = request["k_ma_per_v2"] * b * b, -(2 * request["k_ma_per_v2"] * u * b + 1.0), request["k_ma_per_v2"] * u * u
        symbol = "VT"
    else:
        idss, vp = request["idss_ma"], request["vp_v"]
        u, c = 1.0 - a / vp, b / vp
        qa, qb, qc = idss * c * c, 2.0 * idss * u * c - 1.0, idss * u * u
        symbol = "VP"
    disc = qb * qb - 4 * qa * qc
    if disc < 0 or qa == 0:
        return None
    roots = [(-qb - math.sqrt(disc)) / (2 * qa), (-qb + math.sqrt(disc)) / (2 * qa)]
    other = max(roots, key=lambda r: abs(r - idq))
    if abs(other - idq) < 1e-3:
        return None
    vgs = a - b * other
    if vgs <= bound + 1e-9:
        reason = f"รากนี้ให้ VGS={vgs:.3f} V ≤ {symbol}={bound:.3f} V จึงอยู่นอกโดเมนนำกระแสของแบบจำลอง"
    else:
        reason = f"รากนี้ให้ VGS={vgs:.3f} V ซึ่งไม่สอดคล้องกับสภาวะนำกระแสที่แบบจำลองรองรับ"
    return {"id_ma": other, "vgs_v": vgs, "reason": reason}


def _graph_data(request: dict, a: float, b: float, idq: float, vgsq: float):
    device = request["device"]
    bound = cutoff_bound(device, request)
    vgs_min = bound
    vgs_max = 0.0 if device == "jfet" else max(bound + 2.0, a + 1.0)
    transfer = sample_transfer(device, request, vgs_min, vgs_max, steps=121)

    vgs_hi = min(a, 0.0) if device == "jfet" else a
    if b == 0:
        id_top = max(max(pt["id_ma"] for pt in transfer), idq * 1.2, 1.0)
        bias_line = [{"vgs_v": vgs_hi, "id_ma": 0.0}, {"vgs_v": vgs_hi, "id_ma": id_top}]
    else:
        vgs_lo = min(vgs_min, vgs_hi - 1.0)
        bias_line = [
            {"vgs_v": vgs_lo, "id_ma": (a - vgs_lo) / b},
            {"vgs_v": vgs_hi, "id_ma": max(0.0, (a - vgs_hi) / b)},
        ]

    total_r = request["rd_kohm"] + request["rs_kohm"]
    drain_load_line = [
        {"vds_v": 0.0, "id_ma": request["vdd_v"] / total_r},
        {"vds_v": request["vdd_v"], "id_ma": 0.0},
    ]
    return transfer, bias_line, drain_load_line


def solve_qpoint(request: dict) -> dict:
    """Solve the physical DC Q-point and build all results/graphs from current inputs."""
    req = validate_request(request)
    device, bias, case_id = req["device"], req["bias"], req["case"]
    vdd, rd, rs = req["vdd_v"], req["rd_kohm"], req["rs_kohm"]
    a, b = bias_relation(req)
    bound = cutoff_bound(device, req)

    if device == "jfet" and b == 0.0 and a > 0.0:
        raise ValidationError("JFET VGS > 0 is outside the N-channel Shockley model")

    equation = f"{_device_equation(device)}  |  {_bias_equation(req, a, b)}"
    substitution = _substitution(req)
    status = None
    model_valid = False
    message = ""
    explanation = ""

    if a <= bound:
        idq = 0.0
        vgsq = a
        status = "CUTOFF"
        model_valid = True
        message = "Cutoff: VGS ≤ " + ("VT" if device == "emosfet" else "VP") + " → ID = 0"
        explanation = (
            f"VGSQ={vgsq:.3f} V ≤ {('VT' if device == 'emosfet' else 'VP')}={bound:.3f} V "
            f"ทำให้อุปกรณ์ปิด (Cutoff) กระแส IDQ=0.000 mA และไม่มีแรงดันตกบน RD/RS "
            f"จึง VDSQ=VDD={vdd:.3f} V; ใช้สมการ Cutoff ไม่นำ Shockley หรือ Square-law มาแทน"
        )
        rejected = None
    else:
        if b == 0.0:
            idq = transfer_current(device, req, a)
        else:
            id_hi = (a - bound) / b

            def residual(current_ma: float) -> float:
                return transfer_current(device, req, a - b * current_ma) - current_ma

            # JFET อนุญาตเฉพาะ VGS <= 0 จึงเริ่ม bisection ที่ ID = A/B (จุดที่ VGS = 0)
            low = max(0.0, a / b) if device == "jfet" else 0.0
            high = id_hi
            if low >= high:
                raise ValidationError("ไม่มี Physical Root ในโดเมนของแบบจำลอง")
            f_low = residual(low)
            if f_low <= 0 or residual(high) >= 0:
                raise ValidationError("ไม่มี Physical Root ในโดเมนของแบบจำลอง")
            for _ in range(200):
                mid = (low + high) / 2.0
                f_mid = residual(mid)
                if f_low * f_mid <= 0:
                    high = mid
                else:
                    low, f_low = mid, f_mid
                if high - low <= 1e-10:
                    break
            idq = (low + high) / 2.0
        vgsq = a - b * idq
        rejected = _find_rejected_root(req, a, b, idq)

    vs = idq * rs
    vd = vdd - idq * rd
    vds = vdd - idq * (rd + rs)
    vg = vgsq + vs
    margin = region_margin(device, req, vgsq, vds)
    sat_term = "VGS − VT" if device == "emosfet" else "VGS − VP"

    if status != "CUTOFF":
        if margin >= -1e-9 and vds >= -1e-9:
            status = "VALID"
            model_valid = True
            message = f"Saturation OK: VDS >= {sat_term}"
            explanation = (
                f"จุดตัดของ Device Transfer กับ Bias Line อยู่ที่ (VGSQ={vgsq:.3f} V, IDQ={idq:.3f} mA) "
                f"และ VDSQ={vds:.3f} V ≥ {sat_term}={vgsq - bound:.3f} V "
                f"(margin={margin:.3f} V) จึงอยู่ในสภาวะ Saturation ที่แบบจำลองใช้ได้"
            )
        else:
            status = "WARNING"
            model_valid = False
            message = f"Model not applicable: VDS < {sat_term}"
            explanation = (
                f"แม้สมการอุปกรณ์กับ Bias Line จะตัดกันที่ IDQ={idq:.3f} mA, VGSQ={vgsq:.3f} V "
                f"แต่ VDSQ={vds:.3f} V < {sat_term}={vgsq - bound:.3f} V (ขาด {-margin:.3f} V) "
                f"อุปกรณ์จึงเข้าสู่โหมด Triode/Ohmic หรือแหล่งจ่ายไม่เพียงพอ "
                f"สมการ {'Square-law' if device == 'emosfet' else 'Shockley'} แบบ Saturation ใช้ยืนยัน Q นี้ไม่ได้ "
                f"ห้ามประกาศว่าเป็นจุดทำงานที่ใช้ได้จริง"
            )

    transfer_curve, bias_line, drain_load_line = _graph_data(req, a, b, idq, vgsq)

    return {
        "case": case_id,
        "device": device,
        "device_label": DEVICE_LABELS[device],
        "bias": bias,
        "bias_label": BIAS_LABELS[bias],
        "status": status,
        "model_valid": model_valid,
        "message": message,
        "equation": equation,
        "substitution": substitution,
        "explanation_th": explanation,
        "q": {
            "idq_ma": idq,
            "vgsq_v": vgsq,
            "vdsq_v": vds,
            "vg_v": vg,
            "vs_v": vs,
            "vd_v": vd,
        },
        "rejected_root": rejected,
        "transfer_curve": transfer_curve,
        "bias_line": bias_line,
        "drain_load_line": drain_load_line,
    }
