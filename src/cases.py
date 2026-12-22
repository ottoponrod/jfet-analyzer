"""EE01-EE09 reference presets for Lab 06 (units: V, kOhm, mA, mA/V^2)."""

from copy import deepcopy

CASES: dict[str, dict] = {
    "EE01": {
        "case": "EE01",
        "device": "jfet",
        "bias": "fixed",
        "title": "JFET Fixed Bias",
        "params": {
            "vdd_v": 15.0, "rd_kohm": 2.0, "rs_kohm": 0.0, "vg_v": -2.0,
            "idss_ma": 8.0, "vp_v": -4.0,
        },
        "units": {
            "vdd_v": "V", "rd_kohm": "kΩ", "rs_kohm": "kΩ", "vg_v": "V",
            "idss_ma": "mA", "vp_v": "V",
        },
    },
    "EE02": {
        "case": "EE02",
        "device": "jfet",
        "bias": "self",
        "title": "JFET Self-Bias",
        "params": {
            "vdd_v": 15.0, "rd_kohm": 2.0, "rs_kohm": 1.0,
            "idss_ma": 8.0, "vp_v": -4.0,
        },
        "units": {"vdd_v": "V", "rd_kohm": "kΩ", "rs_kohm": "kΩ", "idss_ma": "mA", "vp_v": "V"},
    },
    "EE03": {
        "case": "EE03",
        "device": "jfet",
        "bias": "divider",
        "title": "JFET Voltage-Divider Bias",
        "params": {
            "vdd_v": 15.0, "rd_kohm": 1.0, "rs_kohm": 1.0,
            "r1_kohm": 400.0, "r2_kohm": 100.0,
            "idss_ma": 8.0, "vp_v": -4.0,
        },
        "units": {
            "vdd_v": "V", "rd_kohm": "kΩ", "rs_kohm": "kΩ",
            "r1_kohm": "kΩ", "r2_kohm": "kΩ", "idss_ma": "mA", "vp_v": "V",
        },
    },
    "EE04": {
        "case": "EE04",
        "device": "dmosfet",
        "bias": "fixed",
        "title": "d-MOSFET Fixed Bias (VGS ≥ 0)",
        "params": {
            "vdd_v": 15.0, "rd_kohm": 0.5, "rs_kohm": 0.0, "vg_v": 1.0,
            "idss_ma": 8.0, "vp_v": -4.0,
        },
        "units": {
            "vdd_v": "V", "rd_kohm": "kΩ", "rs_kohm": "kΩ", "vg_v": "V",
            "idss_ma": "mA", "vp_v": "V",
        },
    },
    "EE05": {
        "case": "EE05",
        "device": "dmosfet",
        "bias": "self",
        "title": "d-MOSFET Self-Bias",
        "params": {
            "vdd_v": 15.0, "rd_kohm": 0.5, "rs_kohm": 0.4,
            "idss_ma": 8.0, "vp_v": -4.0,
        },
        "units": {"vdd_v": "V", "rd_kohm": "kΩ", "rs_kohm": "kΩ", "idss_ma": "mA", "vp_v": "V"},
    },
    "EE06": {
        "case": "EE06",
        "device": "dmosfet",
        "bias": "divider",
        "title": "d-MOSFET Voltage-Divider Bias",
        "params": {
            "vdd_v": 15.0, "rd_kohm": 0.5, "rs_kohm": 0.2,
            "r1_kohm": 400.0, "r2_kohm": 100.0,
            "idss_ma": 8.0, "vp_v": -4.0,
        },
        "units": {
            "vdd_v": "V", "rd_kohm": "kΩ", "rs_kohm": "kΩ",
            "r1_kohm": "kΩ", "r2_kohm": "kΩ", "idss_ma": "mA", "vp_v": "V",
        },
    },
    "EE07": {
        "case": "EE07",
        "device": "emosfet",
        "bias": "fixed",
        "title": "e-MOSFET Fixed Bias",
        "params": {
            "vdd_v": 15.0, "rd_kohm": 2.0, "rs_kohm": 0.0, "vg_v": 4.0,
            "vt_v": 2.0, "k_ma_per_v2": 1.0,
        },
        "units": {
            "vdd_v": "V", "rd_kohm": "kΩ", "rs_kohm": "kΩ", "vg_v": "V",
            "vt_v": "V", "k_ma_per_v2": "mA/V²",
        },
    },
    "EE08": {
        "case": "EE08",
        "device": "emosfet",
        "bias": "divider",
        "title": "e-MOSFET Voltage-Divider Bias",
        "params": {
            "vdd_v": 15.0, "rd_kohm": 2.0, "rs_kohm": 0.5,
            "r1_kohm": 200.0, "r2_kohm": 100.0,
            "vt_v": 2.0, "k_ma_per_v2": 0.5,
        },
        "units": {
            "vdd_v": "V", "rd_kohm": "kΩ", "rs_kohm": "kΩ",
            "r1_kohm": "kΩ", "r2_kohm": "kΩ", "vt_v": "V", "k_ma_per_v2": "mA/V²",
        },
    },
    "EE09": {
        "case": "EE09",
        "device": "emosfet",
        "bias": "feedback",
        "title": "e-MOSFET Drain-to-Gate Feedback Bias",
        "params": {
            "vdd_v": 12.0, "rd_kohm": 2.0, "rs_kohm": 0.0, "rg_kohm": 100.0,
            "vt_v": 2.0, "k_ma_per_v2": 1.0,
        },
        "units": {
            "vdd_v": "V", "rd_kohm": "kΩ", "rs_kohm": "kΩ", "rg_kohm": "kΩ",
            "vt_v": "V", "k_ma_per_v2": "mA/V²",
        },
    },
}

SUPPORTED_PAIRS: frozenset[tuple[str, str]] = frozenset(
    (entry["device"], entry["bias"]) for entry in CASES.values()
)


def get_case(case_id: str) -> dict:
    """Return a deep copy of the preset for one EE case."""
    if case_id not in CASES:
        from validation import ValidationError
        raise ValidationError(f"ไม่พบเคส {case_id} (ต้องเป็น EE01–EE09)")
    return deepcopy(CASES[case_id])


def case_id_for(device: str, bias: str) -> str:
    """Return the EE case id for a supported (device, bias) pair."""
    for cid, entry in CASES.items():
        if entry["device"] == device and entry["bias"] == bias:
            return cid
    from validation import ValidationError
    raise ValidationError("คู่ device/bias นี้ไม่รองรับใน Lab 06")
