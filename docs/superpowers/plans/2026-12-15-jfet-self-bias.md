# JFET Self-Bias Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add the Step 6 self-bias Q-point solver, saturation warning, and Q/load-line overlays to the existing transfer CLI without breaking Step 5.

**Architecture:** `validation.py` gains `validate_bias_params`; `self_bias.py` bisects on `VGS` using the already-tested `transfer_current()`, then computes `IDQ/VGSQ/VD/VS/VDSQ/status`; `report.py` gains optional Q-point/load-line overlays plus `format_result`; `cli.py` orchestrates the five inputs and preserves Step 5 defaults. No new dependencies.

**Tech Stack:** Python 3.13.17, `unittest`, matplotlib 3.11.2 with Agg backend.

**Spec:** `docs/design.md` (FR-02/03/04/05, NFR-01..04, AC-03/04/05/06, Module Boundaries) and `docs/superpowers/plans/2026-12-15-jfet-transfer.md` (existing Step 5 interfaces).

## Global Constraints

- Use mA/kΩ/V consistently: `mA · kΩ = V`; never mix SI without conversion.
- `VP < 0`, `IDSS > 0`, `VDD > 0`, `RD > 0`, `RS > 0`, all finite; invalid input raises `ValidationError`, prints `ERROR`, returns exit code `2`, and leaves no new plot.
- Physical root only: `VGS ∈ [VP, 0]`; reject the second mathematical root (e.g. `ID = 8 mA` for `IDSS=8, VP=-4, RS=1`).
- Bisection error in `ID` must be `<= 1e-6` mA (NFR-04).
- Saturation check `VDS >= VGS - VP`: pass → `VALID`/exit `0`; fail → `WARNING`/exit `1` with Q-point still reported; invalid input → `ERROR`/exit `2`.
- CLI defaults must remain `IDSS=8.0`, `VP=-4.0`, `steps=41`, `output=outputs/transfer_curve.png`; add `VDD=15.0`, `RD=2.0`, `RS=1.0` so Step 5 commands still work.
- No web UI, ngspice/SPICE, scipy, fixed-bias `VGG/RG`, MOSFET, or P-channel work.
- TDD: write a failing test, watch RED, implement minimal code, verify GREEN and the full suite after each task.
- Full-suite command: `python -m unittest discover -s tests`.

## Review Focus

1. `VDD/RD/RS = 0`, negative, or non-finite → `ERROR`, exit `2`, no plot (AC-05/NFR-02). Test in Task 1 and Task 3.
2. The invalid second root `ID = 8.000 mA` for `IDSS=8, VP=-4, RS=1` must not be returned; physical root is `ID = 2.000 mA` (AC-03). Test in Task 1.
3. `VDD=6 V` gives `VDS=0.000 V < VGS-VP=2.000 V` → `WARNING`, exit `1`, no `VALID` text (AC-04). Test in Task 1 and Task 3.
4. Changing `IDSS` 8 → 10 changes `IDQ` away from `2.000` and changes the plot; no stale cache (AC-06). Test in Task 1 and Task 3.
5. Step 5 commands without `--vdd/--rd/--rs` still print `8.000`/`10.000` and produce a valid plot. Test in Task 3.

---

### Task 1: Bias validation and self-bias solver

**Files:**
- Modify: `src/validation.py`
- Create: `src/self_bias.py`
- Test: `tests/test_self_bias.py`

**Interfaces:**
- Consumes: `ValidationError`, `validate_transfer_params` from `src/validation.py`; `transfer_current(idss_ma, vp_v, vgs_v) -> float` from `src/jfet_model.py`.
- Produces:
  - `validate_bias_params(vdd_v: float, rd_kohm: float, rs_kohm: float) -> dict[str, float]`
  - `solve_self_bias(vdd_v: float, rd_kohm: float, rs_kohm: float, idss_ma: float, vp_v: float, tolerance_ma: float = 1e-6) -> dict[str, float | str]`
  - Result keys: `idq_ma`, `vgsq_v`, `vd_v`, `vs_v`, `vdsq_v`, `status`, `message`.

- [ ] **Step 1: Write the failing tests**

In `tests/test_self_bias.py`, insert `src` into `sys.path`, then add tests asserting:
```python
r = solve_self_bias(15.0, 2.0, 1.0, 8.0, -4.0)
assertAlmostEqual(r["idq_ma"], 2.0, places=6)
assertAlmostEqual(r["vgsq_v"], -2.0, places=6)
assertAlmostEqual(r["vd_v"], 11.0, places=6)
assertAlmostEqual(r["vs_v"], 2.0, places=6)
assertAlmostEqual(r["vdsq_v"], 9.0, places=6)
assertEqual(r["status"], "VALID")
assertNotAlmostEqual(r["idq_ma"], 8.0, places=3)  # reject other root

w = solve_self_bias(6.0, 2.0, 1.0, 8.0, -4.0)
assertAlmostEqual(w["idq_ma"], 2.0, places=6)
assertAlmostEqual(w["vdsq_v"], 0.0, places=6)
assertEqual(w["status"], "WARNING")

c = solve_self_bias(15.0, 2.0, 1.0, 10.0, -4.0)
assertGreater(c["idq_ma"], 2.0)

for bad in [(0, 2, 1), (15, 0, 1), (15, 2, 0), (float("inf"), 2, 1), (15, 2, float("nan"))]:
    with assertRaises(ValidationError):
        solve_self_bias(*bad, 8.0, -4.0)
```
Use `unittest.TestCase` methods, not bare `assert`.

- [ ] **Step 2: Run tests to verify RED**

Run: `python -m unittest discover -s tests -p test_self_bias.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'self_bias'` / missing `validate_bias_params`.

- [ ] **Step 3: Implement validation and bisection**

In `validation.py`: add `validate_bias_params` raising `ValidationError` unless each of `VDD/ RD/ RS` is finite and `> 0`; return a dict with keys `vdd_v`, `rd_kohm`, `rs_kohm`.

In `self_bias.py`: call both validators; bracket `low = vp_v`, `high = 0.0`; define `f(vgs) = transfer_current(idss, vp, vgs) - (-vgs / rs)` so `f(low) < 0` and `f(high) > 0`; iterate until `(high - low) / rs <= tolerance_ma` (cap 200 iterations); set `idq_ma = -(low + high) / (2 * rs)`; derive `vgsq_v = -idq_ma * rs`, `vd_v = vdd - idq_ma * rd`, `vs_v = idq_ma * rs`, `vdsq_v = vdd - idq_ma * (rd + rs)`; set `status = "VALID"` when `vdsq_v >= vgsq_v - vp_v` else `"WARNING"`, with a short `message` in Thai or English.

- [ ] **Step 4: Run tests to verify GREEN**

Run: `python -m unittest discover -s tests -p test_self_bias.py -v`, then `python -m unittest discover -s tests`.
Expected: new tests PASS; all Step 5 tests still PASS.

- [ ] **Step 5: Commit**

```bash
git add src/validation.py src/self_bias.py tests/test_self_bias.py
git commit -m "feat: solve JFET self-bias Q-point with region check"
```

---

### Task 2: Load line and plot/result overlays

**Files:**
- Modify: `src/self_bias.py`
- Modify: `src/report.py`
- Test: `tests/test_self_bias_report.py`

**Interfaces:**
- Consumes: `solve_self_bias` result, `generate_transfer_curve` rows, `ValidationError`.
- Produces:
  - `build_self_bias_line(idss_ma: float, vp_v: float, rs_kohm: float) -> list[dict[str, float]]` with rows `{"vgs_v": ..., "id_ma": ...}`.
  - `save_transfer_plot(curve, path, qpoint: dict | None = None, load_line: list[dict[str, float]] | None = None) -> Path` — existing two-argument Step 5 call must keep working.
  - `format_result(result: dict[str, float | str]) -> str`.

- [ ] **Step 1: Write the failing tests**

In `tests/test_self_bias_report.py`, use `matplotlib.use("Agg")` before imports and `tempfile.TemporaryDirectory()`. Assert:
```python
line = build_self_bias_line(8.0, -4.0, 1.0)
assertEqual(line, [{"vgs_v": 0.0, "id_ma": 0.0}, {"vgs_v": -4.0, "id_ma": 4.0}])
clamped = build_self_bias_line(8.0, -4.0, 0.1)
assertAlmostEqual(clamped[-1]["vgs_v"], -0.8, places=6)
assertAlmostEqual(clamped[-1]["id_ma"], 8.0, places=6)

out = save_transfer_plot(curve, path, qpoint=result, load_line=line)
assertTrue(out.exists())
text = format_result(result)
assertIn("IDQ", text)
assertIn("2.000", text)
assertIn("VALID", text)
warning_text = format_result(solve_self_bias(6.0, 2.0, 1.0, 8.0, -4.0))
assertIn("WARNING", warning_text)
```
Use `unittest.TestCase` assertions.

- [ ] **Step 2: Run tests to verify RED**

Run: `python -m unittest discover -s tests -p test_self_bias_report.py -v`
Expected: FAIL with `ImportError: cannot import name 'build_self_bias_line'` / `format_result`.

- [ ] **Step 3: Implement overlays and formatting**

In `self_bias.py`: `build_self_bias_line` returns two points `(0, 0)` and `(max(vp_v, -idss_ma * rs_kohm), -vgs_end / rs_kohm)` so the line stops at `IDSS` or `VP`, whichever comes first.

In `report.py`: extend `save_transfer_plot` with optional `qpoint`/`load_line`; plot the load line as a second series and Q-point as a single marker; keep exact labels `VGS (V)` / `ID (mA)`, add a legend only when overlays exist. Add `format_result` returning labeled lines for `IDQ (mA)`, `VGSQ (V)`, `VD (V)`, `VS (V)`, `VDSQ (V)`, `status`, and `message`, with 3 decimals for numeric values.

- [ ] **Step 4: Run tests to verify GREEN**

Run: `python -m unittest discover -s tests -p test_self_bias_report.py -v`, then full suite.
Expected: all tests PASS, including Step 5's two-argument `save_transfer_plot` tests.

- [ ] **Step 5: Commit**

```bash
git add src/self_bias.py src/report.py tests/test_self_bias_report.py
git commit -m "feat: overlay self-bias line and Q-point on transfer plot"
```

---

### Task 3: CLI integration and handout evidence

**Files:**
- Modify: `src/cli.py`
- Create: `tests/test_self_bias_cli.py`
- Modify: `outputs/step6_cli_output.txt` (new), regenerate `outputs/transfer_curve.png`, `outputs/transfer_curve_idss10.png`, add `outputs/transfer_curve_qpoint.png`, `outputs/transfer_curve_warning.png`, `outputs/transfer_curve_idss10_qpoint.png`

**Interfaces:**
- Consumes: `generate_transfer_curve`, `solve_self_bias`, `build_self_bias_line`, `save_transfer_plot`, `format_result`, `ValidationError`.
- Produces: `main(argv: list[str] | None = None) -> int` with new flags `--vdd`, `--rd`, `--rs` and existing flags unchanged.

- [ ] **Step 1: Write the failing tests**

In `tests/test_self_bias_cli.py`, insert `src` into `sys.path`, use `matplotlib.use("Agg")`, `tempfile.TemporaryDirectory()`, and `contextlib.redirect_stdout`. Assert:
```python
code = main(["--vdd", "15", "--rd", "2", "--rs", "1", "--idss", "8", "--vp", "-4", "--output", str(valid)])
assertEqual(code, 0)
assertIn("IDQ", out); assertIn("2.000", out); assertIn("9.000", out); assertIn("VALID", out)

code = main(["--vdd", "6", "--rd", "2", "--rs", "1", "--idss", "8", "--vp", "-4", "--output", str(warn)])
assertEqual(code, 1)
assertIn("WARNING", out); assertNotIn("status: VALID", out)

code = main(["--vdd", "15", "--rd", "2", "--rs", "0", "--idss", "8", "--vp", "-4", "--output", str(bad)])
assertEqual(code, 2); assertFalse(bad.exists()); assertIn("ERROR:", out)

code = main(["--idss", "8", "--vp", "-4", "--output", str(legacy)])
assertEqual(code, 0); assertIn("8.000", out)
```
Add a fifth test that `--idss 10` with defaults produces a different `IDQ` than `2.000`.

- [ ] **Step 2: Run tests to verify RED**

Run: `python -m unittest discover -s tests -p test_self_bias_cli.py -v`
Expected: FAIL with `error: unrecognized arguments: --vdd` / missing `IDQ` in stdout.

- [ ] **Step 3: Implement CLI changes**

Add `--vdd` (default `15.0`), `--rd` (`2.0`), `--rs` (`1.0`) to `build_parser`; update description. In `main`: call `solve_self_bias(...)` before plotting; on `ValidationError` print `ERROR: ...` and return `2`; generate curve and load line; call `save_transfer_plot(..., qpoint=result, load_line=line)`; print the Step 5 two-row table, then `format_result(result)`; return `0` for `VALID`, `1` for `WARNING`. Validate and solve before creating any output file.

- [ ] **Step 4: Run full suite to verify GREEN**

Run: `python -m unittest discover -s tests -v`
Expected: all Step 5 + Step 6 tests PASS.

- [ ] **Step 5: Run handout commands and record real output**

Run these and save stdout/exit codes to `outputs/step6_cli_output.txt`:
```bash
python src/cli.py --vdd 15 --rd 2 --rs 1 --idss 8 --vp -4 --output outputs/transfer_curve_qpoint.png
python src/cli.py --vdd 6 --rd 2 --rs 1 --idss 8 --vp -4 --output outputs/transfer_curve_warning.png
python src/cli.py --vdd 15 --rd 2 --rs 1 --idss 10 --vp -4 --output outputs/transfer_curve_idss10_qpoint.png
python src/cli.py --idss 8 --vp -4 --output outputs/transfer_curve.png
python src/cli.py --idss 10 --vp -4 --output outputs/transfer_curve_idss10.png
```
Expected: `2.000/-2.000/9.000/VALID` for AC-03; `WARNING` for AC-04; changed Q-point for `IDSS=10`; Step 5 commands still print `8.000`/`10.000`; all exit codes `0` except warning command `1`.

- [ ] **Step 6: Commit**

```bash
git add src/cli.py tests/test_self_bias_cli.py outputs/
git commit -m "feat: wire self-bias Q-point into transfer CLI"
```
