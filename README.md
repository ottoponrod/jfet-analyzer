# JFET Analyzer (Just Fish Eating Turtle)

โปรเจกต์ Lab 05 — โปรแกรม CLI สำหรับคำนวณ **Q-point แบบ self-bias ของ N-channel JFET**
และพล็อตกราฟ **\(I_D\) (mA) เทียบ \(V_{GS}\) (V)** ตั้งแต่ \(V_P\) ถึง 0
พร้อมจุด Q และเส้น self-bias เพื่อให้เห็นว่า \(V_{GS}\) ควบคุม \(I_D\) อย่างไร
และ Q-point อยู่ใน saturation หรือไม่

> ผู้เขียนต้องตรวจสมการ ค่าตัวเลข และขอบเขตด้วยตนเองก่อนนำผลไปใช้จริง

## Repository

- GitHub: https://github.com/ottoponrod/jfet-analyzer
- Branch หลัก: `main`
- รันคำสั่งทั้งหมดจาก root ของ repo (`jfet-analyzer/`)

## Lab 06 · FET Bias & Q-Point Analyzer (Web UI)

ต่อยอดจาก Lab 05 เป็นเว็บสำหรับวิเคราะห์ DC Q-point ของ **JFET / d-MOSFET / e-MOSFET** ครบ 9 เคส `EE01–EE09`
ใช้ **Python stdlib `http.server` + HTML/CSS/vanilla JS + SVG** (ไม่ติดตั้ง dependency เพิ่ม; สมการมีแหล่งความจริงเดียวใน `src/` ฝั่ง Python)

### วิธีเปิดเว็บ

```powershell
python app.py
```

เปิด `http://127.0.0.1:8000` (เปลี่ยนพอร์ตได้ด้วย `python app.py --port 8080`, กด `Ctrl+C` เพื่อปิด)
ลิงก์ตรงเคส/ปรับค่าได้ เช่น `http://127.0.0.1:8000/?case=EE03` หรือ `http://127.0.0.1:8000/?case=EE02&vdd_v=6`

- เลือกเคส `EE01–EE09` / ตระกูลอุปกรณ์ / วิธีไบอัส → ระบบสลับเคสที่รองรับอัตโนมัติ
- แก้ค่า Input แล้วกด **คำนวณ Q-Point** → แสดง `IDQ, VGSQ, VDSQ, VG, VS, VD`, สมการ, การแทนค่า, รากที่ปฏิเสธ, สถานะ `VALID / WARNING / CUTOFF / ERROR` พร้อมเหตุผลทางอิเล็กทรอนิกส์
- กราฟแยก 2 ระบบพิกัด: `VGS–ID` (Transfer × Bias Line) และ `VDS–ID` (DC Drain Load Line) + Schematic ที่ต่อ G/D/S และ `RG/RD/RS/R1/R2` ตามวงจรจริง
- หน่วยคงที่ `mA / kΩ / V` (`mA·kΩ = V`), `K` ใน `mA/V²`

| เคส | อุปกรณ์ | ไบอัส | เคส | อุปกรณ์ | ไบอัส |
|---|---|---|---|---|---|
| EE01 | JFET | Fixed | EE06 | d-MOSFET | Voltage Divider |
| EE02 | JFET | Self | EE07 | e-MOSFET | Fixed |
| EE03 | JFET | Voltage Divider | EE08 | e-MOSFET | Voltage Divider |
| EE04 | d-MOSFET | Fixed | EE09 | e-MOSFET | Drain-to-Gate Feedback |
| EE05 | d-MOSFET | Self | | | |

### หลักฐาน Lab 06

- เอกสารตรวจสอบ ER-01..ER-06 (Coverage 9 เคส, สมการมือครบ 3 ตระกูล, Sensitivity, Warning/Cutoff พร้อมเหตุผล): [`docs/lab06_validation.md`](docs/lab06_validation.md)
- บันทึกผล `/api/analyze` จริง: `outputs/lab06_api_evidence.txt`
- ภาพหน้าเว็บจริง: `outputs/lab06_web_ui.png`, `outputs/lab06_ee03_divider.png`, `outputs/lab06_ee06_dmosfet_divider.png`, `outputs/lab06_ee08_emosfet_divider.png`, `outputs/lab06_warning_vdd6.png`, `outputs/lab06_cutoff_vg1.png` (สำเนาบน Desktop ชื่อ `JFET06_*` hash ตรงกัน)

![Lab 06 Web UI](outputs/lab06_web_ui.png)

API: `GET /api/cases`, `POST /api/analyze` (รับ JSON เช่น `{"case":"EE02","rs_kohm":1.5}`; input ผิด → HTTP 400 `{"status":"ERROR","message":...}`)

---

## สมการที่ใช้ (Lab 05 CLI)

หน่วยที่ใช้ตลอดทั้งโปรแกรมคือ **mA / kΩ / V** โดย \( \text{mA} \cdot \text{kΩ} = \text{V} \)
(ห้ามผสมหน่วย SI โดยไม่แปลงค่า)

- Shockley (transfer): \( I_D = I_{DSS}\left(1 - \dfrac{V_{GS}}{V_P}\right)^2 \)
  ใช้ได้ในช่วง \(V_P \le V_{GS} \le 0\); นอกช่วงนี้กระแสเป็น 0 (cutoff) หรือถือว่า input ผิดช่วง
- Self-bias: \(V_{GS} = -I_D R_S\) แก้ด้วย bisection โดยเลือกรากที่อยู่ในช่วงฟิสิกส์เท่านั้น
- \(V_D = V_{DD} - I_D R_D\)
- \(V_S = I_D R_S\)
- \(V_{DSQ} = V_{DD} - I_D(R_D + R_S)\)
- ตรวจ saturation: \(V_{DS} \ge V_{GS} - V_P\)

## พารามิเตอร์ (CLI)

ดู `src/cli.py` — ค่า default คือค่าจากใบงาน ทำให้คำสั่งแบบ Step 5 เดิมยังใช้ได้

| Flag | Default | หน่วย | เงื่อนไขที่ยอมรับ |
|---|---:|---|---|
| `--vdd` | `15` | V | `> 0` และ finite |
| `--rd` | `2` | kΩ | `> 0` และ finite |
| `--rs` | `1` | kΩ | `> 0` และ finite |
| `--idss` | `8` | mA | `> 0` และ finite |
| `--vp` | `-4` | V | `< 0` และ finite |
| `--steps` | `41` | จุด | `>= 2` |
| `--output` | `outputs/transfer_curve.png` | path | ที่อยู่ไฟล์ PNG ที่จะบันทึก |

## วิธีติดตั้งและรัน

ต้องมี Python 3 และ matplotlib (ใช้ backend `Agg` ไม่ต้องมีหน้าจอแสดงผล)

```powershell
python --version
python -c "import matplotlib; print(matplotlib.__version__)"
```

(ใน repo นี้ไม่มี `requirements.txt` — ถ้าขาด matplotlib ให้ติดตั้งด้วย `pip install matplotlib`)

### ตัวอย่างคำสั่งหลัก (self-bias Q-point)

```powershell
python src/cli.py --vdd 15 --rd 2 --rs 1 --idss 8 --vp -4 --output outputs/transfer_curve_qpoint.png
```

ผลลัพธ์ที่คาดหวัง:

```text
VGS (V)    ID (mA)
-------------------
   -4.000     0.000
    0.000     8.000
IDQ (mA): 2.000
VGSQ (V): -2.000
VD (V): 11.000
VS (V): 2.000
VDSQ (V): 9.000
status: VALID
message: Saturation OK: VDS >= VGS - VP
Plot saved: outputs\transfer_curve_qpoint.png
```

### ตัวอย่างที่ต้องได้ WARNING (VDD ต่ำเกินไป)

```powershell
python src/cli.py --vdd 6 --rd 2 --rs 1 --idss 8 --vp -4 --output outputs/transfer_curve_warning.png
```

คาดหวัง `VDSQ (V): 0.000`, `status: WARNING`, `message: Model not applicable: VDS < VGS - VP`
และ exit code `1` (โปรแกรมยังวาดกราฟและพิมพ์ค่า Q-point แต่ห้ามตีความว่าใช้ได้)

### เปลี่ยน IDSS แล้ว Q-point ต้องเปลี่ยน

```powershell
python src/cli.py --vdd 15 --rd 2 --rs 1 --idss 10 --vp -4 --output outputs/transfer_curve_idss10_qpoint.png
```

คาดหวัง `IDQ (mA): 2.147` (ไม่ใช่ `2.000`) และกราฟเปลี่ยนตามค่า input

### คำสั่งแบบ Step 5 เดิม (ไม่ใส่ --vdd/--rd/--rs)

```powershell
python src/cli.py --idss 8 --vp -4 --output outputs/transfer_curve.png
python src/cli.py --idss 10 --vp -4 --output outputs/transfer_curve_idss10.png
```

คาดหวังจุดสุดท้ายของตารางเป็น `8.000` และ `10.000` mA ตามลำดับ (ค่าอื่นใช้ default จากตารางด้านบน)

## Exit code

| Exit code | ความหมาย | ไฟล์กราฟ |
|---:|---|---|
| `0` | `VALID` — saturation ผ่านเงื่อนไข \(V_{DS} \ge V_{GS}-V_P\) | สร้างใหม่ |
| `1` | `WARNING` — โมเดล saturation ใช้ไม่ได้ แต่ยังพิมพ์ค่าและกราฟให้ตรวจสอบ | สร้างใหม่ |
| `2` | `ERROR` — input ผิดเงื่อนไขในตารางพารามิเตอร์ | **ไม่สร้างไฟล์ใหม่** |

## รันชุดทดสอบ

```powershell
python -m unittest discover -s tests -v
```

ชุดทดสอบครอบคลุม validation, transfer model, self-bias solver
(รวมการปฏิเสธรากที่สองนอกช่วงฟิสิกส์และค่าติดลบ/ศูนย์/ไม่ finite),
overlay บนกราฟ, การจัดรูปแบบผลลัพธ์ และ CLI exit code ทั้งสามแบบ

## โครงสร้างโปรเจกต์

```text
jfet-analyzer/
├─ README.md                  ไฟล์นี้ (Lab 05 Step 8 + Lab 06 Web UI)
├─ app.py                     จุดเริ่มต้น Web UI Lab 06 (`python app.py`)
├─ docs/
│  ├─ ideas.md                ไอเดีย Before AI + AI Review ที่ผู้เขียนยอมรับ
│  ├─ design.md               ข้อกำหนดการออกแบบ + Mermaid diagram
│  ├─ design_diagram.mmd      ซอร์สของ diagram
│  ├─ validation.md           ตารางตรวจผล J1–J6 เทียบสมการด้วยมือ (Step 7)
│  ├─ lab06_validation.md     หลักฐาน ER-01..ER-06 ของ Lab 06
│  └─ superpowers/
│     ├─ plans/               แผนงาน Step 5, Step 6 และ Lab 06
│     └─ specs/               Design Lab 06
├─ src/
│  ├─ cli.py                  รับ argument, เรียกทุกโมดูล, คืน exit code (Lab 05)
│  ├─ validation.py           ตรวจช่วง/หน่วยของ input
│  ├─ jfet_model.py           สมการ Shockley และชุดข้อมูล transfer curve (Lab 05)
│  ├─ self_bias.py            แก้ self-bias ด้วย bisection + เส้น load line (Lab 05)
│  ├─ report.py               พล็อต PNG และจัดรูปแบบผลลัพธ์ (Lab 05)
│  ├─ fet_model.py            โมเดล 3 ตระกูล JFET/d-MOSFET/e-MOSFET (Lab 06)
│  ├─ cases.py                ตาราง preset EE01–EE09 (Lab 06)
│  ├─ bias_solver.py          ตัวแก้ Q-point, Region, ข้อมูลกราฟ (Lab 06)
│  └─ web_server.py           HTTP server + `/api/cases`, `/api/analyze` (Lab 06)
├─ web/                       index.html, styles.css, app.js (Web UI Lab 06)
├─ tests/                     unittest (ไม่ใช้ mock สำหรับพฤติกรรมหลัก)
└─ outputs/                   กราฟ PNG, ภาพแคป Web UI และบันทึกผลการรันจริง
```

## หลักฐานผลลัพธ์ (อยู่ใน repo แล้ว)

- แผนภาพสถาปัตยกรรม: `outputs/design_diagram.png` (ซอร์ส: `docs/design_diagram.mmd`)

![Architecture diagram](outputs/design_diagram.png)

- กราฟพร้อมจุด Q และเส้น self-bias (กรณี VALID): `outputs/transfer_curve_qpoint.png`

![Transfer curve with Q-point](outputs/transfer_curve_qpoint.png)

- กราฟกรณี WARNING เมื่อ `VDD=6`: `outputs/transfer_curve_warning.png`
- กราฟเมื่อเปลี่ยน `IDSS=10`: `outputs/transfer_curve_idss10_qpoint.png`
- กราฟแบบ Step 5: `outputs/transfer_curve.png`, `outputs/transfer_curve_idss10.png`
- ผลการแทนค่าจริงและ exit code ของทุกคำสั่ง: `outputs/step6_cli_output.txt`
  (Step 5 เดิม: `outputs/step5_cli_output.txt`)
- ตารางตรวจผล J1–J6 (Input → Expected → Observed → PASS/FAIL) พร้อมวิธีคำนวณ Shockley
  และ Self-Bias ด้วยมือและเหตุผลการเลือกรากฟิสิกส์: `docs/validation.md`

## ขอบเขตที่ไม่ทำ

- CLI Lab 05: ไม่มี web UI, ngspice/SPICE, scipy, fixed-bias, MOSFET หรือ P-channel —
  ใช้ bisection บน \(V_{GS}\) โดยเรียก `transfer_current()` ร่วมกันเท่านั้น
  เพื่อให้สมการมีที่มาเดียวและตรวจรากใน \(V_P \le V_{GS} \le 0\) ได้ชัดเจน
- Web UI Lab 06: ไม่ใช้ Framework ภายนอก, ไม่มี AC small-signal, P-channel, channel-length modulation,
  body effect หรือ temperature model; คงพฤติกรรมและ exit code ของ CLI Lab 05 เดิมไว้ครบ

## หมายเหตุบน Windows

ข้อความ `--help` มีสัญลักษณ์ `Ω` หากเครื่องตั้ง console เป็น cp874 แล้วโปรแกรมฟ้อง
`UnicodeEncodeError` ให้รันด้วย UTF-8 เช่น

```powershell
$env:PYTHONIOENCODING = 'utf-8'
python src/cli.py --help
```

(คำสั่งคำนวณหลักพิมพ์เฉพาะ ASCII จึงไม่ได้รับผลกระทบ)
