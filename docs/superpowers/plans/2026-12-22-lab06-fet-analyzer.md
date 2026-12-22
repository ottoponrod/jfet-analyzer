# Lab 06 FET Bias & Q-Point Analyzer Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** ต่อยอด repo `jfet-analyzer` จาก Lab 05 เป็น Web UI ที่วิเคราะห์ DC Q-point ของ `JFET / d-MOSFET / e-MOSFET` ครบ 9 เคส `EE01–EE09` พร้อมกราฟ 2 แกนแยก Schematic และหลักฐาน ER-01..ER-06

**Architecture:** คงโมดูล Lab 05 เดิมไว้ทั้งหมด แล้วเพิ่มชั้นคำนวณกลาง (`src/fet_model.py`, `src/cases.py`, `src/bias_solver.py`) ที่เป็นแหล่งความจริงเดียวของสมการ/ตัวเลข/สถานะ ฝั่ง `src/web_server.py` (Python stdlib `http.server`) ทำหน้าที่แปลง JSON ↔ เรียก solver ส่วน `web/index.html|styles.css|app.js` แสดงผลและวาด SVG จาก JSON โดยไม่คำนวณสมการไฟฟ้าเอง

**Tech Stack:** Python 3.13 Standard Library (`unittest`, `http.server`, `json`, `math`), HTML/CSS/vanilla JavaScript + inline SVG, `matplotlib`/`PIL` สำหรับแคปหลักฐานเท่านั้น (ไม่เพิ่ม dependency ใหม่)

**Spec:** `docs/superpowers/specs/2026-12-22-lab06-fet-qpoint-analyzer-design.md` (อนุมัติโดยผู้ใช้แล้ว 2026-12-22) และใบงาน `C:\Users\B6809737\Downloads\Lab06_FET_AI_Development_2-2569.html`

## Global Constraints

- หน่วยคงที่ `mA / kΩ / V` (`mA·kΩ = V`); `K` ของ e-MOSFET ใน `mA/V²`; แสดงผลทศนิยม 3 ตำแหน่ง
- `IDSS > 0`, `VP < 0` (`VP = VGS(off)`), `K > 0`, `VT > 0`, `VDD > 0`, `RD > 0`, `R1 > 0`, `R2 > 0`, `RG > 0`
- คู่ device×bias ที่รองรับมีเพียง 9 แบบตาม `EE01–EE09`; `case` ต้องตรงกับ `device`/`bias` ไม่งั้น ERROR (HTTP 400)
- ข้อจำกัดวงจร: Fixed/Feedback บังคับ `RS=0`; Self บังคับ `RS>0`; Divider อนุญาต `RS≥0`
- JFET ห้าม `VGS > 0` → ERROR; d-MOSFET อนุญาต `VGS ≥ 0`; `VGS ≤ VP` → CUTOFF; e-MOSFET `VGS ≤ VT` → CUTOFF และห้ามใช้ Shockley
- ตรวจ Region ทุกครั้ง: `VDSQ ≥ VGSQ − VP` (JFET/d-MOSFET) หรือ `VDSQ ≥ VGSQ − VT` (e-MOSFET); ไม่ผ่าน → `WARNING`, `model_valid=false`; `CUTOFF` → `model_valid=true`; `ERROR` → ไม่แสดง Q/กราฟ
- ผลตัวเลข/กราฟ/สถานะต้องอ้างอิง Input ปัจจุบันจริง (ER-01/ER-03) ห้าม hardcode ค่าตารางอ้างอิง
- กราฟแยก 2 ระบบพิกัด: `VGS–ID` (Transfer × Bias Line) และ `VDS–ID` (DC Drain Load Line) ห้ามนำ Shockley ไปตัดกับ Drain Load Line บนแกนเดียวกัน (ER-04)
- ไม่แก้พฤติกรรม `src/cli.py`, `src/jfet_model.py`, `src/self_bias.py`, `src/report.py`, `src/validation.py` หรือ 35 unittest เดิมของ Lab 05
- ทุกไฟล์ test ใหม่ต้องเพิ่ม `sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))` เหมือน `tests/test_jfet_model.py` เพื่อให้ `python -m unittest discover -s tests -v` import โมดูลใน `src/` ได้
- ตอบภาษาไทย, ตรวจสมการ/ค่าตัวเลข/ขอบเขตด้วยตนเองก่อนใช้, commit/push หลังแต่ละ task ที่เสร็จ และรัน `python -m unittest discover -s tests -v` ต้องผ่านทุก task

## Review Focus

| ความเสี่ยง / Input ที่มักทำให้ผิด | พฤติกรรมที่คาด | ทดสอบที่ยึดไว้ |
|---|---|---|
| e-MOSFET `VG ≤ VT` หรือปรับ `VT` ให้สูงจนปิดอุปกรณ์ | CUTOFF `IDQ=0`, `VDSQ=VDD`, `model_valid=true` พร้อมเหตุผล ไม่ใช้ Shockley | `test_emosfet_cutoff_and_ee07_vg_below_vt` (Task 2) |
| แก้สมการกำลังสองได้ 2 ราก (EE02/EE03/EE08/EE09) แล้วเลือกรากนอกโดเมน | เลือกรากที่ `VGS` อยู่ในโดเมนฟิสิกส์เท่านั้น และรายงาน `rejected_root` พร้อมเหตุผล | `test_rejected_physical_root` (Task 2) |
| `VDD` ต่ำจน `VDSQ < VGSQ − VP` (เช่น EE02 `VDD=6`) | `WARNING`, `model_valid=false`, อธิบายว่าแบบจำลอง saturation ไม่ครอบคลุม ห้ามประกาศ VALID | `test_ee02_vdd6_warning` (Task 2) |
| JFET `VG > 0` หรือ `case` ไม่ตรง `device`/`bias` หรือ `RS=0` ใน Self-Bias | `ValidationError` / HTTP 400 พร้อมข้อความระบุสาเหตุ ไม่มีผล Q หรือกราฟ | `test_invalid_inputs` (Task 2), `test_api_bad_request_400` (Task 3) |
| เปลี่ยนพารามิเตอร์แล้วได้ค่าเดิม (แคช) หรือกราฟ/จุด Q ไม่ตรงผลคำนวณ | `IDQ, VGSQ, VDSQ, VG, VS, VD` และจุด Q บนกราฟทั้งสองเปลี่ยนตาม Input เดียวกัน | `test_sensitivity_rs_change_moves_q`, `test_graph_points_consistent_with_q` (Task 2), `test_analyze_ee02_and_sensitivity_no_cache` (Task 3) |

## File Structure

| ไฟล์ | หน้าที่ |
|---|---|
| `src/fet_model.py` | โมเดล Transfer 3 ตระกูล, โดเมน/cutoff, Region margin, สุ่มจุดกราฟ |
| `src/cases.py` | ตาราง preset `EE01–EE09`, คู่ device×bias ที่รองรับ, หน่วย |
| `src/bias_solver.py` | ตรวจคำขอ, หารากฟิสิกส์, คำนวณ Node voltages, สถานะ, ข้อมูลกราฟ 2 แกน, ข้อความอธิบาย |
| `src/web_server.py` | `http.server` + `/api/analyze`, `/api/cases`, serve ไฟล์ `web/` |
| `app.py` | จุดเริ่มต้น `python app.py` |
| `web/index.html`, `web/styles.css`, `web/app.js` | หน้าเว็บ, กราฟ SVG 2 แกน, Schematic SVG |
| `tests/test_fet_model.py`, `tests/test_cases.py`, `tests/test_bias_solver.py`, `tests/test_web_api.py` | unittest ครอบโมเดล/เคส/solver/API |
| `docs/lab06_validation.md`, `outputs/lab06_*` | หลักฐาน ER-01..ER-06 และภาพแคป |
| `README.md` | เพิ่มวิธีเปิด Web UI และลิงก์หลักฐาน Lab 06 |

---

### Task 1: โมเดลอุปกรณ์ 3 ตระกูล (`src/fet_model.py`)

**Files:**
- Create: `src/fet_model.py`
- Test: `tests/test_fet_model.py`

**Interfaces:**
- Consumes: `ValidationError` จาก `src/validation.py` (ใช้ error class เดิมของ Lab 05)
- Produces:
  - `DEVICE_FAMILIES = ("jfet", "dmosfet", "emosfet")`
  - `validate_device_params(device: str, idss_ma: float | None = None, vp_v: float | None = None, vt_v: float | None = None, k_ma_per_v2: float | None = None) -> dict[str, float]`
  - `cutoff_bound(device: str, params: dict[str, float]) -> float`
  - `transfer_current(device: str, params: dict[str, float], vgs_v: float) -> float`
  - `region_margin(device: str, params: dict[str, float], vgs_v: float, vds_v: float) -> float`
  - `sample_transfer(device: str, params: dict[str, float], vgs_min: float, vgs_max: float, steps: int = 121) -> list[dict[str, float]]` (คืน `[{"vgs_v": float, "id_ma": float}]`)

- [ ] **Step 1: Write the failing test**

`tests/test_fet_model.py`:

```python
import unittest
from fet_model import (
    cutoff_bound, region_margin, sample_transfer,
    transfer_current, validate_device_params,
)
from validation import ValidationError

class TestFetModel(unittest.TestCase):
    def test_shockley_jfet_and_dmosfet(self):
        p = validate_device_params("jfet", idss_ma=8, vp_v=-4)
        self.assertEqual(p, {"idss_ma": 8.0, "vp_v": -4.0})
        self.assertAlmostEqual(transfer_current("jfet", p, 0.0), 8.0)
        self.assertAlmostEqual(transfer_current("jfet", p, -2.0), 2.0)
        self.assertAlmostEqual(transfer_current("jfet", p, -4.0), 0.0)
        self.assertAlmostEqual(transfer_current("dmosfet", p, 1.0), 12.5)

    def test_emosfet_square_law_and_cutoff(self):
        p = validate_device_params("emosfet", vt_v=2, k_ma_per_v2=1)
        self.assertEqual(p, {"vt_v": 2.0, "k_ma_per_v2": 1.0})
        self.assertAlmostEqual(transfer_current("emosfet", p, 4.0), 4.0)
        self.assertAlmostEqual(transfer_current("emosfet", p, 2.0), 0.0)
        self.assertAlmostEqual(transfer_current("emosfet", p, 1.0), 0.0)

    def test_domain_and_parameter_errors(self):
        p = validate_device_params("jfet", idss_ma=8, vp_v=-4)
        with self.assertRaisesRegex(ValidationError, "VGS > 0"):
            transfer_current("jfet", p, 0.5)
        with self.assertRaisesRegex(ValidationError, "IDSS"):
            validate_device_params("dmosfet", idss_ma=0, vp_v=-4)
        with self.assertRaisesRegex(ValidationError, "VP"):
            validate_device_params("jfet", idss_ma=8, vp_v=1)
        with self.assertRaisesRegex(ValidationError, "VT"):
            validate_device_params("emosfet", vt_v=-1, k_ma_per_v2=1)
        with self.assertRaisesRegex(ValidationError, "K"):
            validate_device_params("emosfet", vt_v=2, k_ma_per_v2=0)

    def test_cutoff_bound_region_margin_and_sampling(self):
        p = validate_device_params("jfet", idss_ma=8, vp_v=-4)
        q = validate_device_params("emosfet", vt_v=2, k_ma_per_v2=1)
        self.assertEqual(cutoff_bound("jfet", p), -4.0)
        self.assertEqual(cutoff_bound("emosfet", q), 2.0)
        self.assertAlmostEqual(region_margin("jfet", p, -2.0, 9.0), 7.0)
        self.assertAlmostEqual(region_margin("emosfet", q, 4.0, 4.0), 2.0)
        pts = sample_transfer("jfet", p, -4.0, 0.0, steps=5)
        self.assertEqual(len(pts), 5)
        self.assertAlmostEqual(pts[0]["id_ma"], 0.0)
        self.assertAlmostEqual(pts[-1]["id_ma"], 8.0)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m unittest discover -s tests -p test_fet_model.py -v`
Expected: FAIL (`ModuleNotFoundError: No module named 'fet_model'`)

- [ ] **Step 3: Implement `src/fet_model.py`**

`transfer_current`: JFET/d-MOSFET ใช้ `IDSS*(1 - VGS/VP)**2` เมื่อ `VGS > cutoff_bound` มิฉะนั้น `0.0`; JFET ปฏิเสธ `VGS > 0` ด้วย `ValidationError("JFET VGS > 0 is outside the N-channel model")`; e-MOSFET ใช้ `K*(VGS - VT)**2` เมื่อ `VGS > VT` มิฉะนั้น `0.0`; ตรวจ `math.isfinite(vgs_v)` ด้วย

- [ ] **Step 4: Run full test suite**

Run: `python -m unittest discover -s tests -v`
Expected: ทั้ง Lab 05 (35) และ File นี้ PASS

- [ ] **Step 5: Commit**

```powershell
git add src/fet_model.py tests/test_fet_model.py
git commit -m "feat(lab06): add 3-family FET transfer model"
git push origin main
```

---

### Task 2: ตารางเคส `EE01–EE09` และตัวแก้สมการไบอัส (`src/cases.py`, `src/bias_solver.py`)

**Files:**
- Create: `src/cases.py`, `src/bias_solver.py`
- Test: `tests/test_cases.py`, `tests/test_bias_solver.py`

**Interfaces:**
- Consumes: `ValidationError` จาก `validation.py`; `cutoff_bound`, `region_margin`, `sample_transfer`, `transfer_current`, `validate_device_params` จาก `fet_model.py`
- Produces:
  - `cases.CASES: dict[str, dict]` (คีย์ `EE01..EE09`, แต่ละตัวมี `case, device, bias, title, params`)
  - `cases.SUPPORTED_PAIRS: frozenset[tuple[str, str]]`
  - `cases.get_case(case_id: str) -> dict`, `cases.case_id_for(device: str, bias: str) -> str`
  - `bias_solver.BIAS_METHODS = ("fixed", "self", "divider", "feedback")`
  - `bias_solver.validate_request(request: dict) -> dict` (คืน normalized request ที่มี `case, device, bias` และพารามิเตอร์ไฟฟ้าครบทุกคีย์)
  - `bias_solver.bias_relation(request: dict) -> tuple[float, float]` คืน `(A, B)` จาก `VGS = A − B·ID`
  - `bias_solver.solve_qpoint(request: dict) -> dict` คืน `{"case", "device", "bias", "status", "model_valid", "message", "equation", "substitution", "explanation_th", "q": {"idq_ma","vgsq_v","vdsq_v","vg_v","vs_v","vd_v"}, "rejected_root": dict|None, "transfer_curve": [...], "bias_line": [...], "drain_load_line": [...]}`

- [ ] **Step 1: Write the failing tests**

`tests/test_cases.py`:

```python
import unittest
from cases import CASES, SUPPORTED_PAIRS, case_id_for, get_case

class TestCases(unittest.TestCase):
    def test_nine_cases_and_pairs(self):
        self.assertEqual(set(CASES), {f"EE{i:02d}" for i in range(1, 10)})
        self.assertEqual(len(SUPPORTED_PAIRS), 9)
        expected = {
            "EE01": ("jfet", "fixed"), "EE02": ("jfet", "self"),
            "EE03": ("jfet", "divider"), "EE04": ("dmosfet", "fixed"),
            "EE05": ("dmosfet", "self"), "EE06": ("dmosfet", "divider"),
            "EE07": ("emosfet", "fixed"), "EE08": ("emosfet", "divider"),
            "EE09": ("emosfet", "feedback"),
        }
        for cid, pair in expected.items():
            self.assertEqual((CASES[cid]["device"], CASES[cid]["bias"]), pair)
            self.assertEqual(case_id_for(*pair), cid)

    def test_reference_inputs(self):
        self.assertEqual(get_case("EE03")["params"]["r1_kohm"], 400.0)
        self.assertEqual(get_case("EE06")["params"]["rs_kohm"], 0.2)
        self.assertEqual(get_case("EE08")["params"]["k_ma_per_v2"], 0.5)
        self.assertEqual(get_case("EE09")["params"]["vdd_v"], 12.0)
        self.assertEqual(get_case("EE09")["params"]["rg_kohm"], 100.0)
```

`tests/test_bias_solver.py` (ยึดค่าจาก design §6 ทุกตัว และ Review Focus):

```python
import unittest
from bias_solver import bias_relation, solve_qpoint, validate_request
from cases import CASES, get_case
from validation import ValidationError

class TestBiasSolver(unittest.TestCase):
    def assertQ(self, cid, exp_id, exp_vgs, exp_vds):
        r = solve_qpoint({"case": cid})
        self.assertEqual(r["status"], "VALID")
        self.assertTrue(r["model_valid"])
        self.assertAlmostEqual(r["q"]["idq_ma"], exp_id, places=2)
        self.assertAlmostEqual(r["q"]["vgsq_v"], exp_vgs, places=2)
        self.assertAlmostEqual(r["q"]["vdsq_v"], exp_vds, places=2)
        return r

    def test_all_nine_reference_cases(self):
        for cid, exp in {
            "EE01": (2.000, -2.000, 11.000),
            "EE02": (2.000, -2.000, 9.000),
            "EE03": (4.127, -1.127, 6.746),
            "EE04": (12.500, 1.000, 8.750),
            "EE05": (3.441, -1.377, 11.902),
            "EE06": (11.266, 0.747, 7.114),
            "EE07": (4.000, 4.000, 7.000),
            "EE08": (2.000, 4.000, 10.000),
            "EE09": (4.000, 4.000, 4.000),
        }.items():
            with self.subTest(case=cid):
                self.assertQ(cid, *exp)

    def test_node_voltages_and_bias_relation(self):
        r = solve_qpoint({"case": "EE08"})
        q = r["q"]
        self.assertAlmostEqual(q["vg_v"], 5.0)
        self.assertAlmostEqual(q["vs_v"], 1.0)
        self.assertAlmostEqual(q["vd_v"], 11.0)
        self.assertAlmostEqual(q["vds_v"], 10.0)
        self.assertAlmostEqual(q["vgs_v"], q["vg_v"] - q["vs_v"])
        self.assertEqual(bias_relation(validate_request({"case": "EE09"})), (12.0, 2.0))
        self.assertEqual(bias_relation(validate_request({"case": "EE01"})), (-2.0, 0.0))
        self.assertEqual(bias_relation(validate_request({"case": "EE02"})), (0.0, 1.0))

    def test_rejected_physical_root(self):
        r2 = solve_qpoint({"case": "EE02"})
        self.assertIsNotNone(r2["rejected_root"])
        self.assertAlmostEqual(r2["rejected_root"]["id_ma"], 8.0, places=2)
        self.assertIn("VP", r2["rejected_root"]["reason"])
        r8 = solve_qpoint({"case": "EE08"})
        self.assertAlmostEqual(r8["rejected_root"]["id_ma"], 18.0, places=2)
        r9 = solve_qpoint({"case": "EE09"})
        self.assertAlmostEqual(r9["rejected_root"]["id_ma"], 6.25, places=2)

    def test_ee02_vdd6_warning(self):
        r = solve_qpoint({"case": "EE02", "vdd_v": 6})
        self.assertEqual(r["status"], "WARNING")
        self.assertFalse(r["model_valid"])
        self.assertAlmostEqual(r["q"]["vdsq_v"], 0.0, places=3)
        self.assertIn("VDS", r["message"])

    def test_emosfet_cutoff_and_ee07_vg_below_vt(self):
        r = solve_qpoint({"case": "EE07", "vg_v": 1})
        self.assertEqual(r["status"], "CUTOFF")
        self.assertTrue(r["model_valid"])
        self.assertEqual(r["q"]["idq_ma"], 0.0)
        self.assertAlmostEqual(r["q"]["vdsq_v"], 15.0)
        self.assertIn("VT", r["explanation_th"])

    def test_sensitivity_rs_change_moves_q(self):
        base = solve_qpoint({"case": "EE02"})
        changed = solve_qpoint({"case": "EE02", "rs_kohm": 1.5})
        self.assertLess(changed["q"]["idq_ma"], base["q"]["idq_ma"])
        self.assertLess(changed["q"]["vgsq_v"], base["q"]["vgsq_v"])
        self.assertAlmostEqual(changed["q"]["idq_ma"], 1.509, places=2)
        self.assertAlmostEqual(changed["q"]["vdsq_v"], 9.720, places=2)

    def test_graph_points_consistent_with_q(self):
        r = solve_qpoint({"case": "EE02"})
        q = r["q"]
        self.assertGreater(len(r["transfer_curve"]), 50)
        self.assertGreater(len(r["bias_line"]), 0)
        self.assertEqual(len(r["drain_load_line"]), 2)
        self.assertEqual(r["drain_load_line"][0]["vds_v"], 0.0)
        self.assertEqual(r["drain_load_line"][1]["vds_v"], 15.0)
        self.assertAlmostEqual(r["drain_load_line"][0]["id_ma"], 5.0)  # 15/(2+1)
        # Q อยู่บน Bias Line: ID = -VGS/RS
        self.assertAlmostEqual(-q["vgsq_v"] / 1.0, q["idq_ma"], places=3)
        # Q อยู่บน Drain Load Line: ID = (VDD - VDS)/(RD+RS)
        self.assertAlmostEqual((15.0 - q["vdsq_v"]) / 3.0, q["idq_ma"], places=3)

    def test_invalid_inputs(self):
        with self.assertRaisesRegex(ValidationError, "VGS > 0"):
            solve_qpoint({"case": "EE01", "vg_v": 0.5})
        with self.assertRaisesRegex(ValidationError, "ไม่ตรง"):
            validate_request({"case": "EE02", "device": "emosfet", "bias": "self"})
        with self.assertRaisesRegex(ValidationError, "ไม่รองรับ"):
            validate_request({"device": "jfet", "bias": "feedback"})
        with self.assertRaisesRegex(ValidationError, "RS"):
            validate_request({"case": "EE02", "rs_kohm": 0})
        with self.assertRaisesRegex(ValidationError, "RS"):
            validate_request({"case": "EE09", "rs_kohm": 1})
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `python -m unittest discover -s tests -p "test_cases.py" -v` และ `python -m unittest discover -s tests -p "test_bias_solver.py" -v`
Expected: FAIL (`No module named 'cases'` / `'bias_solver'`)

- [ ] **Step 3: Implement `src/cases.py`**

ค่า preset ตาม design doc §6 ทุกตัว (`EE01`/`EE05` เป็นค่าที่เลือกเอง ที่เหลือตามใบงาน §08); `params` เก็บเฉพาะค่าที่ใช้จริงในแต่ละวงจร พร้อม `units` และ `title`; `get_case` คืน `copy.deepcopy` เพื่อกัน caller แก้ต้นฉบับ

- [ ] **Step 4: Implement `src/bias_solver.py`**

`validate_request`: ถ้ามี `case` โหลด preset ก่อน แล้วนำ field ที่ส่งมาเขียนทับ; ตรวจ `case` ตรงกับ `device`/`bias` (ถ้าไม่ตรง → `ValidationError("device/bias ไม่ตรงกับเคส ...")`); ตรวจคู่ใน `SUPPORTED_PAIRS` ไม่งั้น `ValidationError("คู่ device/bias นี้ไม่รองรับใน Lab 06")`; ตรวจช่วงค่าทั้งหมด + ข้อจำกัด `RS` ตามวงจร และเรียก `validate_device_params`

`bias_relation`: Fixed `(vg_v, 0.0)` · Self `(0.0, rs_kohm)` · Divider `(vdd_v*r2_kohm/(r1_kohm+r2_kohm), rs_kohm)` · Feedback `(vdd_v, rd_kohm)`

`solve_qpoint`:
- `A, B = bias_relation(req)`; `vmin = cutoff_bound(device, params)`
- ถ้า `A <= vmin` → CUTOFF: `IDQ=0, VGSQ=A, VS=0, VD=VDD, VDS=VDD`, `model_valid=True`
- ถ้า JFET และ `A > 0` → `ValidationError("JFET VGS > 0 is outside the N-channel model")`
- ถ้า `B == 0`: `IDQ = transfer_current(device, params, A)`, `VGSQ=A`
- ถ้า `B > 0`: bisection บน `ID ∈ [0, (A − vmin)/B]` ของ `f(ID) = transfer_current(device, params, A − B*ID) − ID` (200 iterations, tolerance `1e-9` mA); ถ้า bracket ไม่เปลี่ยนเครื่องหมาย → `ValidationError("ไม่มี Physical Root ในโดเมนของแบบจำลอง")`
- คำนวณ `VS=IDQ*RS`, `VD=VDD−IDQ*RD`, `VDS=VDD−IDQ*(RD+RS)`; Region ตาม `region_margin` → `VALID` หรือ `WARNING` (`model_valid=False`, ข้อความอธิบายโหมด triode/ohmic และทำไม Shockley/Square-law ไม่รับรอง Q)
- `rejected_root`: หาจากสมการกำลังสองของ Shockley หรือ Square-law (เฉพาะ `B>0`) แล้วเลือก root ที่ห่างจาก `IDQ` และอยู่นอกโดเมน พร้อม `reason` เป็นภาษาไทยอ้าง `VP`/`VT`
- `equation`, `substitution`, `explanation_th`: สร้างจากค่าจริงของ request นี้เท่านั้น (ห้าม fixed string ที่ไม่แทนเลข)
- `transfer_curve`, `bias_line`, `drain_load_line`: ตาม design §7.2 โดย `bias_line` ของ Fixed เป็นเส้นตั้งที่ `VGS=A` และของ `B>0` คือ `(vgs_min, (A−vgs_min)/B)` → `(A, 0)`; `drain_load_line` คือ `(0, VDD/(RD+RS))` → `(VDD, 0)`

- [ ] **Step 5: Run full test suite**

Run: `python -m unittest discover -s tests -v`
Expected: 35 (Lab 05) + 2 + ~11 = 48+ tests PASS

- [ ] **Step 6: Commit**

```powershell
git add src/cases.py src/bias_solver.py tests/test_cases.py tests/test_bias_solver.py
git commit -m "feat(lab06): add EE01-EE09 presets and generic physical-root bias solver"
git push origin main
```

---

### Task 3: Web API และเซิร์ฟเวอร์ (`src/web_server.py`, `app.py`)

**Files:**
- Create: `src/web_server.py`, `app.py`
- Test: `tests/test_web_api.py`

**Interfaces:**
- Consumes: `cases.CASES`, `bias_solver.solve_qpoint`, `validation.ValidationError`
- Produces: `web_server.make_server(host: str = "127.0.0.1", port: int = 8000) -> ThreadingHTTPServer`, `web_server.main(argv: list[str] | None = None) -> int`; routes `GET /`, `GET /index.html|styles.css|app.js`, `GET /api/cases`, `POST /api/analyze`

- [ ] **Step 1: Write the failing test**

`tests/test_web_api.py` ใช้ `http.client.HTTPConnection` กับ `make_server("127.0.0.1", 0)` ใน `setUpClass` (พอร์ต 0 = OS เลือกให้) และปิดใน `tearDownClass`:

```python
import http.client, json, threading, unittest
from web_server import make_server

class TestWebApi(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = make_server("127.0.0.1", 0)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=5)

    def request(self, method, path, body=None):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        headers = {"Content-Type": "application/json"} if body is not None else {}
        conn.request(method, path, body=json.dumps(body) if body is not None else None, headers=headers)
        resp = conn.getresponse()
        data = resp.read().decode("utf-8")
        status = resp.status
        conn.close()
        return status, data

    def test_cases_endpoint(self):
        status, data = self.request("GET", "/api/cases")
        self.assertEqual(status, 200)
        payload = json.loads(data)
        self.assertEqual(len(payload["cases"]), 9)
        self.assertEqual(payload["cases"][0]["case"], "EE01")

    def test_analyze_ee02_and_sensitivity_no_cache(self):
        status, data = self.request("POST", "/api/analyze", {"case": "EE02"})
        self.assertEqual(status, 200)
        r = json.loads(data)
        self.assertEqual(r["status"], "VALID")
        self.assertAlmostEqual(r["q"]["idq_ma"], 2.0, places=3)
        status2, data2 = self.request("POST", "/api/analyze", {"case": "EE02", "vdd_v": 6})
        r2 = json.loads(data2)
        self.assertEqual(status2, 200)
        self.assertEqual(r2["status"], "WARNING")
        self.assertFalse(r2["model_valid"])
        self.assertAlmostEqual(r2["q"]["vdsq_v"], 0.0, places=3)

    def test_api_bad_request_400(self):
        for body in [
            {"case": "EE02", "vp_v": 0},
            {"case": "EE02", "device": "emosfet", "bias": "self"},
            {"device": "jfet", "bias": "feedback"},
            {"case": "EE09", "rs_kohm": 1},
        ]:
            with self.subTest(body=body):
                status, data = self.request("POST", "/api/analyze", body)
                self.assertEqual(status, 400)
                self.assertEqual(json.loads(data)["status"], "ERROR")
                self.assertTrue(json.loads(data)["message"])

    def test_static_index_served(self):
        status, data = self.request("GET", "/")
        self.assertEqual(status, 200)
        self.assertIn("Lab 06", data)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m unittest discover -s tests -p test_web_api.py -v`
Expected: FAIL (`No module named 'web_server'`)

- [ ] **Step 3: Implement `src/web_server.py` และ `app.py`**

`ThreadingHTTPServer` + `BaseHTTPRequestHandler`; `do_GET` แยก `/api/cases` กับไฟล์ static ในโฟลเดอร์ `web/` (กัน path traversal ด้วย `Path(name).name` และตรวจว่าอยู่ใน `web/`); `do_POST` อ่าน `Content-Length` เป็น UTF-8 → `json.loads` → `solve_qpoint` → ตอบ 200 หรือจับ `(ValidationError, ValueError, KeyError, TypeError)` ตอบ 400 `{"status":"ERROR","message":str(e)}`; `main(argv)` รับ `--host`, `--port`, พิมพ์ URL ที่เปิดได้แล้ว `serve_forever()`; `app.py` เติม `src/` ลง `sys.path` แล้วเรียก `main()`

- [ ] **Step 4: Run full test suite**

Run: `python -m unittest discover -s tests -v`
Expected: ทุก test PASS รวม API

- [ ] **Step 5: Commit**

```powershell
git add src/web_server.py app.py tests/test_web_api.py
git commit -m "feat(lab06): add stdlib HTTP server and /api/analyze endpoint"
git push origin main
```

---

### Task 4: Web UI — หน้าเว็บ กราฟ SVG 2 แกน และ Schematic SVG (`web/`)

**Files:**
- Create: `web/index.html`, `web/styles.css`, `web/app.js`
- Test: `tests/test_web_ui_assets.py` (ตรวจไฟล์ถูก serve และโครงสร้างครบ), `node --check web/app.js`

**Interfaces:**
- Consumes: `GET /api/cases`, `POST /api/analyze` ตาม Task 3
- Produces: หน้าเว็บที่ผู้ใช้เปิด `http://127.0.0.1:8000` แล้วเลือก `EE01–EE09`/Device/Bias, ปรับค่า, เห็นผล Q + Node Voltages + สมการ/แทนค่า/เหตุผล + กราฟ SVG 2 แกน + Schematic SVG ที่อัปเดตจาก Input จริง

- [ ] **Step 1: Write the failing test**

`tests/test_web_ui_assets.py` (ใช้เซิร์ฟเวอร์แบบเดียวกับ Task 3):

```python
import http.client, threading, unittest
from web_server import make_server

class TestWebUiAssets(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = make_server("127.0.0.1", 0)
        cls.port = cls.server.server_address[1]
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def get(self, path):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        conn.request("GET", path)
        resp = conn.getresponse()
        data = resp.read().decode("utf-8")
        conn.close()
        return resp.status, data

    def test_all_assets_served_and_wired(self):
        for path, needle in [
            ("/styles.css", "grid"),
            ("/app.js", "/api/analyze"),
        ]:
            with self.subTest(path=path):
                status, data = self.get(path)
                self.assertEqual(status, 200)
                self.assertIn(needle, data)
        _, html = self.get("/")
        for token in ["EE01", "EE09", "id=\"q-results\"", "id=\"chart-transfer\"", "id=\"chart-drain\"", "id=\"schematic\"", "styles.css", "app.js"]:
            self.assertIn(token, html)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m unittest discover -s tests -p test_web_ui_assets.py -v`
Expected: FAIL (ไฟล์ใน `web/` ยังไม่มี → 404 / ไม่มี token)

- [ ] **Step 3: Implement `web/index.html`, `web/styles.css`, `web/app.js`**

- `index.html`: header ชื่อ Lab 06, selector เคส `EE01–EE09` + Device + Bias, ฟอร์ม input ที่แสดงเฉพาะพารามิเตอร์ของวงจรที่เลือกพร้อมหน่วย (`V`, `kΩ`, `mA`, `mA/V²`), ปุ่ม `คำนวณ`, ส่วน `id="q-results"` (IDQ/VGSQ/VDSQ/VG/VS/VD + Status + สมการ/แทนค่า/รากที่ปฏิเสธ/เหตุผล), `id="schematic"`, `id="chart-transfer"`, `id="chart-drain"`, โหลด `styles.css` และ `app.js`
- `styles.css`: layout 2 คอลัมน์บน + กราฟ 2 แกนล่าง รองรับจอแคบ สีแยก Transfer (teal) / Bias Line (brown) / Drain Load Line (blue) ตามภาพอ้างอิงในใบงาน
- `app.js`:
  - โหลด `/api/cases` ตอน startup เติม selector และค่าตั้งต้น
  - เมื่อเปลี่ยน Device/Bias → สลับไป `case_id_for` อัตโนมัติ (ตรงตาม design §5.4) และอัปเดตฟอร์ม
  - ส่ง `POST /api/analyze` ด้วย Input ปัจจุบันทุกครั้งที่กดคำนวณ/เปลี่ยนค่า → วาดผลจาก JSON (**ไม่คำนวณสมการไฟฟ้าใน JS**)
  - `drawTransfer()`: แกน `VGS (V)`–`ID (mA)` พล็อต `transfer_curve`, `bias_line`, จุด `Q(VGSQ, IDQ)`
  - `drawDrain()`: แกน `VDS (V)`–`ID (mA)` พล็อต `drain_load_line`, จุด `Q(VDSQ, IDQ)` — ไม่พล็อต Transfer บนแกนนี้
  - `drawSchematic()`: SVG แยกสัญลักษณ์ JFET (gate arrow เข้า channel) / d-MOSFET (channel ทึบ + gate ฉนวน) / e-MOSFET (channel ประ + gate ฉนวน) และต่อ `VDD–RD–D`, `S–RS–GND` (Self/Divider), `R1/R2` ที่ Gate (Divider), `RG` จาก D ไป G (Feedback), `VG` ที่ Gate (Fixed) พร้อมค่าต้านทานที่ใช้จริง
  - แสดง `WARNING / CUTOFF / ERROR` ด้วยสีและข้อความ `explanation_th` ชัดเจน

- [ ] **Step 4: ตรวจสอบ**

Run:
```powershell
python -m unittest discover -s tests -v
node --check web/app.js
```
Expected: ทุก unittest PASS, `node --check` ไม่มี error

- [ ] **Step 5: Commit**

```powershell
git add web/index.html web/styles.css web/app.js tests/test_web_ui_assets.py
git commit -m "feat(lab06): build student-designed Web UI with SVG graphs and schematics"
git push origin main
```

---

### Task 5: หลักฐาน ER-01..ER-06 และคู่มือเปิดระบบ

**Files:**
- Create: `docs/lab06_validation.md`, `outputs/lab06_web_ui.png` (และแคปอื่นที่จำเป็น), `outputs/lab06_api_evidence.txt`
- Modify: `README.md`

**Interfaces:**
- Consumes: ทุก task ก่อนหน้า (API + Web UI ที่รันได้จริง)
- Produces: เอกสารหลักฐานครบ ER-01..ER-06 พร้อมภาพหน้าเว็บจริงบน Desktop `JFET06_*` (hash ตรง repo) และ `README.md` บอกวิธี `python app.py`

- [ ] **Step 1: รันเซิร์ฟเวอร์และเก็บหลักฐานจากการใช้งานจริง**

เริ่ม `python app.py` แล้วเปิด `http://127.0.0.1:8000` ในเบราว์เซอร์ (และ/หรือเรียก `/api/analyze` ครบ 9 เคส + Sensitivity + Warning/Cutoff แล้วบันทึกผลลง `outputs/lab06_api_evidence.txt`); แคปภาพหน้าเว็บจริงเป็น `outputs/lab06_web_ui.png` แล้วก็อปปี้ไป Desktop ชื่อ `JFET06_Web_UI.png` (ตรวจ hash ตรงกัน); ใช้ `.NET System.Drawing` บน Windows หรือเครื่องมือแคปหน้าจอที่มีอยู่เพื่อให้ได้ภาพหน้าเว็บจริง ไม่ใช่ภาพที่วาดแทน

- [ ] **Step 2: เขียน `docs/lab06_validation.md`**

ตาราง Coverage `EE01–EE09` (Input → Expected มือ → Observed จริง → PASS/FAIL), อ้างอิงสมการ ≥3 ตัวอย่างครบ 3 ตระกูล (เช่น EE03 Shockley Divider, EE06 d-MOSFET Divider, EE08 e-MOSFET Square-law) แสดงแทนค่ามือ + เลือกรากฟิสิกส์ + รากที่ปฏิเสธ, Sensitivity (`RS 1→1.5`, `VG 4→1`, `VDD 15→6`), Model Limits พร้อม **เหตุผลทางอิเล็กทรอนิกส์ที่เขียนเอง** (ไม่ใช่แค่บอกว่าโปรแกรมรายงาน PASS), เชื่อมกราฟทั้ง 2 ระบบกับจุด Q, อ้างภาพแคปจริง

- [ ] **Step 3: อัปเดต `README.md`**

เพิ่มหัวข้อ Lab 06: วิธีรัน `python app.py` → `http://127.0.0.1:8000`, ตาราง 9 เคส, หน่วย, ลิงก์ `docs/lab06_validation.md` และภาพ `outputs/lab06_web_ui.png`; คงเนื้อหา Lab 05 เดิมไว้ครบ

- [ ] **Step 4: ตรวจสอบสุดท้าย**

Run: `python -m unittest discover -s tests -v`, `node --check web/app.js`, ตรวจ hash ภาพ Desktop vs repo, `git status -sb`
Expected: ทุก test PASS, hash ตรงกัน, `LOCAL_HEAD = REMOTE_HEAD`

- [ ] **Step 5: Commit & push**

```powershell
git add docs/lab06_validation.md outputs/lab06_* README.md
git commit -m "docs(lab06): add ER-01..ER-06 validation evidence and Web UI guide"
git push origin main
```
