# Lab 06 · หลักฐานการตรวจสอบ ER-01..ER-06

วันที่: 2026-12-22 · อ้างอิงใบงาน `Lab06_FET_AI_Development_2-2569.html`
ระบบ: Python 3.13 stdlib (`http.server`) + HTML/CSS/vanilla JS + SVG · **ไม่เพิ่ม dependency** · คง CLI และ 35 unittest เดิมของ Lab 05 ไว้ครบ

**วิธีรันและตรวจซ้ำ:** `python app.py` → เปิด `http://127.0.0.1:8000` (หรือลิงก์ตรงเคส เช่น `http://127.0.0.1:8000/?case=EE03`, `http://127.0.0.1:8000/?case=EE02&vdd_v=6`)
ผล API จริงทุกการเรียกบันทึกไว้ใน [`outputs/lab06_api_evidence.txt`](../outputs/lab06_api_evidence.txt) และภาพหน้าเว็บจริงใน `outputs/lab06_*.png`

**หน่วย:** `V`, `kΩ`, `mA`, `mA/V²` โดย `mA·kΩ = V` · `K` มีหน่วย `mA/V²`

---

## ER-01 · Coverage ครบ 9 เคส EE01–EE09 และคำนวณจาก Input จริง

ตารางเปรียบเทียบ **Expected (คำนวณมือจากสมการ)** กับ **Observed (HTTP 200 จาก `/api/analyze` ของเซิร์ฟเวอร์ที่รันจริง)**:

| เคส | วงจร / Input หลัก | Expected มือ `(IDQ, VGSQ, VDSQ)` | Observed จริง `(IDQ, VGSQ, VDSQ)` | Node `(VG, VS, VD)` จริง | Status | ผล |
|---|---|---|---|---|---|---|
| EE01 | JFET Fixed `VDD=15, RD=2, VG=−2, IDSS=8, VP=−4` | `(2.000, −2.000, 11.000)` | `(2.000, −2.000, 11.000)` | `(−2.000, 0.000, 11.000)` | VALID | PASS |
| EE02 | JFET Self `RD=2, RS=1, IDSS=8, VP=−4` | `(2.000, −2.000, 9.000)` | `(2.000, −2.000, 9.000)` | `(0.000, 2.000, 11.000)` | VALID | PASS |
| EE03 | JFET Divider `RD=1, RS=1, R1=400, R2=100` | `(4.127, −1.127, 6.746)` | `(4.127, −1.127, 6.746)` | `(3.000, 4.127, 10.873)` | VALID | PASS |
| EE04 | d-MOSFET Fixed `RD=0.5, VG=+1` | `(12.500, +1.000, 8.750)` | `(12.500, 1.000, 8.750)` | `(1.000, 0.000, 8.750)` | VALID | PASS |
| EE05 | d-MOSFET Self `RD=0.5, RS=0.4` | `(3.441, −1.377, 11.903)` | `(3.441, −1.377, 11.903)` | `(0.000, 1.377, 13.279)` | VALID | PASS |
| EE06 | d-MOSFET Divider `RD=0.5, RS=0.2, R1=400, R2=100` | `(11.266, +0.747, 7.114)` | `(11.266, 0.747, 7.114)` | `(3.000, 2.253, 9.367)` | VALID | PASS |
| EE07 | e-MOSFET Fixed `RD=2, VG=4, VT=2, K=1` | `(4.000, +4.000, 7.000)` | `(4.000, 4.000, 7.000)` | `(4.000, 0.000, 7.000)` | VALID | PASS |
| EE08 | e-MOSFET Divider `RD=2, RS=0.5, R1=200, R2=100, K=0.5` | `(2.000, +4.000, 10.000)` | `(2.000, 4.000, 10.000)` | `(5.000, 1.000, 11.000)` | VALID | PASS |
| EE09 | e-MOSFET Feedback `VDD=12, RD=2, RG=100, VT=2, K=1` | `(4.000, +4.000, 4.000)` | `(4.000, 4.000, 4.000)` | `(4.000, 0.000, 4.000)` | VALID | PASS |

> หมายเหตุการตรวจค่ามือ EE05: `ID = [2.6 ± √4.2]/0.16` → `3.4413115 mA`; `VDS = 15 − 3.4413115×(0.5+0.4) = 11.9028196 → 11.903 V` (เอกสาร design §6 เขียนปัดเป็น `11.902` ซึ่งคลาดเคลื่อน 0.001 V จากการปัดกลางทาง; โค้ดคำนวณจากค่าจริงจึงได้ `11.903` ตามคณิตศาสตร์)

ทุกเคสยืนยันความสัมพันธ์ของโหนด: `VGSQ = VG − VS`, `VDSQ = VD − VS`, `VS = IDQ·RS`, `VD = VDD − IDQ·RD` และมี `model_valid = true` ครบ

---

## ER-02 · อ้างอิงสมการ ≥ 3 ตัวอย่างครบ 3 ตระกูล + เลือกรากทางฟิสิกส์ + ตรวจ Operating Region

### ตัวอย่างที่ 1 — EE03: JFET Voltage-Divider (Shockley)

- `VG = VDD·R2/(R1+R2) = 15×100/(400+100) = 3.000 V` (**ไม่ใช่ VGS** เพราะมี `RS`)
- Bias relation: `VGS = VG − ID·RS = 3 − ID`
- Shockley: `ID = IDSS(1 − VGS/VP)² = 8(1 − (3−ID)/(−4))² = (7−ID)²/2`
- จัดรูป: `ID² − 16ID + 49 = 0` → `ID = 8 ± √15` → `4.127` หรือ `11.873 mA`
- **รากที่ปฏิเสธ:** `ID = 11.873 mA` ให้ `VGS = 3 − 11.873 = −8.873 V < VP = −4 V` (นอกโดเมนนำกระแส Shockley) → API รายงาน `rejected_root` พร้อมเหตุผลนี้
- **รากทางฟิสิกส์:** `IDQ = 4.127 mA`, `VGSQ = 3 − 4.127 = −1.127 V`, `VS = 4.127 V`, `VD = 15 − 4.127×1 = 10.873 V`, `VDSQ = 6.746 V`
- **Region:** `VDSQ = 6.746 ≥ VGSQ − VP = −1.127 − (−4) = 2.873 V` → `VALID`

### ตัวอย่างที่ 2 — EE06: d-MOSFET Voltage-Divider (Shockley, อนุญาต VGS ≥ 0)

- `VG = 15×100/(400+100) = 3.000 V`; `VGS = 3 − 0.2·ID`
- `ID = 8(1 − (3−0.2ID)/(−4))² = 0.5(7 − 0.2ID)²` → `ID² − 120ID + 1225 = 0`
- `ID = 60 ± 5√95` → `11.266` หรือ `108.734 mA`
- **รากที่ปฏิเสธ:** `108.734 mA` ให้ `VGS = 3 − 0.2×108.734 = −18.747 V < VP = −4 V`
- **รากทางฟิสิกส์:** `IDQ = 11.266 mA`, `VGSQ = +0.747 V` (ค่า **บวก** ใช้ได้เฉพาะ d-MOSFET; ถ้าเป็น JFET ต้องปฏิเสธ), `VS = 2.253 V`, `VD = 9.367 V`, `VDSQ = 7.114 V`
- **Region:** `7.114 ≥ VGSQ − VP = 0.747 + 4 = 4.747 V` → `VALID`

### ตัวอย่างที่ 3 — EE08: e-MOSFET Voltage-Divider (Square-law)

- `VG = 15×100/(200+100) = 5.000 V`; `VGS = 5 − 0.5·ID`
- `ID = K(VGS − VT)² = 0.5(5 − 0.5ID − 2)² = 0.5(3 − 0.5ID)²` → `ID² − 20ID + 36 = 0`
- `ID = (20 ± 16)/2` → `2.000` หรือ `18.000 mA`
- **รากที่ปฏิเสธ:** `18.000 mA` ให้ `VGS = 5 − 9 = −4.000 V ≤ VT = 2 V` (อุปกรณ์ปิด ไม่เป็นไปตามสมการกำลังสอง)
- **รากทางฟิสิกส์:** `IDQ = 2.000 mA`, `VGSQ = +4.000 V`, `VS = 1.000 V`, `VD = 11.000 V`, `VDSQ = 10.000 V`
- **Region:** `10.000 ≥ VGSQ − VT = 2.000 V` → `VALID`; **ไม่ใช้ Shockley กับ e-MOSFET**

### ตัวอย่างที่ 4 — EE09: e-MOSFET Drain-to-Gate Feedback (แยกจาก Self-Bias)

- `IG ≈ 0` → ไม่มีแรงดันตกบน `RG` → `VG ≈ VD = VDD − ID·RD = 12 − 2ID`, และ `RS = 0` จึง `VGS = 12 − 2ID`
- `ID = 1(12 − 2ID − 2)² = (10 − 2ID)²` → `4ID² − 41ID + 100 = 0` → `ID = 4.000` หรือ `6.250 mA`
- **รากที่ปฏิเสธ:** `6.250 mA` → `VGS = 12 − 12.5 = −0.500 V ≤ VT = 2 V`
- **รากทางฟิสิกส์:** `IDQ = 4.000 mA`, `VGSQ ≈ VG ≈ VD = 4.000 V`, `VDSQ = 4.000 V ≥ VGSQ − VT = 2.000 V` → `VALID`

### การปฏิเสธ Input และขอบเขต (HTTP 400 `ERROR`, ไม่แสดง Q/กราฟ)

| กรณีทดสอบ | เหตุผลทางไฟฟ้า | ผลจริง |
|---|---|---|
| EE01 + `VG = +0.5 V` | JFET N-channel ต้อง `VGS ≤ 0` มิฉะนั้น gate–channel junction จะถูกไบอัสไปข้างหน้า (forward bias) อยู่นอกแบบจำลอง Shockley | 400 `ERROR` |
| `case=EE02` + `device=emosfet` | ชื่อเคส/สมการ/พารามิเตอร์จะไม่ตรงกัน (ER-03) | 400 `ERROR` |
| `device=jfet`, `bias=feedback` | คู่นี้ไม่มีใน 9 เคสอ้างอิงของใบงาน | 400 `ERROR` |
| EE02 + `RS = 0` | Self-Bias ต้องมี `RS > 0` มิฉะนั้น `VGS = 0` ตลอด ไม่ใช่ self-bias | 400 `ERROR` |
| EE09 + `RS = 1` | Feedback Bias ในใบงานให้ Source ลงกราวด์ (`RS = 0`) | 400 `ERROR` |
| EE02 + `VP = 0` | ตัวหารใน Shockley `1 − VGS/VP` เป็นศูนย์ | 400 `ERROR` |

---

## ER-03 / ER-06 · Sensitivity และเหตุผลทางอิเล็กทรอนิกส์ที่เขียนเอง

ทุกแถวเรียก `/api/analyze` ใหม่จาก Input ที่เปลี่ยน **ไม่มีการแคชผล** และตัวเลข/กราฟ/สถานะเปลี่ยนตามกัน:

| การเปลี่ยน Input | ก่อน → หลัง `(IDQ, VGSQ, VDSQ)` | Status | เหตุผลทางอิเล็กทรอนิกส์ |
|---|---|---|---|
| EE02 `RS: 1.0 → 1.5 kΩ` | `(2.000, −2.000, 9.000)` → `(1.509, −2.263, 9.720)` | VALID → VALID | เส้น Bias `VGS = −ID·RS` ชันขึ้น (ความชัน `−RS`) เมื่อเพิ่ม `RS` ที่ `ID` เดิมแรงดันตกบน `RS` (`VS = ID·RS`) สูงขึ้นทำให้ `VGS` ลบมากขึ้น → ขนาด `VGS/VP` เข้าใกล้ 1 → กระแส `ID` ลดลงแบบย้อนกลับ (negative feedback); ผลลัพธ์ `VDS = VDD − ID(RD+RS)` เพิ่มขึ้นเพราะกระแสลดลงมากกว่าผลของ `RS` ที่เพิ่ม |
| EE03 `IDSS: 8 → 10 mA` | `(4.127, −1.127, 6.746)` → `(4.359, −1.359, 6.282)` | VALID → VALID | อุปกรณ์ที่นำกระแสได้มากขึ้นที่ `VGS=0` เลื่อนเส้น Shockley ขึ้น จุดตัดกับ Bias Line เคลื่อนไปทาง `ID` สูงขึ้นและ `VGS` ลบมากขึ้นตาม `VGS = 3 − ID`; เมื่อ `ID` เพิ่ม แรงดันตกบน `RD+RS` เพิ่ม → `VDS` ลดลง |
| EE02 `VDD: 15 → 6 V` | `(2.000, −2.000, 9.000)` → `(2.000, −2.000, 0.000)` | VALID → **WARNING**, `model_valid=false` | Bias Line ของ Self-Bias `VGS = −ID·RS` **ไม่ขึ้นกับ VDD** จุดตัด Transfer จึงยังให้ `ID = 2.000 mA` แต่แรงดันตกบน `RD+RS` คือ `2×(2+1)=6 V` เท่ากับ `VDD` ทำให้ `VDSQ = 0 V` ซึ่งน้อยกว่า `VGSQ − VP = 2.000 V` อย่างมาก อุปกรณ์ไม่ได้อยู่ใน Saturation แต่เข้าสู่โหมด Triode/Ohmic (และแหล่งจ่ายไม่เพียงพอ) สมการ Shockley แบบ Saturation จึง **ใช้ยืนยัน Q นี้ไม่ได้ ห้ามประกาศ VALID** |
| EE07 `VG: 4 → 1 V` | `(4.000, 4.000, 7.000)` → `(0.000, 1.000, 15.000)` | VALID → **CUTOFF**, `model_valid=true` | เมื่อ `VGS = VG = 1 V ≤ VT = 2 V` ช่องนำกระแส (inversion channel) ไม่เกิดขึ้น อุปกรณ์ปิดสนิท `IDQ = 0` จึงไม่มีแรงดันตกบน `RD` และ `VDSQ = VDD = 15 V`; ใช้สมการ Cutoff ไม่นำ Square-law (หรือ Shockley) มาคำนวณ |
| EE07 `VT: 2 → 3 V` | `(4.000, 4.000, 7.000)` → `(1.000, 4.000, 13.000)` | VALID → VALID | เพิ่ม `VT` ทำให้ overdrive `VGS − VT` เล็กลง ที่ `VG = 4 V` คงที่ กระแสลดจาก `(4−2)² = 4` เป็น `(4−3)² = 1 mA`; กระแสลด → แรงดันตกบน `RD` ลด → `VDS` เพิ่มเป็น `15 − 1×2 = 13 V` |
| EE08 `VT: 2 → 1 V` | `(2.000, 4.000, 10.000)` → `(3.056, 3.472, 7.361)` | VALID → VALID | ลด `VT` ทำให้เปิดนำกระแสง่ายขึ้นที่ `VG = 5 V` เดิม กระแสสูงขึ้น → `VS = ID·RS` สูงขึ้น → `VGS = VG − VS` ลดลงเป็น `3.472 V`; `ID` สูงขึ้นจึง `VDS = VDD − ID(RD+RS)` ลดลง |

### เหตุผลที่ต้องปฏิเสธรากที่สองของสมการกำลังสอง

สมการ Shockley/Square-law เป็นสมการกำลังสองเพราะกระแสปรากฏในรูป `(A − B·ID)²` จึงมีรากคู่หนึ่งเสมอเมื่อ `B > 0` รากที่มากกว่ามักให้ `VGS < VP` (JFET/d-MOSFET) หรือ `VGS ≤ VT` (e-MOSFET) ซึ่ง **อยู่นอกโดเมนที่สมการกำลังสองของมันถูกต้อง** เช่น EE08 ราก `18 mA` ทำให้ `VGS = −4 V` ทั้งที่ e-MOSFET ต้อง `VGS > 2 V` จึงปิดไม่นำกระแส (`ID = 0`) ไม่ใช่ `18 mA`; ระบบจึงคืนเฉพาะรากทางฟิสิกส์และแสดงรากที่ปฏิเสธพร้อมเหตุผลเพื่อการเรียนรู้ (ER-02/ER-06)

---

## ER-04 · กราฟ 2 ระบบพิกัดแยกกัน และจุด Q สอดคล้องกับการคำนวณ

| กราฟ | แกน | เส้นที่วาด | จุด Q ที่แสดง | หลักฐานภาพ |
|---|---|---|---|---|
| A · Transfer × Bias Line | `VGS (V)` × `ID (mA)` | เส้นสีเขียว = Transfer ของตระกูลอุปกรณ์ (Shockley หรือ Square-law) + เส้นสีน้ำตาล = Bias Line `VGS = A − B·ID` | `Q(VGSQ, IDQ)` จุดตัดของ 2 เส้น | `outputs/lab06_web_ui.png`, `outputs/lab06_ee03_divider.png`, `outputs/lab06_ee08_emosfet_divider.png` |
| B · DC Drain Load Line | `VDS (V)` × `ID (mA)` | เส้นสีน้ำเงิน = `ID = (VDD − VDS)/(RD + RS)` จาก `(0, VDD/(RD+RS))` ถึง `(VDD, 0)` **เท่านั้น** | `Q(VDSQ, IDQ)` บนเส้น Load Line | ภาพเดียวกัน (ครึ่งขวาล่าง) |

ตรวจความสอดคล้องของจุด Q บนทั้งสองระบบพิกัดด้วยตัวเลข EE02:
- กราฟ A: `bias_line` คือ `ID = −VGS/RS = −VGS/1` → ที่ `VGSQ = −2.000` ได้ `ID = 2.000 mA` ตรง `IDQ`
- กราฟ B: `drain_load_line` คือ `ID = (15 − VDS)/(2+1)` → ที่ `VDSQ = 9.000` ได้ `ID = 6/3 = 2.000 mA` ตรง `IDQ`
- **ไม่มีการนำเส้น Shockley ไปตัดกับ Drain Load Line บนแกน `VDS–ID`** (ER-04)

กรณี `WARNING` (EE02 `VDD=6`) และ `CUTOFF` (EE07 `VG=1`) หน้าเว็บแสดงข้อความอธิบายสถานะสีชัดเจนและกราฟยังอัปเดตตาม Input จริง: `outputs/lab06_warning_vdd6.png`, `outputs/lab06_cutoff_vg1.png`

---

## ER-05 · Web UI ที่ออกแบบเอง (ไม่ใช้ Framework) และ Schematic ต่อขาถูกต้อง

- เซิร์ฟเวอร์: `src/web_server.py` ใช้ `http.server.ThreadingHTTPServer` จาก stdlib; หน้าเว็บ `web/index.html`, `web/styles.css`, `web/app.js` เขียนเองด้วย HTML/CSS/JS + inline SVG **ไม่มี Flask / React / Chart.js หรือ dependency ภายนอก**
- แหล่งความจริงเดียวของสมการคือ `src/fet_model.py` + `src/bias_solver.py` ฝั่ง Python; JS รับ JSON จาก `/api/analyze` มาแสดงผลและวาด SVG เท่านั้น (ไม่คำนวณสมการไฟฟ้าซ้ำ)
- เลือก `EE01–EE09` / Device / Bias ได้; เปลี่ยน Device หรือ Bias แล้วระบบสลับเคสที่รองรับอัตโนมัติ; ปรับค่าแล้วกด **คำนวณ Q-Point** (หรือ Enter) เรียก API ใหม่ทุกครั้ง; ปุ่ม **ค่าเริ่มต้นเคส** รีเซ็ตกลับ preset
- Schematic SVG แยกสัญลักษณ์ตามตระกูล: JFET (channel ทึบ + gate arrow เข้าช่อง) · d-MOSFET (gate ฉนวน + channel ทึบ) · e-MOSFET (gate ฉนวน + channel ประ) และแสดงการต่อขา `G/D/S` พร้อม `RD`, `RS`, `VG`, `R1/R2`, `RG` ตามวงจรที่เลือกจริง รวมถึงค่าแรงดันโหนด `VG/VS/VD/VDS/ID` ที่อัปเดตจาก API

---

## ตรวจเทียบกับหน้า 09 / ENGINEERING VALIDATION ของใบงาน

ตรวจซ้ำด้วยการยิง `/api/analyze` จริงทุกเคส (เซิร์ฟเวอร์ `python app.py`):

| การตรวจตามใบงาน | ผล | หลักฐาน |
|---|---|---|
| Coverage: EE01–EE09 ใช้งานได้ พร้อมชนิดอุปกรณ์/วงจรไบอัส | **PASS** | ทั้ง 9 เคส HTTP 200, `device`/`bias` ตรงตาราง (JFET fixed/self/divider, d-MOSFET fixed/self/divider, e-MOSFET fixed/divider/feedback) |
| Equation Consistency: ≥3 ตัวอย่างครบ 3 ตระกูล เทียบ `ID, VGS, VDS` กับสมการ | **PASS** | ER-02 ตัวอย่าง EE03 (JFET), EE06 (d-MOSFET), EE08/EE09 (e-MOSFET); ทุกเคส `ID` ตรง Shockley/Square-law, `VGS` ตรง Bias Relation, `VDS = VDD − ID(RD+RS)` และ `VG − VS = VGS`, `VD − VS = VDS` |
| Graphical Q-point: Transfer/Bias ตัดกันที่ Q และ Q อยู่บน Drain Load Line | **PASS** | ตรวจตัวเลขทั้ง 9 เคส: `(VGSQ, IDQ)` อยู่บน `bias_line` และ `(VDSQ, IDQ)` อยู่บน `drain_load_line` จริง |
| Sensitivity: เปลี่ยน `RS`, Gate Voltage หรือ `VT` แล้ว Q เปลี่ยนตาม | **PASS** | ตารางด้านบน: `RS` (EE02), `VG` (EE07), `VT` (EE07/EE08) พร้อมเหตุผลทางอิเล็กทรอนิกส์ |
| Model Limits: ตัวอย่าง Cutoff หรือ Region ไม่ครอบคลุม พร้อมเหตุผลเตือน | **PASS** | EE07 `VG=1` → `CUTOFF` (`model_valid=true`); EE02 `VDD=6` → `WARNING`, `model_valid=false` เพราะ `VDS < VGS − VP` |

ER-06: เหตุผลทุกข้อในเอกสารนี้อธิบายจากสมการ/วงจร (Bias Line, overdrive, negative feedback, region) ไม่ได้อ้างเพียงว่าโปรแกรมรายงาน PASS

---

## หลักฐานภาพหน้าเว็บจริง (Desktop ↔ repo hash ตรงกัน)

| ไฟล์ใน repo | สำเนาบน Desktop | เนื้อหาที่แสดง |
|---|---|---|
| `outputs/lab06_web_ui.png` | `JFET06_Web_UI.png` | หน้าเว็บเต็ม เคสเริ่มต้น EE01 |
| `outputs/lab06_ee03_divider.png` | `JFET06_EE03_Divider.png` | EE03 JFET Divider (`VG=3 ≠ VGS=−1.127`) |
| `outputs/lab06_ee06_dmosfet_divider.png` | `JFET06_EE06_Divider.png` | EE06 d-MOSFET Divider (`VGS=+0.747`) |
| `outputs/lab06_ee08_emosfet_divider.png` | `JFET06_EE08_Divider.png` | EE08 e-MOSFET Divider (Square-law) |
| `outputs/lab06_warning_vdd6.png` | `JFET06_Warning_VDD6.png` | EE02 `VDD=6` → WARNING |
| `outputs/lab06_cutoff_vg1.png` | `JFET06_Cutoff_VG1.png` | EE07 `VG=1` → CUTOFF |
| `outputs/lab06_api_evidence.txt` | `JFET06_API_Evidence.txt` | บันทึกผล API จริงทั้ง 9 เคส + Sensitivity + Invalid |
| `docs/lab06_validation.md` | `JFET06_Validation.md` | เอกสารหลักฐานนี้ |

ตรวจ hash ด้วย `Get-FileHash` ทั้งสองฝั่งต้องตรงกันทุกคู่ (ดู_results ใน README / session สุดท้าย)

---

## ข้อควรตรวจด้วยตนเองก่อนส่งอาจารย์

1. ตรวจสมการมือในข้อ ER-02 ทุกขั้น โดยเฉพาะ `VG ≠ VGS` ใน Divider และ `VG ≈ VD` ใน Feedback
2. ตรวจขอบเขต `VGS ≤ 0` ของ JFET, `VT > 0` ของ e-MOSFET และเงื่อนไข `VDSQ ≥ VGSQ − VP / VGSQ − VT`
3. ลองเปลี่ยน Input บนหน้าเว็บแล้วเทียบตัวเลขที่แสดงกับ `outputs/lab06_api_evidence.txt` และคำนวณมือของตนเอง
