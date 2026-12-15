# JFET Transfer Characteristic Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build only the Step 5 transfer-characteristic CLI: validate `IDSS`/`VP`, sample `ID(VGS)` over `VP ≤ VGS ≤ 0`, and save a labeled `ID (mA) vs VGS (V)` plot.

**Architecture:** Pure model functions in `src/jfet_model.py` are separated from validation and from plotting/CLI. `self_bias.py` is deliberately not created in this plan; Step 6 adds it later. Tests import from `src/` by inserting the repo root's `src` directory into `sys.path`.

**Tech Stack:** Python 3.13.17, `unittest`, matplotlib 3.11.2 (Agg backend for headless plotting); no web framework, no ngspice, no extra dependencies.

**Spec:** `docs/design.md` (FR-01, FR-04, FR-05, NFR-01–04, AC-01/02/06) and `docs/ideas.md` (AI Review items 1, 4, 6).

## Global Constraints

- Use only `mA`, `kΩ`, `V` consistently; no SI mixing without conversion.
- `VP < 0` and `IDSS > 0`; invalid parameters must raise `ValidationError` and must not produce a plot.
- Valid sweep is `VP ≤ VGS ≤ 0`; `VGS ≤ VP` means cutoff, `ID = 0`.
- Do not implement self-bias, `VDD`, `RD`, `RS`, web UI, or SPICE in this plan.
- TDD: write each failing test before its implementation; run the full suite after each task.
- Full-suite command: `python -m unittest discover -s tests`.

## Review Focus

1. `VP = +4` or `VP = 0` → reject, no plot (FR-04/NFR-02).
2. `IDSS = -8` or `IDSS = 0` → reject, no plot (FR-04/NFR-02).
3. `VGS = 0` → `ID = 8.000` mA for `IDSS=8` (AC-01).
4. `VGS = -4` or lower with `VP=-4` → `ID = 0`, never negative (AC-02).
5. Changing `IDSS` 8 → 10 changes the generated curve and printed last point (AC-06/no stale cache).

---

### Task 1: Validation and transfer current

**Files:**
- Create: `src/validation.py`
- Create: `src/jfet_model.py`
- Test: `tests/test_jfet_model.py`

**Interfaces:**
- Consumes: nothing.
- Produces:
  - `validate_transfer_params(idss_ma: float, vp_v: float) -> dict[str, float]`
  - `transfer_current(idss_ma: float, vp_v: float, vgs_v: float) -> float`
  - `ValidationError(Exception)`

- [ ] **Step 1: Write the failing tests**

In `tests/test_jfet_model.py`, insert repo-root `src` into `sys.path`, then add tests asserting:
```python
transfer_current(8.0, -4.0, 0.0) == 8.0
transfer_current(8.0, -4.0, -4.0) == 0.0
transfer_current(8.0, -4.0, -5.0) == 0.0
validate_transfer_params(8.0, 4.0) raises ValidationError
validate_transfer_params(8.0, 0.0) raises ValidationError
validate_transfer_params(-8.0, -4.0) raises ValidationError
validate_transfer_params(0.0, -4.0) raises ValidationError
```
Use `assertAlmostEqual(..., places=6)` for currents.

- [ ] **Step 2: Run tests to verify RED**

Run: `python -m unittest discover -s tests -p test_jfet_model.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'jfet_model'` / `validation`, not syntax errors.

- [ ] **Step 3: Implement the two functions**

`validation.py`: raise `ValidationError` unless `math.isfinite(idss_ma) and idss_ma > 0` and `math.isfinite(vp_v) and vp_v < 0`; return `{"idss_ma": ..., "vp_v": ...}`.
`jfet_model.py`: call `validate_transfer_params`; if `vgs_v <= vp_v` return `0.0`; if `vgs_v > 0` raise `ValidationError`; otherwise return `idss_ma * (1 - vgs_v / vp_v) ** 2`.

- [ ] **Step 4: Run tests to verify GREEN**

Run: `python -m unittest discover -s tests -p test_jfet_model.py -v`
Expected: all 7 tests PASS.

- [ ] **Step 5: Commit**

```bash
git add src/validation.py src/jfet_model.py tests/test_jfet_model.py
git commit -m "feat: validate JFET params and compute transfer current"
```

---

### Task 2: Transfer curve samples

**Files:**
- Modify: `src/jfet_model.py`
- Test: `tests/test_jfet_model.py`

**Interfaces:**
- Consumes: `validate_transfer_params`, `transfer_current` from Task 1.
- Produces: `generate_transfer_curve(idss_ma: float, vp_v: float, steps: int = 41) -> list[dict[str, float]]`; rows have keys `vgs_v`, `id_ma`.

- [ ] **Step 1: Write the failing test**

Add one test asserting, for `generate_transfer_curve(8.0, -4.0)`:
```python
len(curve) == 41
curve[0] == {"vgs_v": -4.0, "id_ma": 0.0}
curve[-1] == {"vgs_v": 0.0, "id_ma": 8.0}
all(0.0 <= row["id_ma"] <= 8.0 for row in curve)
all(a["vgs_v"] < b["vgs_v"] for a, b in zip(curve, curve[1:]))
```
Add a second test asserting `generate_transfer_curve(10.0, -4.0)[-1]["id_ma"] == 10.0`.

- [ ] **Step 2: Run tests to verify RED**

Run: `python -m unittest discover -s tests -p test_jfet_model.py -v`
Expected: FAIL with `ImportError: cannot import name 'generate_transfer_curve'`.

- [ ] **Step 3: Implement `generate_transfer_curve`**

Use a loop over `steps` points from `vp_v` to `0.0` inclusive; call `transfer_current` for each point; reject `steps < 2` with `ValidationError`.

- [ ] **Step 4: Run full suite to verify GREEN**

Run: `python -m unittest discover -s tests`
Expected: all Task 1 + Task 2 tests PASS.

- [ ] **Step 5: Commit**

```bash
git add src/jfet_model.py tests/test_jfet_model.py
git commit -m "feat: generate labeled JFET transfer curve samples"
```

---

### Task 3: CLI and labeled plot

**Files:**
- Create: `src/report.py`
- Create: `src/cli.py`
- Test: `tests/test_transfer_cli.py`

**Interfaces:**
- Consumes: `generate_transfer_curve` from Task 2.
- Produces:
  - `save_transfer_plot(curve: list[dict[str, float]], path: str | Path) -> Path`
  - `main(argv: list[str] | None = None) -> int`

- [ ] **Step 1: Write the failing tests**

In `tests/test_transfer_cli.py`, insert `src` into `sys.path` and use `tempfile.TemporaryDirectory()`. Assert:
```python
main(["--idss", "8", "--vp", "-4", "--output", str(out)]) == 0
out.exists() and out.stat().st_size > 0
captured stdout contains "VGS (V)" and "ID (mA)" and "8.000"
main(["--idss", "8", "--vp", "4", "--output", str(bad)]) == 2
not bad.exists()
```
Use `matplotlib.use("Agg")` before importing `report`.

- [ ] **Step 2: Run tests to verify RED**

Run: `python -m unittest discover -s tests -p test_transfer_cli.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'cli'` / `report`.

- [ ] **Step 3: Implement plot and CLI**

`report.py`: use Agg-safe `matplotlib.pyplot`, plot `vgs_v` vs `id_ma` with axis labels exact strings `VGS (V)` and `ID (mA)`, grid, title containing `IDSS=... VP=...`; save to `path` and return it.
`cli.py`: `argparse` with `--idss` (default 8.0), `--vp` (default -4.0), `--steps` (default 41), `--output` (default `outputs/transfer_curve.png`); print a short table header plus first/last rows with 3 decimals; catch `ValidationError`, print `ERROR: ...`, return 2; on success return 0.

- [ ] **Step 4: Run full suite to verify GREEN**

Run: `python -m unittest discover -s tests`
Expected: all tests PASS.

- [ ] **Step 5: Run the exact handout command and record real output**

Run:
```bash
python src/cli.py --idss 8 --vp -4 --output outputs/transfer_curve.png
```
Expected: exit 0, stdout contains the labeled header and `8.000`, PNG exists at `outputs/transfer_curve.png`.
Then run the same command with `--idss 10` into `outputs/transfer_curve_idss10.png` and confirm the printed last point changes to `10.000`.

- [ ] **Step 6: Commit**

```bash
git add src/report.py src/cli.py tests/test_transfer_cli.py outputs/transfer_curve.png outputs/transfer_curve_idss10.png
git commit -m "feat: add transfer CLI and labeled plot"
```
