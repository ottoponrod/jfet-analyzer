# Validation — ตรวจผลโปรแกรมเทียบสมการด้วยมือ (J1–J6)

เอกสารนี้ทำตาม **STEP 7 / CHECK RESULTS** ของ Lab 05: คำนวณค่าอ้างอิง (Expected)
จากสมการด้วยมือก่อน แล้วจึงนำไปเทียบกับค่าที่โปรแกรมให้จริง (Observed)
และตัดสิน PASS/FAIL ตามผลจริง ไม่ใช้ภาพกราฟแทนผลคำนวณ

หน่วยที่ใช้ตลอดคือ **mA / kΩ / V** โดย \( \text{mA} \cdot \text{kΩ} = \text{V} \)

## สมการอ้างอิง

- Transfer (Shockley): \( I_D = I_{DSS}\left(1 - \dfrac{V_{GS}}{V_P}\right)^2 \),
  ใช้ได้เฉพาะ \(V_P \le V_{GS} \le 0\) (ที่ \(V_{GS} \le V_P\) คือ cutoff, \(I_D = 0\))
- Self-bias: \(V_{GS} = -I_D R_S\)
- \(V_D = V_{DD} - I_D R_D\), \(V_S = I_D R_S\), \(V_{DSQ} = V_{DD} - I_D(R_D+R_S)\)
- Operating region (saturation): \(V_{DS} \ge V_{GS} - V_P\)

## คำนวณด้วยมือ — Transfer (J1–J3)

ใช้ \(I_{DSS}=8\ \text{mA},\ V_P=-4\ \text{V}\) ทั้งสามข้อ

- **J1** (\(V_{GS}=0\)): \(I_D = 8\left(1-\dfrac{0}{-4}\right)^2 = 8(1)^2 = 8.000\ \text{mA}\)
  คือที่ \(V_{GS}=0\) กระแสต้องเท่ากับ \(I_{DSS}\) พอดี
- **J2** (\(V_{GS}=V_P=-4\)): \(I_D = 8\left(1-\dfrac{-4}{-4}\right)^2 = 8(0)^2 = 0.000\ \text{mA}\)
  คือจุด cutoff กระแสเข้าใกล้ศูนย์
- **J3** (\(V_{GS}=-2\)): \(I_D = 8\left(1-\dfrac{-2}{-4}\right)^2 = 8(1-0.5)^2 = 8(0.25) = 2.000\ \text{mA}\)

## คำนวณด้วยมือ — Self-Bias (J4) และเหตุผลการเลือกราก

ใช้ \(V_{DD}=15\ \text{V},\ R_D=2\ \text{kΩ},\ R_S=1\ \text{kΩ},\ I_{DSS}=8\ \text{mA},\ V_P=-4\ \text{V}\)

ตั้ง \(x = I_{DQ}\) (mA) จาก \(V_{GS}=-I_DR_S\) จะได้ \(V_{GS}=-x\) \((R_S=1\ \text{kΩ})\)
แทนใน Shockley:

\[
x = 8\left(1-\frac{-x}{-4}\right)^2 = 8\left(1-\frac{x}{4}\right)^2
\;\Rightarrow\; x^2 - 10x + 16 = 0
\;\Rightarrow\; (x-2)(x-8)=0
\]

สมการกำลังสองมีสองรากทางคณิตศาสตร์ แต่เลือกรากที่ถูกต้องได้จากช่วงของโมเดล
\(V_P \le V_{GS} \le 0\) คือ \(-4 \le V_{GS} \le 0\ \text{V}\) เท่านั้น:

| ราก \(I_{DQ}\) | \(V_{GS}=-I_DR_S\) | อยู่ในช่วง \([-4,0]\)? | ตัดสิน |
|---:|---:|---|---|
| 2 mA | −2 V | ใช่ | **รากฟิสิกส์ที่ยอมรับ** |
| 8 mA | −8 V | ไม่ (−8 < \(V_P\)) | ปฏิเสธ — นอกโดเมนของ Shockley แม้กำลังสองจะแทนค่ากลับได้ 8 mA ก็ตาม |

โปรแกรมใช้ bisection บนช่วง \([V_P,0]\) จึงหาได้เฉพาะรากฟิสิกส์ \(I_{DQ}=2\) mA โดยโครงสร้าง
(รากที่สอง \(8.000\ \text{mA}\) ไม่มีทางถูกเลือก) จากนั้น:

- \(V_{GSQ} = -2.000\ \text{V}\) — ตรวจ \(V_{GS}=-I_DR_S\): \(-2 = -(2)(1)\) ถูกต้อง
- \(V_D = 15-(2)(2) = 11.000\ \text{V}\)
- \(V_S = (2)(1) = 2.000\ \text{V}\)
- \(V_{DSQ} = 15-(2)(2+1) = 9.000\ \text{V}\)
- Region: \(V_{GS}-V_P = -2-(-4) = 2.000\ \text{V}\) และ \(V_{DSQ}=9.000 \ge 2.000\) → **VALID**

**J5** เปลี่ยนเฉพาะ \(V_{DD}=6\ \text{V}\): วงจร self-bias loop ไม่ขึ้นกับ \(V_{DD}/R_D\)
ดังนั้น \(I_{DQ}\) และ \(V_{GSQ}\) ยังเป็น \(2.000\ \text{mA} / -2.000\ \text{V}\) แต่
\(V_D = 6-(2)(2) = 2.000\ \text{V}\) และ \(V_{DSQ} = 6-(2)(3) = 0.000\ \text{V}\)
ซึ่งน้อยกว่า \(V_{GS}-V_P = 2.000\ \text{V}\) (ขาดอยู่ 2.000 V) จึงไม่ผ่านเงื่อนไข saturation
→ สมการ Shockley ในสภาวะ saturation ใช้ไม่ได้ ต้องแสดง **WARNING**
(ตัวเลขข้างต้นเป็นผลจากการแทนค่าโมเดลที่ถูกแฟลกไว้ ห้ามตีความว่าเป็นจุดทำงานที่ใช้ได้จริง)

## ตารางผลตรวจ J1–J6 (Input → Expected → Observed → PASS/FAIL)

Observed มาจากการรันจริงใน repo นี้ (ฟังก์ชัน `transfer_current` / `solve_self_bias`
และ CLI `python src/cli.py`) ดูคำสั่งรันซ้ำด้านล่างและบันทึกเต็มใน `outputs/step6_cli_output.txt`

| Case | Input | Expected (คำนวณมือ) | Observed (โปรแกรมจริง) | ผล |
|---|---|---|---|---|
| J1 | \(I_{DSS}=8\) mA, \(V_P=-4\) V, \(V_{GS}=0\) V | \(I_D = 8.000\) mA \(= I_{DSS}\) | `8.000` | **PASS** |
| J2 | \(I_{DSS}=8\) mA, \(V_P=-4\) V, \(V_{GS}=V_P=-4\) V | \(I_D = 0.000\) mA (cutoff) | `0.000` | **PASS** |
| J3 | ค่าเดิม, \(V_{GS}=-2\) V | \(I_D = 2.000\) mA จาก Shockley | `2.000` | **PASS** |
| J4 | \(V_{DD}=15\) V, \(R_D=2\) kΩ, \(R_S=1\) kΩ, \(I_{DSS}=8\) mA, \(V_P=-4\) V | \(I_{DQ}=2.000\) mA, \(V_{GSQ}=-2.000\) V, \(V_D=11.000\) V, \(V_S=2.000\) V, \(V_{DSQ}=9.000\) V, `VALID` | `IDQ (mA): 2.000`, `VGSQ (V): -2.000`, `VD (V): 11.000`, `VS (V): 2.000`, `VDSQ (V): 9.000`, `status: VALID`, exit `0` | **PASS** |
| J5 | เหมือน J4 แต่ \(V_{DD}=6\) V | \(I_{DQ}=2.000\) mA, \(V_{GSQ}=-2.000\) V, \(V_{DSQ}=0.000\) V \(< V_{GS}-V_P=2.000\) V → `WARNING` | `IDQ (mA): 2.000`, `VDSQ (V): 0.000`, `status: WARNING`, `message: Model not applicable: VDS < VGS - VP`, exit `1` | **PASS** |
| J6 | (ก) \(V_P \ge 0\) เช่น \(V_P=0\) หรือ \(4\) V; (ข) \(V_{GS}>0\) เช่น \(0.5\) V | Input Validation / Model Limit ต้องปฏิเสธด้วย error ที่เหมาะสม ไม่แสดงผลสำเร็จ | (ก) `ValidationError: VP must be a finite negative value in V` และ CLI `--vp 0` ให้ `ERROR: VP must be a finite negative value in V`, exit `2`, ไม่สร้าง PNG; (ข) `ValidationError: VGS must be in the range VP <= VGS <= 0` | **PASS** |

สรุป: **6/6 PASS** — ค่า Observed ตรงกับ Expected จากการคำนวณมือทุกรายการ
ในระดับทศนิยมที่โปรแกรมพิมพ์ (3 ตำแหน่ง)

## วิธีรันซ้ำ

J1–J3 (Transfer ทีละค่า \(V_{GS}\)):

```powershell
python -c "import sys; sys.path.insert(0,'src'); from jfet_model import transfer_current; print(f'{transfer_current(8,-4,0):.3f}')"
python -c "import sys; sys.path.insert(0,'src'); from jfet_model import transfer_current; print(f'{transfer_current(8,-4,-4):.3f}')"
python -c "import sys; sys.path.insert(0,'src'); from jfet_model import transfer_current; print(f'{transfer_current(8,-4,-2):.3f}')"
```

J4 / J5 (Self-Bias ผ่าน CLI):

```powershell
python src/cli.py --vdd 15 --rd 2 --rs 1 --idss 8 --vp -4 --output outputs/transfer_curve_qpoint.png
python src/cli.py --vdd 6 --rd 2 --rs 1 --idss 8 --vp -4 --output outputs/transfer_curve_warning.png
```

J6 (Input Validation / Model Limit):

```powershell
python src/cli.py --vdd 15 --rd 2 --rs 1 --idss 8 --vp 0 --output outputs/should_not_exist.png
python -m unittest discover -s tests -v
```

- กรณี \(V_P=0\) ต้องได้ `ERROR: VP must be a finite negative value in V`, exit code `2`
  และไม่มีไฟล์ PNG ใหม่
- กรณี \(V_{GS}>0\) ตรวจได้จาก `test_positive_vgs_is_rejected` ใน `tests/test_jfet_model.py`
  ซึ่งต้องได้ `ValidationError: VGS must be in the range VP <= VGS <= 0`
- ชุดทดสอบทั้งหมด (validation, model, self-bias, CLI) ต้องผ่านหมด

## หมายเหตุการตีความผล

- J1–J3 ตรวจ Transfer Model ส่วน J4–J5 ตรวจ Self-Bias และ Operating Region
- การแทนค่า Shockley อย่างน้อยหนึ่งกรณี (J3) และการแทนค่า Self-Bias (J4)
  พร้อมคำอธิบายการเลือกรากฟิสิกส์ \(I_{DQ}=2\) mA แทนรากนอกช่วง \(8\) mA แสดงไว้ด้านบนแล้ว
- ถ้ารอบใดรันแล้วค่าไม่ตรง ให้บันทึกเป็น FAIL แก้ไข แล้วรันใหม่ตามที่ใบงานกำหนด —
  รอบนี้ผลตรงกับค่ามือทั้ง 6 เคสจึงไม่มี FAIL ค้างอยู่
