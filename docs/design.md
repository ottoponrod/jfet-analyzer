# JFET Analyzer — Design Requirements

> หมายเหตุที่มา: ผู้เขียนเขียน `docs/ideas.md` ส่วน `Before AI` ด้วยตนเองแล้ว และยอมรับข้อเสนอใน `AI Review` 7 ข้อ สำหรับ Step 3 นี้ผู้เขียนแจ้งว่าบางส่วนทำด้วยตนเองไม่ได้เพราะยากไป จึงให้ AI ร่างจากส่วนที่ผู้เขียนยอมรับแล้ว **ผู้เขียนต้องตรวจสมการ ค่าตัวเลข และขอบเขตด้วยตนเองก่อนนำไปใช้จริง**

## Problem Statement

นักศึกษาไฟฟ้าปี 2 ที่นึกภาพสมการ JFET ไม่ออก ต้องการโปรแกรม CLI ที่รับพารามิเตอร์ N-channel JFET แบบ self-bias แล้วคำนวณ Q-point ได้ตรวจสอบได้ พร้อมพล็อตกราฟ \(I_D\) (mA) เทียบ \(V_{GS}\) (V) ตั้งแต่ \(V_P\) ถึง 0 โดยแสดงจุด Q และเส้น self-bias บนกราดด้วย ประโยชน์คือเห็นความสัมพันธ์ระหว่าง \(V_{GS}\) กับ \(I_D\) และรู้ทันทีว่าแบบจำลอง saturation ยังใช้ได้หรือไม่ แทนการได้ตัวเลขที่ดูเหมือนถูกแต่ใช้ไม่ได้จริง

## Input / Output Contract

ระบบเลือกใช้หน่วย **mA, kΩ, V** ตลอด (ห้ามผสมกับ SI โดยไม่แปลง)

| รายการ | สัญลักษณ์ | หน่วย | ขอบเขตที่ยอมรับ | หมายเหตุ |
|---|---|---|---|---|
| Input | `IDSS` | mA | `> 0` | กระแสที่ \(V_{GS}=0\) |
| Input | `VP` | V | `< 0` | pinched-off voltage ของ N-channel |
| Input | `VDD` | V | `> 0` | แหล่งจ่าย |
| Input | `RD` | kΩ | `> 0` | ตัวต้านทาน drain |
| Input | `RS` | kΩ | `> 0` | ตัวต้านทาน source |
| Input (สแกน) | `VGS` | V | \(V_P \le V_{GS} \le 0\) | ใช้สร้าง transfer curve ไม่ใช่ค่าที่ป้อนคู่กับ `ID` |
| Output | `IDQ` | mA | ผลลัพธ์ | รากที่อยู่ในช่วงฟิสิกส์ |
| Output | `VGSQ` | V | ผลลัพธ์ | \(=-I_{DQ}R_S\) |
| Output | `VD` | V | ผลลัพธ์ | \(=V_{DD}-I_{DQ}R_D\) |
| Output | `VS` | V | ผลลัพธ์ | \(=I_{DQ}R_S\) |
| Output | `VDSQ` | V | ผลลัพธ์ | \(=V_{DD}-I_{DQ}(R_D+R_S)\) |
| Output | `status` | — | `VALID` / `WARNING` / `ERROR` | `WARNING` เมื่อโมเดลไม่ครอบคลุม; `ERROR` เมื่อ input ผิด |

**สมการที่ใช้:** \(I_D=I_{DSS}\left(1-\dfrac{V_{GS}}{V_P}\right)^2\) สำหรับ \(V_P\le V_{GS}\le0\); ที่ \(V_{GS}\le V_P\) ให้ \(I_D=0\); self-bias ใช้ \(V_{GS}=-I_DR_S\); ตรวจ saturation ด้วย \(V_{DS}\ge V_{GS}-V_P\)

## Functional Requirements

- **FR-01 (Transfer curve):** รับ `IDSS`, `VP` และช่วง \(V_{GS}\) แล้วสร้างชุดข้อมูล \(I_D(V_{GS})\) ด้วย loop/array ในช่วง \(V_P\le V_{GS}\le0\) **Input:** `IDSS` (mA), `VP` (V) **Output:** ตารางจุด \(V_{GS},I_D\) และกราฟ `ID (mA) vs VGS (V)`
- **FR-02 (Self-bias Q-point):** รับ `VDD`, `RD`, `RS`, `IDSS`, `VP` แล้วแก้ \(V_{GS}=-I_DR_S\) ร่วมกับ Shockley ด้วย bisection โดยเลือกเฉพาะรากที่ \(V_P\le V_{GS}\le0\) **Input:** 5 ค่าข้างต้น **Output:** `IDQ, VGSQ, VD, VS, VDSQ`
- **FR-03 (Region check):** จากผล FR-02 ให้ตรวจ \(V_{DS}\ge V_{GS}-V_P\); ถ้าไม่ผ่านให้คืน `WARNING` พร้อมข้อความว่าแบบจำลองไม่ครอบคลุม **Input:** ผลลัพธ์ FR-02 **Output:** `status` และข้อความ
- **FR-04 (Input validation):** ตรวจสัญญาณและค่าศูนย์ตามตาราง Input; ถ้าผิดให้คืน `ERROR` และ **ไม่แสดงผลคำนวณหรือกราฟ** **Input:** ค่าที่ผู้ใช้ป้อน **Output:** ข้อความ error
- **FR-05 (Plot):** พล็อต transfer curve พร้อมจุด Q \((V_{GSQ},I_{DQ})\) และเส้น self-bias \(V_{GS}=-I_DR_S\) บันทึกเป็น `outputs/transfer_curve.png` โดยมี label แกนพร้อมหน่วย **Input:** ผล FR-01/FR-02 **Output:** ไฟล์ PNG

## Non-functional Requirements

- **NFR-01 (Units):** ใช้ mA/kΩ/V สอดคล้องทั้งระบบ; ถ้ารับค่า SI ต้องแปลงก่อนคูณ และแสดงหน่วยกำกับทุกผลลัพธ์
- **NFR-02 (No false success):** ห้ามแสดงผลสำเร็จเมื่อ input ผิดขอบเขต หรือเมื่อ \(V_{DS}<V_{GS}-V_P\); ต้องเป็น `ERROR` หรือ `WARNING` ตามกรณี
- **NFR-03 (Feasibility):** ใช้ Python 3.13 + matplotlib ที่ติดตั้งไว้เท่านั้น; ไม่เพิ่ม web framework, ngspice หรือ dependency อื่น; เสร็จภายใน 3 ชั่วโมง
- **NFR-04 (Verifiability):** ผล self-bias ต้องเทียบด้วยมือได้; bisection ให้มีค่าความคลาดเคลื่อนไม่เกิน \(10^{-6}\) mA

## Acceptance Criteria

| # | Input | Expected Behavior |
|---|---|---|
| AC-01 | `IDSS=8 mA`, `VP=-4 V`, สแกน `VGS=0` | \(I_D=8.000\) mA (`IDSS`) และ status `VALID` |
| AC-02 | `IDSS=8 mA`, `VP=-4 V`, สแกน `VGS=-4 V` | \(I_D=0.000\) mA (cutoff boundary) และ status `VALID` |
| AC-03 | `VDD=15 V`, `RD=2 kΩ`, `RS=1 kΩ`, `IDSS=8 mA`, `VP=-4 V` | \(I_{DQ}=2.000\) mA, \(V_{GSQ}=-2.000\) V, \(V_{DSQ}=9.000\) V, \(9.00\ge2.00\) → `VALID` |
| AC-04 | เหมือน AC-03 แต่ `VDD=6 V` | \(I_{DQ}=2.000\) mA, \(V_{GSQ}=-2.000\) V, \(V_{DSQ}=0.000\) V; \(0.00<2.00\) → `WARNING` ไม่ใช่ success |
| AC-05 | `VP=+4 V` หรือ `RS=0 kΩ` หรือ `IDSS=-8 mA` | `ERROR` ทันที ไม่มีตารางผลลัพธ์ ไม่มีกราฟ |
| AC-06 | เปลี่ยน `IDSS` จาก 8 → 10 mA โดยค่าอื่นเท่าเดิม | กราฟ transfer และจุด Q เปลี่ยนจริง (ไม่ใช่ผลเก่าจาก cache) |

## Out-of-Scope

- Web UI, Flask, Browser/Playwright, Impeccable
- ngspice/SPICE และ AC analysis
- MOSFET, P-channel JFET, fixed-bias ด้วย `VGG`/`RG`
- ลูกศรการเคลื่อนที่ของอิเล็กตรอนในวงจร
- การเอา mouse ไปชี้ที่อุปกรณ์แล้วโชว์ค่าที่จุดนั้น

## What Is Left to the Builder

- เลือกชื่อฟังก์ชัน/โมดูลจริง และโครงสร้าง CLI ตามที่ Step 4 จะวาด diagram
- ใช้ bisection หรือวิธีอื่นที่อธิบายได้ แต่ต้องตรวจ root ว่าอยู่ใน \(V_P\le V_{GS}\le0\) เสมอ
- ตั้งค่าความละเอียดการพิมพ์ผล และจำนวนจุดสแกนของ transfer curve ให้เหมาะกับกราฟ
- ตรวจผล AC-01..AC-06 ด้วยการรันจริงก่อนแจ้งว่าเสร็จ

## Architecture / Data Flow

```mermaid
flowchart LR
    A["User Inputs<br/>VDD, RD, RS, IDSS, VP<br/>mA / kΩ / V"] --> B["Validate<br/>sign + range + units"]
    B -->|invalid| E["ERROR<br/>no result · no plot"]
    B --> C["Transfer Model<br/>ID = IDSS·(1 - VGS/VP)²<br/>VGS ∈ [VP, 0]"]
    B --> D["Self-Bias Solver<br/>VGS = -ID·RS<br/>bisection · physical root"]
    C -->|"ID(VGS)"| D
    C --> F["Results<br/>table + plot"]
    D --> G{"Region Check<br/>VDS ≥ VGS - VP ?"}
    G -->|yes| F
    G -->|no| W["WARNING<br/>model not applicable"]
    F --> H["Student Verify<br/>AC-01 .. AC-06"]
    W --> H
```

### Module Boundaries

| Module | Function | Inputs | Outputs | หน้าที่ |
|---|---|---|---|---|
| `src/cli.py` | `parse_args()` / `main()` | ค่าจาก command line | `params` dict หรือ `ERROR` | รับค่า เรียก validate สั่งงาน และแสดงผล |
| `src/validation.py` | `validate(params)` | `VDD, RD, RS, IDSS, VP` | `params` หรือ `ValidationError` | ตรวจ `VP<0, IDSS>0, VDD>0, RD>0, RS>0` |
| `src/jfet_model.py` | `transfer_current(idss_ma, vp_v, vgs_v)` | `IDSS, VP, VGS` | `ID` (mA) หรือ 0 เมื่อ cutoff | สมการ Shockley ในช่วง \(V_P\le V_{GS}\le0\) |
| `src/jfet_model.py` | `generate_transfer_curve(idss_ma, vp_v, steps)` | `IDSS, VP`, จำนวนจุด | rows `[{vgs_v, id_ma}, ...]` | สร้างชุดข้อมูลสำหรับกราฟ |
| `src/self_bias.py` | `solve_self_bias(vdd_v, rd_kohm, rs_kohm, idss_ma, vp_v)` | 5 ค่าหลัก | `IDQ, VGSQ, VD, VS, VDSQ, status` | bisection บน \(V_{GS}\) เลือกรากในช่วงฟิสิกส์ ตรวจ saturation |
| `src/report.py` | `save_plot(curve, qpoint, load_line, path)` | rows + Q-point | `outputs/transfer_curve.png` | พล็อต transfer + จุด Q + เส้น self-bias |
| `src/report.py` | `format_result(result)` | ผลลัพธ์ + status | ข้อความพร้อมหน่วย | พิมพ์ตาราง/ข้อความ warning แทนผลเท็จ |

### เหตุผลที่เลือกโครงสร้างนี้

แยก `jfet_model.py` ออกจาก `self_bias.py` เพื่อให้ทำ **Transfer ก่อน (Step 5)** แล้วค่อยเพิ่ม Self-Bias (Step 6) ตามใบงาน โดย `self_bias.py` เรียกใช้ `transfer_current()` ร่วมกัน จึงไม่มีสมการซ้ำสองที่ อีกทั้ง `validation` อยู่ก่อนเสมอทำให้ `ERROR` ไม่เดินทางไปถึงตารางหรือกราฟ

## Design Approval

Design reviewed and approved by me — ผู้เขียนแจ้งให้ AI ร่าง Step 4 แทนเนื่องจากติดปัญหาความยาก และยืนยันด้วยคำสั่ง “ลุยstep4เลย” ให้ใช้โครงสร้างนี้ก่อนเขียนโค้ด ผู้เขียนควรตรวจ diagram กับตาราง module อีกครั้งด้วยตนเองก่อนเริ่ม Step 5
