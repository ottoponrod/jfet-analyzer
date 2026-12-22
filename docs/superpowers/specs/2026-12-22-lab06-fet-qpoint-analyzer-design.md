# Lab 06 · FET Bias & Q-Point Analyzer — Design (Step 1)

วันที่: 2026-12-22 · อ้างอิงใบงาน: `C:\Users\B6809737\Downloads\Lab06_FET_AI_Development_2-2569.html`
ต่อยอดจาก repo เดิม `jfet-analyzer` (Lab 05 · JFET Self-Bias, 35 unittest ผ่าน, push ที่ `9d756d9`)

## 1. Intent และที่มา

ผู้ใช้ต้องการต่อยอดโปรเจกต์ JFET จาก Lab 05 เป็น **Lab 06 · FET Bias & Q-Point Analyzer** แบบ **Web UI** และให้เริ่มจาก **Step 1 ของการออกแบบ** (วางสถาปัตยกรรมให้ครบ 9 เคสก่อนเขียนโค้ดเคสใดเคสหนึ่ง)

เป้าหมายทางวิศวกรรมตามใบงาน: ผู้ใช้เลือกชนิด FET 3 ตระกูล (`JFET`, `d-MOSFET`, `e-MOSFET`) + วิธีไบอัสที่เหมาะสม ได้ผล `IDQ, VGSQ, VDSQ` และ `VG, VS, VD` พร้อม **สมการที่ใช้ / การแทนค่า / รากฟิสิกส์ที่เลือก / Operating Status** และเห็นว่าจุด Q เกิดจาก **จุดตัด Device Transfer × Bias Line** บนแกน `VGS–ID` แล้วสอดคล้องกับ **DC Drain Load Line** บนแกน `VDS–ID` แยกต่างหาก

ผู้ใช้ต้องตรวจสมการ ค่าตัวเลข และขอบเขตด้วยตนเองก่อนนำผลไปส่งอาจารย์ ทุกค่าในเอกสารนี้จึงคำนวณและตรวจสอบแล้วจากสมการจริง (ดู §6)

## 2. เป้าหมาย / ไม่ทำ / ข้อควรระวัง

**Goals**
- ครบ `EE01–EE09` (3 ตระกูล × 4 วิธีไบอัสตามตารางใบงาน) ผ่าน Web UI ที่ออกแบบเอง
- สมการถูกต้อง หน่วยชัด (`V`, `kΩ`, `mA`, `mA/V²`, `mA·kΩ = V`), เลือกรากทางฟิสิกส์, ตรวจ Operating Region ทุกครั้ง
- กราฟ 2 ระบบพิกัดแยกกัน + Schematic ที่ต่อขา G/D/S และ `RG/RD/RS/R1/R2` ถูกต้องตามวงจรจริง
- ผลตัวเลข/กราฟ/สถานะอ้างอิง **Input ปัจจุบัน** เสมอ (ER-01) ไม่ใช่ค่าคงที่หรือแคช
- หลักฐานครบ ER-01..ER-06: Coverage 9 เคส, อ้างอิงสมการ ≥3 ตัวอย่างครบ 3 ตระกูล, Sensitivity, Cutoff/Warning พร้อมเหตุผลทางอิเล็กทรอนิกส์ที่เขียนเอง

**Non-goals**
- ไม่ใช้ AC small-signal, ngspice, scipy, Pandas, Flask หรือ Framework ภายนอก
- ไม่ทำ P-channel, MOSFET level-3, channel-length modulation, body effect หรือ temperature model
- ไม่แก้พฤติกรรม/ค่าตั้งต้น/exit code ของ CLI Lab 05 (`src/cli.py` และ 35 tests เดิมต้องยังผ่านเหมือนเดิม)
- ไม่บังคับ Layout ให้เหมือนภาพตัวอย่างในใบงาน

**Anti-goals (สิ่งที่ทำให้งานล้มเหลวแม้โค้ดจะรันได้)**
- เอา hardcoded ค่าจาก Lab 05 หรือค่าตารางอ้างอิงกลับมาแสดงแทนการคำนวณจาก Input จริง
- วาด Shockley ตัดกับ Drain Load Line บนแกนเดียวกัน (ผิด ER-04 ตามที่ใบงานเตือนชัด)
- ประกาศ `VALID` โดยไม่ตรวจ `VDS >= VGS - VP` / `VGS - VT` (ผิด ER-02)
- ใช้ Shockley กับ e-MOSFET หรือใช้ `VGS > 0` กับ JFET โดยไม่ปฏิเสธ
- สับสน **Self-Bias** (Gate ลงกราวด์ + `RS`) กับ **Drain-to-Gate Feedback** (Gate ต่อ Drain ผ่าน `RG`, Source ลงกราวด์)

**Constraints**
- Python Standard Library เป็นแกนคำนวณและเซิร์ฟเวอร์ (`http.server`, `json`, `math`, `unittest`) — ไม่เพิ่ม dependency
- หน่วยคงที่ตาม Lab 05: `mA / kΩ / V` (`mA·kΩ = V`), `K` ของ e-MOSFET ใน `mA/V²`
- ทำงานบน `main` ใน place, commit/push หลังแต่ละขั้นที่เสร็จ และตอบภาษาไทย

## 3. Approaches และทางเลือกที่ผู้ใช้เลือก

| ทางเลือก | รูปแบบ | ข้อดี / ข้อเสีย |
|---|---|---|
| **A (เลือก)** | Python stdlib `http.server` เป็น backend + หน้าเว็บ HTML/CSS/JS (SVG) | สมการทั้งหมดอยู่ใน `src/` ของ Python อันเดียว → ตรงกับ 35 unittest และ CLI Lab 05 ไม่มีสองแหล่งความจริง; ไม่ต้องติดตั้งแพ็กเกจ; วาดกราฟ/Schematic เป็น SVG คมชัดและอัปเดตทันที; เสียค่าเพียงต้องรัน `python app.py` ก่อนเปิดเบราว์เซอร์ |
| B | ไฟล์ `index.html` เปิดตรง ๆ สมการใน JavaScript | เปิดง่ายสุด แต่ต้องเขียนสมการ/bisection/region check ซ้ำใน JS → สองแหล่งความจริง เสี่ยงค่าคลาดกับ CLI และต้องดูแลเทสต์สองชุด |
| C | Flask + matplotlib server-rendered | เพิ่ม dependency ที่ใบงานไม่ได้บังคับ หน้าเว็บอัปเดตไม่ลื่นเท่า SVG และยังต้องรันเซิร์ฟเวอร์เหมือน A |

ผู้ใช้ยืนยันเลือก **A** เมื่อ 2026-12-22

## 4. โครงสร้างโมดูลและหน้าที่

รักษาไฟล์ Lab 05 เดิมไว้ทั้งหมด (`src/cli.py`, `src/jfet_model.py`, `src/self_bias.py`, `src/report.py`, `src/validation.py`, `tests/*`) เพื่อไม่ให้ AC-03..AC-06 ของ Lab 05 เปลี่ยน แล้วเพิ่มส่วนต่อยอด:

```text
jfet-analyzer/
├─ app.py                       # จุดเริ่มต้น: python app.py -> http://127.0.0.1:8000
├─ src/
│  ├─ (ไฟล์ Lab 05 เดิม 5 ไฟล์ — ไม่เปลี่ยนพฤติกรรม)
│  ├─ fet_model.py              # Shockley / Square-law + domain + cutoff + ชุดข้อมูล Transfer
│  ├─ bias_solver.py            # สมการไบอัส A - B*ID, หาราก, Region check, Node voltages, เส้นกราฟ
│  ├─ cases.py                  # นิยาม EE01-EE09: device/bias/preset/unit/คำอธิบายสมการ
│  └─ web_server.py             # http.server: ไฟล์ static + POST /api/analyze + GET /api/cases
├─ web/
│  ├─ index.html                # โครงหน้าเว็บ (เลือกเคส/อุปกรณ์/วงจร, ปรับค่า, ผลลัพธ์, กราฟ, Schematic)
│  ├─ styles.css                # styling เอง ไม่ใช้ framework
│  └─ app.js                    # เรียก API, วาด SVG 2 กราฟ + Schematic, แสดงสมการ/แทนค่า/เหตุผล
├─ tests/
│  ├─ (ชุดทดสอบ Lab 05 เดิม 35 ตัว)
│  ├─ test_fet_model.py         # 3 ตระกูล + domain/cutoff/หน่วย
│  ├─ test_bias_solver.py       # 9 เคส + รากฟิสิกส์ + region/warning/cutoff/error + sensitivity
│  ├─ test_cases.py             # ตรวจตาราง EE01-EE09 ตรงใบงาน
│  └─ test_web_api.py           # HTTP /api/analyze, /api/cases, 400 สำหรับ input ผิด
├─ docs/
│  ├─ (ของ Lab 05 เดิม)
│  ├─ lab06_validation.md       # หลักฐาน ER-01..ER-06 (ทำหลัง implement)
│  └─ superpowers/specs/2026-12-22-lab06-fet-qpoint-analyzer-design.md  # เอกสารนี้
└─ outputs/                     # กราฟ/แคปหลักฐาน Lab 06 (ทำหลัง implement)
```

**ความรับผิดชอบของแต่ละโมดูล**
- `fet_model.py`: รับ `(device, params, vgs)` → คืน `ID` (mA) และบอกว่าอยู่ในโดเมนโมเดลหรือ cutoff; ให้ `sample_transfer()` สำหรับกราฟTransfer; ไม่รู้เรื่องวงจรไบอัส
- `bias_solver.py`: รับคำขอที่ validate แล้ว → คืน `result` dictionary เดียวที่เป็นแหล่งเดียวของตัวเลข/กราฟ/สถานะ (ER-03); ไม่แตะไฟล์หรือ HTTP
- `cases.py`: ข้อมูลตั้งต้น `EE01–EE09` และกฎ device×bias ที่อนุญาต; ไม่คำนวณ Q
- `web_server.py`: แปลง JSON → เรียก `bias_solver.solve_qpoint()` → JSON หรือ HTTP 400; serve ไฟล์ใน `web/`; ไม่มีตรรกะไฟฟ้า
- `web/app.js`: แสดงผลและวาด SVG จาก JSON ที่ได้ (**ไม่คำนวณสมการไฟฟ้าเอง**)

## 5. สมการ โดเมน และสถานะ (สเปกที่ต้องตรงใบงาน)

### 5.1 โมเดลอุปกรณ์ (N-channel)

| ตระกูล | สมการ Transfer | โดเมนนำกระแส | Cutoff / ข้อจำกัด |
|---|---|---|---|
| `jfet` | `ID = IDSS(1 − VGS/VP)²` | `VP ≤ VGS ≤ 0` | `VGS ≤ VP` → `ID=0` (cutoff); **`VGS > 0` → ERROR** (reverse-biased gate อยู่นอกแบบจำลอง Lab 06) |
| `dmosfet` | `ID = IDSS(1 − VGS/VP)²` | `VGS ≥ VP` (รวม `VGS ≥ 0`) | `VGS ≤ VP` → `ID=0` (cutoff); อนุญาต `VG` บวกตาม EE04/EE06 |
| `emosfet` | `ID = K(VGS − VT)²` | `VGS > VT` | `VGS ≤ VT` → **CUTOFF** (ห้ามใช้ Shockley แทน) |

พารามิเตอร์: `IDSS > 0`, `VP < 0` (นิยาม `VP = VGS(off)` ติดลบ), `K > 0` ใน `mA/V²`, `VT > 0` (N-channel enhancement), `VDD > 0`, `RD > 0`, `RS ≥ 0`, `RG > 0`, `R1,R2 > 0`

### 5.2 ความสัมพันธ์ไบอัส (รูปแบบเดียวกัน `VGS = A − B·ID`)

| Bias | วงจร | `A` | `B` | หมายเหตุ |
|---|---|---|---|---|
| `fixed` | `VGG`/`VG` จ่าย Gate, Source ลงกราวด์ (`RS=0`) | `VG` | `0` | `VGS=VG`; รับ `VG` ได้ทั้งลบ/ศูนย์/บวกตามตระกูล |
| `self` | Gate ลงกราวด์, `RS` ที่ Source | `0` | `RS` | `VGS = −ID·RS` (ไม่ใช่ feedback) |
| `divider` | `R1` จาก `VDD` ไป Gate, `R2` Gate ไปกราวด์, `RS` ที่ Source | `VDD·R2/(R1+R2)` | `RS` | `VG ≠ VGS` เมื่อมีกระแส; ต้องแสดงทั้งสองค่า |
| `feedback` | Drain ต่อ Gate ผ่าน `RG`, Source ลงกราวด์ (`RS=0`), `IG≈0` | `VDD` | `RD` | `VGS ≈ VG ≈ VD = VDD − ID·RD` |

**ข้อจำกัดของแต่ละวงจร (ข้อตัดสินของผู้ออกแบบ):** `fixed` และ `feedback` บังคับ `RS = 0` (Source ลงกราวด์ตามชื่อวงจร) · `self` บังคับ `RS > 0` (กันเส้น Bias Line หารด้วยศูนย์) · `divider` ต้อง `R1 > 0, R2 > 0` และอนุญาต `RS ≥ 0` (ถ้า `RS=0` จะเป็น Divider แบบ Source ลงกราวด์ ซึ่ง `B=0` และคำนวณได้ปกติ) · `feedback` ต้อง `RG > 0` เพื่อให้แสดงใน Schematic ตรงวงจรจริง แม้ `IG≈0` ทำให้ `RG` ไม่เข้าสมการ Q

Node voltages (ทุกเคส): `VS = ID·RS`, `VD = VDD − ID·RD`, `VDS = VDD − ID(RD + RS) = VD − VS`
อธิบาย `RG`: `IG ≈ 0` จึงไม่มี drop บน `RG` ใน DC → `VG ≈ VD`; `RG` ไม่ปรากฏในสมการ Q แต่ต้องแสดงใน Schematic และคำอธิบาย

### 5.3 การหารากทางฟิสิกส์

- กรณี `B = 0` (Fixed): `VGS = A` ตรง ๆ แล้วตรวจโดเมน; ถ้าอยู่นอกโดเมน → ERROR/CUTOFF ตามตระกูล
- กรณี `B > 0`: bisection บน `ID` ในช่วง `[0, (A − VGS_min)/B]` โดย `VGS_min = VP` (JFET/d-MOSFET) หรือ `VGS_min = VT` (e-MOSFET); ฟังก์ชัน `f(ID) = ID_device(A − B·ID) − ID` เปลี่ยนเครื่องหมายจาก `+` ที่ `ID=0` เป็น `−` ที่ขอบบน → มีรากเดียวในโดเมนฟิสิกส์
- **รากที่สองจากสมการกำลังสอง** (เช่น Lab 05 J4: `2` กับ `8` mA, EE03: `4.127` กับ `11.873` mA, EE08: `2` กับ `18` mA, EE09: `4` กับ `6.25` mA) ถูกปฏิเสธเพราะให้ `VGS < VP` หรือ `VGS < VT` (นอกโดเมน) ระบบจะคำนวณและแสดง `rejected_root` พร้อมเหตุผลเพื่อการเรียนรู้ (ER-02/ER-06)
- ถ้า `A ≤ VGS_min` (เช่น e-MOSFET `VG ≤ VT` หรือ JFET `VG ≤ VP`) → **CUTOFF**: `IDQ=0`, `VGSQ=A`, `VDSQ=VDD`, อธิบายว่าอุปกรณ์ปิดและกระแสเป็นศูนย์ สอดคล้องกับสมการไบอัส

### 5.4 Operating Region และ Status

| Status | เงื่อนไข | ความหมาย / exit |
|---|---|---|
| `VALID` | มีรากในโดเมน และ `VDSQ ≥ VGSQ − VP` (JFET/d-MOSFET) หรือ `VDSQ ≥ VGSQ − VT` (e-MOSFET) | แบบจำลอง saturation ใช้ได้ / API 200 |
| `WARNING` | มีรากในโดเมนแต่ `VDSQ < VGSQ − VP` (หรือ `−VT`) หรือ `VDSQ < 0` | **ไม่อนุญาตยืนยันว่าเป็น Q ที่ใช้ได้**; อธิบายว่าอุปกรณ์อยู่ในโหมด triode/ohmic หรือแหล่งจ่ายไม่เพียงพอ สมการ Shockley/Square-law แบบ saturation ไม่ครอบคลุม / API 200 พร้อม `model_valid=false` |
| `CUTOFF` | `VGS ≤ VP` (JFET/d-MOSFET) หรือ `VGS ≤ VT` (e-MOSFET) | `IDQ = 0`, `model_valid = true` (แบบจำลองระบุได้ชัดว่าอุปกรณ์ปิด เป็นจุด DC ที่ใช้ได้แต่ไม่นำกระแส ไม่ใช่ผลที่ "ยังไม่รับรอง" เหมือน WARNING), อธิบายเหตุผลทางอิเล็กทรอนิกส์ / API 200 |
| `ERROR` | Input ผิดช่วง, คู่ device×bias ไม่รองรับ, `case` ไม่ตรงกับ `device`/`bias`, JFET `VGS>0`, ไม่มีรากในโดเมน | ไม่แสดงผล Q/กราฟ, ข้อความ error ชัด / API 400 |

**ข้อตัดสินของผู้ออกแบบเรื่อง `case` กับ `device`/`bias`:** ทั้งสามตัวเลือกใน UI มีความหมาย 1:1 กับ 9 เคส `EE01–EE09` ฝั่ง API ถ้ามี `case` จะโหลด preset ของเคสนั้นก่อน แล้วนำค่า field ที่ส่งมาเขียนทับ (เฉพาะพารามิเตอร์ไฟฟ้า) แต่ถ้า `device` หรือ `bias` ที่ส่งมา **ไม่ตรงกับเคส** จะตอบ `ERROR` (HTTP 400) เพื่อไม่ให้ผล/ชื่อเคส/สมการอ้างอิงคนละชุด Input กับ ER-03 ส่วนใน UI เมื่อผู้ใช้เปลี่ยน Device หรือ Bias หน้าเว็บจะสลับไปเคสแรกที่รองรับคู่นั้นโดยอัตโนมัติ |

## 6. ตารางเคส EE01–EE09 และค่าที่ตรวจแล้วด้วยมือ

ค่าตั้งต้นของ EE01/EE05 เลือกเองตามใบงานและอธิบายได้; ที่เหลือเป็นชุดอ้างอิงจากใบงาน §08 ทุกค่าคำนวณจากสมการ §5 แล้ว (หน่วย `V`, `kΩ`, `mA`, `K` ใน `mA/V²`):

| เคส | Device / Bias | Input ตั้งต้น | ผลที่คาด (ตรวจมือ) | Status |
|---|---|---|---|---|
| EE01 | JFET Fixed | `VDD=15, RD=2, RS=0, IDSS=8, VP=-4, VG=-2` | `ID=8(1-0.5)²=2.000`, `VGS=-2.000`, `VD=VDS=11.000` (`VGS−VP=2`) | VALID |
| EE02 | JFET Self | `VDD=15, RD=2, RS=1, IDSS=8, VP=-4` | `(x-2)(x-8)=0` → `ID=2.000`, `VGS=-2.000`, `VS=2.000`, `VD=11.000`, `VDS=9.000` (ราก `8` rejects: `VGS=-8<VP`) | VALID |
| EE03 | JFET Divider | `VDD=15, RD=1, RS=1, IDSS=8, VP=-4, R1=400, R2=100` | `VG=3.000`; `ID²−16ID+49=0` → `ID=4.127`, `VGS=−1.127`, `VS=4.127`, `VD=10.873`, `VDS=6.746` (ราก `11.873` rejects: `VGS=−8.873<VP`); `VG≠VGS` | VALID |
| EE04 | d-MOSFET Fixed | `VDD=15, RD=0.5, RS=0, IDSS=8, VP=-4, VG=+1` | `ID=8(1.25)²=12.500`, `VGS=+1.000`, `VD=VDS=8.750` (`VGS−VP=5`) → `VGS` บวกใช้ได้ | VALID |
| EE05 | d-MOSFET Self | `VDD=15, RD=0.5, RS=0.4, IDSS=8, VP=-4` | `ID²−32.5ID+100=0` → `ID=3.441`, `VGS=−1.377`, `VS=1.377`, `VD=13.279`, `VDS=11.902` (ราก `29.059` rejects) | VALID |
| EE06 | d-MOSFET Divider | `VDD=15, RD=0.5, RS=0.2, IDSS=8, VP=-4, R1=400, R2=100` | `VG=3.000`; `ID²−120ID+1225=0` → `ID=11.266`, `VGS=0.747`, `VS=2.253`, `VD=9.367`, `VDS=7.114` (ราก `108.734` rejects) | VALID |
| EE07 | e-MOSFET Fixed | `VDD=15, RD=2, RS=0, VT=2, K=1, VG=+4` | `ID=1(4−2)²=4.000`, `VGS=+4.000`, `VD=VDS=7.000` (`VGS−VT=2`); ถ้า `VG<2` → CUTOFF | VALID |
| EE08 | e-MOSFET Divider | `VDD=15, RD=2, RS=0.5, VT=2, K=0.5, R1=200, R2=100` | `VG=5.000`; `ID²−20ID+36=0` → `ID=2.000`, `VGS=4.000`, `VS=1.000`, `VD=11.000`, `VDS=10.000` (ราก `18` rejects: `VGS=−4<VT`) | VALID |
| EE09 | e-MOSFET Feedback | `VDD=12, RD=2, RS=0, VT=2, K=1, RG=100` | `4ID²−41ID+100=0` → `ID=4.000`, `VGS≈VG≈VD=4.000`, `VDS=4.000` (`VGS−VT=2`; ราก `6.25` rejects: `VGS=−0.5<VT`) | VALID |

ตัวอย่าง Sensitivity / Model limit ที่จะใช้เป็นหลักฐาน (ER-06):
- EE02 ปรับ `RS: 1 → 1.5 kΩ` → `ID: 2.000 → 1.509 mA`, `VGS: −2.000 → −2.263 V`, `VDS: 9.000 → 9.720 V` (เส้น Bias ชันขึ้น → จุดตัดเลื่อนไปทาง `VGS` ลบกว่า → `ID` ลด)
- EE02 ปรับ `VDD: 15 → 6 V` → `VDSQ=0.000 < VGS−VP=2.000` → **WARNING** (แบบจำลอง saturation ใช้ไม่ได้)
- EE07 ปรับ `VG: 4 → 1 V` (`< VT=2`) → **CUTOFF**, `IDQ=0`, `VDSQ=15 V`

## 7. Web UI และ API

### 7.1 หน้าจอ (ออกแบบเอง  ไม่ใช้ template)

```text
Lab 06 · FET Bias & Q-Point Analyzer
[ เลือกเคส EE01..EE09 ]  [ Device: JFET | d-MOSFET | e-MOSFET ]  [ Bias: Fixed | Self | Divider | Feedback ]
[ กล่อง Input ตามวงจรที่เลือก พร้อมหน่วย V / kΩ / mA / mA/V² + คำอธิบายว่าตัวไหนส่งผลต่อสมการใด ]
┌───────────────────────────────┬────────────────────────────────────────┐
│ Schematic SVG                 │ ผล Q: IDQ, VGSQ, VDSQ, VG, VS, VD      │
│ ต่อ G/D/S + RG/RD/RS/R1/R2    │ Status: VALID / WARNING / CUTOFF / ERROR│
│ ไฮไลต์ตัวต้านทานที่ใช้จริง     │ สมการ + แทนค่า + รากที่ปฏิเสธ + เหตุผล  │
├───────────────────────────────┴────────────────────────────────────────┤
│ กราฟ A: VGS (V) – ID (mA)   Transfer × Bias Line → Q(VGSQ, IDQ)        │
│ กราฟ B: VDS (V) – ID (mA)   DC Drain Load Line → Q(VDSQ, IDQ)           │
└─────────────────────────────────────────────────────────────────────────┘
```

- เปลี่ยนค่าแล้วกด **คำนวณ** (และกด Enter ได้) → เรียก `/api/analyze` ใหม่ทุกครั้ง → ตัวเลข กราฟ สถานะอัปเดตจาก Input ปัจจุบัน (ER-01/ER-03)
- กราฟ A: เส้น Transfer ตามตระกูล (Shockley หรือ Square-law) + Bias Line (`B=0` → เส้นตั้งที่ `VG`; `B>0` → เส้น `ID=(A−VGS)/B`) + จุด Q
- กราฟ B: เส้น `ID=(VDD−VDS)/(RD+RS)` จาก `(0, VDD/(RD+RS))` ถึง `(VDD, 0)` + จุด Q — **ไม่นำ Transfer มาพล็อตบนแกนนี้** (ER-04)
- Schematic SVG แยกสัญลักษณ์ JFET (channel + gate arrow) กับ MOSFET (gate แยกฉนวน, channel เส้นทึบสำหรับ d-MOSFET / เส้นประสำหรับ e-MOSFET) และแสดง connection ตาม `bias` จริง
- กรณี `WARNING`/`CUTOFF`/`ERROR` แสดงคำอธิบายทางอิเล็กทรอนิกส์เป็นภาษาไทยที่เขียนเอง (ไม่ใช่แค่คำว่า PASS) และกราฟแสดงข้อจำกัดชัดเจน

### 7.2 API contract

- `GET /` → `web/index.html`
- `GET /api/cases` → รายการ `EE01–EE09` พร้อม preset, หน่วย และคำอธิบาย
- `POST /api/analyze` รับ JSON:
  `{"case":"EE02","device":"jfet","bias":"self","vdd_v":15,"rd_kohm":2,"rs_kohm":1,"rg_kohm":100,"r1_kohm":400,"r2_kohm":100,"vg_v":0,"idss_ma":8,"vp_v":-4,"vt_v":2,"k_ma_per_v2":1}`
  (ส่งเฉพาะค่าที่เกี่ยวข้องกับวงจรก็ได้ ที่เหลือเติมจาก preset ของเคส)
- ตอบ 200 พร้อม:
  `{"status":"VALID|WARNING|CUTOFF","model_valid":true|false,"device":"...","bias":"...","equation":"...","substitution":"...","explanation_th":"...","q":{"idq_ma":...,"vgsq_v":...,"vdsq_v":...,"vg_v":...,"vs_v":...,"vd_v":...},"rejected_root":{...}|null,"transfer_curve":[{"vgs_v":...,"id_ma":...}],"bias_line":[{"vgs_v":...,"id_ma":...}],"drain_load_line":[{"vds_v":...,"id_ma":...}]}`
- ตอบ 400 พร้อม `{"status":"ERROR","message":"..."}` เมื่อ input ผิด หรือคู่ device×bias ไม่รองรับ
- เซิร์ฟเวอร์ผูก `127.0.0.1` ค่าเริ่มต้นพอร์ต `8000` (`python app.py --port 8080` ได้) ปิดได้ด้วย Ctrl+C

## 8. ลำดับการ implement และหลักฐาน (ทำหลังอนุมัติ design นี้)

1. `src/fet_model.py` + `tests/test_fet_model.py` — 3 ตระกูล, โดเมน, cutoff
2. `src/bias_solver.py` + `src/cases.py` + `tests/test_bias_solver.py` / `test_cases.py` — ครบ 9 เคส + รากฟิสิกส์ + region + sensitivity
3. `src/web_server.py` + `app.py` + `tests/test_web_api.py` — API + serve UI
4. `web/index.html` + `web/styles.css` + `web/app.js` — UI, กราฟ SVG 2 แกน, Schematic
5. `docs/lab06_validation.md` + แคปหน้าเว็บ/กราฟจริงลง `outputs/` และ Desktop `JFET06_*` — หลักฐาน ER-01..ER-06 + อัปเดต `README.md` วิธีเปิดระบบ และ push ทุกขั้น

## 9. สิ่งที่ยังเปิดให้ผู้สร้างตัดสินเอง (builder's calls)

- รูปแบบสี/ตัวอักษรของหน้าเว็บและขนาด SVG (ไม่มีข้อกำหนดจากใบงาน)
- รายละเอียดการจัดรูปข้อความสมการ/แทนค่าในหน้าเว็บ ให้อ่านเข้าใจได้ตรงกับข้อมูลจาก API
- จำนวนจุดตัวอย่างของเส้นกราฟ (เช่น 81–121 จุด) และ formatting ทศนิยม 3 ตำแหน่ง
- วิธีจัดกลุ่ม input ที่ไม่ใช้ในวงจรที่เลือก (ซ่อนหรือแสดงแบบDisabled พร้อมคำอธิบาย) — เลือกซ่อนเพื่อลดสับสน และแสดงเฉพาะตัวที่ใช้จริง พร้อมคำอธิบาย `RG` ใน Feedback

## 10. ข้อตัดสินที่ผู้ออกแบบทำเอง (ขอให้ตรวจตอนอ่านเอกสาร)

จากการให้ reviewer อ่าน design doc แล้วชี้ 3 จุดที่ต้องระบุให้ชัด ผมตัดสินดังนี้ (ไม่เปลี่ยนโจทย์หรือข้อกำหนดของใบงาน):

1. **`CUTOFF` มี `model_valid = true`** — Cutoff เป็นผลที่แบบจำลองระบุได้ชัดเจนว่า `IDQ = 0` (จุด DC ที่ใช้ได้แต่ไม่นำกระแส) จึงไม่จัดอยู่ในกลุ่ม "ผลยังไม่รับรอง" แบบ `WARNING` ที่ `model_valid = false`
2. **`case` เป็น preset และต้องตรงกับ `device`/`bias`** — API โหลด preset ตาม `case` แล้วให้พารามิเตอร์ไฟฟ้าเขียนทับได้ แต่ถ้า `device`/`bias` ขัดกับ `case` จะคืน ERROR (HTTP 400) เพื่อรักษา ER-03; UI จะสลับเคสอัตโนมัติเมื่อเปลี่ยน Device/Bias
3. **บังคับข้อจำกัด `RS` ตามวงจร** — Fixed/Feedback ต้อง `RS=0`, Self ต้อง `RS>0`, Divider อนุญาต `RS≥0` และ `R1,R2>0`, Feedback ต้อง `RG>0` (กัน degenerate case และให้ Schematic ตรงวงจรจริง)
