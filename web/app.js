"use strict";

/* Lab 06 Web UI — วาดผลจาก JSON ของ /api/analyze เท่านั้น (ไม่คำนวณสมการไฟฟ้าใน JS) */

const PARAM_META = {
  vdd_v: { label: "VDD", unit: "V", hint: "แหล่งจ่าย Drain (+)", biases: ["fixed", "self", "divider", "feedback"] },
  rd_kohm: { label: "RD", unit: "kΩ", hint: "ต้านทาน Drain: VD = VDD − ID·RD", biases: ["fixed", "self", "divider", "feedback"] },
  rs_kohm: { label: "RS", unit: "kΩ", hint: "ต้านทาน Source: VS = ID·RS, VGS = VG − VS", biases: ["self", "divider"] },
  vg_v: { label: "VG", unit: "V", hint: "แรงดัน Gate จากแหล่งจ่ายแยก (Fixed)", biases: ["fixed"] },
  r1_kohm: { label: "R1", unit: "kΩ", hint: "ตัวหารแรงดันด้านบน (VDD → G)", biases: ["divider"] },
  r2_kohm: { label: "R2", unit: "kΩ", hint: "ตัวหารแรงดันด้านล่าง (G → GND)", biases: ["divider"] },
  rg_kohm: { label: "RG", unit: "kΩ", hint: "ต้านทานป้อนกลับ D → G (IG ≈ 0)", biases: ["feedback"] },
  idss_ma: { label: "IDSS", unit: "mA", hint: "กระแสที่ VGS = 0 (Shockley)", devices: ["jfet", "dmosfet"] },
  vp_v: { label: "VP", unit: "V", hint: "VGS(off) < 0 (Shockley)", devices: ["jfet", "dmosfet"] },
  vt_v: { label: "VT", unit: "V", hint: "Threshold > 0 (Square-law)", devices: ["emosfet"] },
  k_ma_per_v2: { label: "K", unit: "mA/V²", hint: "พารามิเตอร์กำลังสอง ID = K(VGS−VT)²", devices: ["emosfet"] },
};

const PARAM_ORDER = Object.keys(PARAM_META);
const DEVICE_LABEL = { jfet: "JFET", dmosfet: "d-MOSFET", emosfet: "e-MOSFET" };
const BIAS_LABEL = {
  fixed: "Fixed Bias",
  self: "Self-Bias",
  divider: "Voltage-Divider Bias",
  feedback: "Drain-to-Gate Feedback Bias",
};

const state = { cases: [], byId: {}, caseId: "", device: "", bias: "", values: {} };

const $ = (id) => document.getElementById(id);
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({
  "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
}[c]));
const f3 = (n) => Number(n).toFixed(3);

function activeKeys(device, bias) {
  return PARAM_ORDER.filter((key) => {
    const meta = PARAM_META[key];
    if (meta.biases && !meta.biases.includes(bias)) return false;
    if (meta.devices && !meta.devices.includes(device)) return false;
    return true;
  });
}

function populateCaseSelect() {
  $("case-select").innerHTML = state.cases
    .map((c) => `<option value="${esc(c.case)}">${esc(c.case)} · ${esc(c.title)}</option>`)
    .join("");
}

function syncBiasOptions(device) {
  const validBiases = state.cases.filter((c) => c.device === device).map((c) => c.bias);
  for (const option of $("bias-select").options) {
    option.disabled = !validBiases.includes(option.value);
  }
}

function renderForm() {
  const preset = state.byId[state.caseId];
  const keys = activeKeys(preset.device, preset.bias);
  $("params-form").innerHTML = keys.map((key) => {
    const meta = PARAM_META[key];
    const value = state.values[key] !== undefined ? state.values[key] : preset.params[key];
    return `<div class="param-field">
      <div class="param-label"><span>${esc(meta.label)}</span><span class="param-unit">${esc(meta.unit)}</span></div>
      <input type="number" step="any" name="${esc(key)}" value="${esc(value)}" aria-label="${esc(meta.label)}">
      <span class="param-hint">${esc(meta.hint)}</span>
    </div>`;
  }).join("");

  $("case-title").textContent = `${preset.case} · ${preset.title}`;
  $("case-hint").textContent = `${DEVICE_LABEL[preset.device]} / ${BIAS_LABEL[preset.bias]}`;
  let note = "";
  if (preset.bias === "fixed") note = "Source ลงกราวด์โดยตรง (RS = 0 kΩ); ค่า VG ต้องอยู่ในโดเมนของอุปกรณ์";
  if (preset.bias === "self") note = "Gate ลงกราวด์ (VG = 0); VGS = −ID·RS เป็น Self-Bias อัตโนมัติ";
  if (preset.bias === "divider") note = "VG = VDD·R2/(R1+R2) ไม่เท่ากับ VGS เมื่อมี RS; ต้องแยก VG กับ VGS เสมอ";
  if (preset.bias === "feedback") note = "Gate ต่อ Drain ผ่าน RG และ IG ≈ 0 → VG ≈ VD = VDD − ID·RD; Source ลงกราวด์ (RS = 0 kΩ)";
  $("circuit-note").textContent = note;
}

function selectCase(caseId, shouldAnalyze = true, overrides = {}) {
  const preset = state.byId[caseId];
  if (!preset) return;
  state.caseId = caseId;
  state.device = preset.device;
  state.bias = preset.bias;
  state.values = Object.assign({}, preset.params, overrides);
  $("case-select").value = caseId;
  $("device-select").value = preset.device;
  syncBiasOptions(preset.device);
  $("bias-select").value = preset.bias;
  renderForm();
  if (shouldAnalyze) analyze();
}

function switchDevice(device) {
  const match = state.cases.find((c) => c.device === device && c.bias === state.bias)
    || state.cases.find((c) => c.device === device);
  if (match) selectCase(match.case);
}

function switchBias(bias) {
  const match = state.cases.find((c) => c.device === state.device && c.bias === bias)
    || state.cases.find((c) => c.bias === bias);
  if (match) selectCase(match.case);
}

function readFormValues() {
  const keys = activeKeys(state.device, state.bias);
  for (const key of keys) {
    const el = $("params-form").querySelector(`[name="${key}"]`);
    if (el) state.values[key] = el.value;
  }
  const payload = { case: state.caseId, device: state.device, bias: state.bias };
  for (const key of keys) payload[key] = Number(state.values[key]);
  return payload;
}

function setBadge(status) {
  const badge = $("status-badge");
  const cls = { VALID: "badge-valid", WARNING: "badge-warning", CUTOFF: "badge-cutoff", ERROR: "badge-error" }[status] || "badge-idle";
  const text = {
    VALID: "VALID · Saturation",
    WARNING: "WARNING · แบบจำลองไม่รับรอง Q",
    CUTOFF: "CUTOFF · อุปกรณ์ปิด (ID = 0)",
    ERROR: "ERROR · Input ไม่ถูกต้อง",
  }[status] || "รอคำนวณ";
  badge.className = `badge ${cls}`;
  badge.textContent = text;
}

function renderError(message) {
  setBadge("ERROR");
  $("q-results").innerHTML = `<div class="explain explain-error">
    <strong>ERROR:</strong> ${esc(message)}<br>
    <span class="muted">ไม่แสดงค่า Q หรือกราฟเมื่อ Input ไม่ถูกต้องตามข้อจำกัดของวงจร/แบบจำลอง</span>
  </div>`;
  $("schematic").innerHTML = `<p class="muted">ไม่แสดงแผนวงจรสำหรับ Input ที่ผิด</p>`;
  $("chart-transfer").innerHTML = `<p class="muted">ไม่แสดงกราฟเพื่อป้องกันการตีความผลที่ผิด</p>`;
  $("chart-drain").innerHTML = `<p class="muted">ไม่แสดงกราฟเพื่อป้องกันการตีความผลที่ผิด</p>`;
}

function renderResults(result) {
  setBadge(result.status);
  const q = result.q;
  const statusClass = {
    WARNING: "explain-warning",
    CUTOFF: "explain-cutoff",
    ERROR: "explain-error",
  }[result.status] || "";
  const rejectedHtml = result.rejected_root
    ? `<div class="q-section"><h3>รากที่ปฏิเสธ (Non-physical Root)</h3>
        <div class="rejected">ID = ${f3(result.rejected_root.id_ma)} mA, VGS = ${f3(result.rejected_root.vgs_v)} V — ${esc(result.rejected_root.reason)}</div>
      </div>`
    : "";

  $("q-results").innerHTML = `
    <div class="q-cards">
      <div class="q-card"><div class="q-name">IDQ</div><div class="q-value">${f3(q.idq_ma)} <small>mA</small></div></div>
      <div class="q-card"><div class="q-name">VGSQ</div><div class="q-value">${f3(q.vgsq_v)} <small>V</small></div></div>
      <div class="q-card"><div class="q-name">VDSQ</div><div class="q-value">${f3(q.vdsq_v)} <small>V</small></div></div>
    </div>
    <div class="node-table">
      <span class="node-chip">VG = ${f3(q.vg_v)} V</span>
      <span class="node-chip">VS = ${f3(q.vs_v)} V</span>
      <span class="node-chip">VD = ${f3(q.vd_v)} V</span>
      <span class="node-chip">VGS = VG − VS = ${f3(q.vgsq_v)} V</span>
      <span class="node-chip">VDS = VD − VS = ${f3(q.vdsq_v)} V</span>
      <span class="node-chip">model_valid = ${result.model_valid}</span>
    </div>
    <div class="q-section"><h3>สมการที่ใช้</h3><div class="formula">${esc(result.equation)}</div></div>
    <div class="q-section"><h3>แทนค่าจาก Input ปัจจุบัน</h3><div class="formula">${esc(result.substitution)}</div></div>
    ${rejectedHtml}
    <div class="q-section"><h3>เหตุผลทางอิเล็กทรอนิกส์</h3>
      <div class="explain ${statusClass}"><strong>${esc(result.status)}:</strong> ${esc(result.explanation_th)}</div>
    </div>`;
}

/* ---------- SVG chart rendering (scale + display only) ---------- */

function svgCanvas(width, height, body) {
  return `<svg viewBox="0 0 ${width} ${height}" role="img" xmlns="http://www.w3.org/2000/svg">${body}</svg>`;
}

function drawChart(container, opts) {
  const W = 560, H = 300;
  const pad = { l: 62, r: 22, t: 22, b: 50 };
  const pw = W - pad.l - pad.r;
  const ph = H - pad.t - pad.b;
  const sx = (x) => pad.l + (x - opts.xMin) / (opts.xMax - opts.xMin) * pw;
  const sy = (y) => pad.t + ph - (y - opts.yMin) / (opts.yMax - opts.yMin) * ph;
  const fmt = (v) => (Math.abs(v) >= 100 ? v.toFixed(1) : v.toFixed(2));

  let body = `<defs><clipPath id="${opts.clipId}"><rect x="${pad.l}" y="${pad.t}" width="${pw}" height="${ph}"/></clipPath></defs>`;
  body += `<rect x="${pad.l}" y="${pad.t}" width="${pw}" height="${ph}" fill="#fbfdfe" stroke="#d6e2e9"/>`;
  for (let i = 0; i <= 5; i++) {
    const xv = opts.xMin + (opts.xMax - opts.xMin) * i / 5;
    const yv = opts.yMin + (opts.yMax - opts.yMin) * i / 5;
    const x = sx(xv), y = sy(yv);
    body += `<line x1="${x}" y1="${pad.t}" x2="${x}" y2="${pad.t + ph}" stroke="#e8f0f4"/>`;
    body += `<line x1="${pad.l}" y1="${y}" x2="${pad.l + pw}" y2="${y}" stroke="#e8f0f4"/>`;
    body += `<text x="${x}" y="${pad.t + ph + 17}" text-anchor="middle" font-size="10" fill="#5b7280">${fmt(xv)}</text>`;
    body += `<text x="${pad.l - 7}" y="${y + 3.5}" text-anchor="end" font-size="10" fill="#5b7280">${fmt(yv)}</text>`;
  }
  body += `<line x1="${pad.l}" y1="${pad.t + ph}" x2="${pad.l + pw}" y2="${pad.t + ph}" stroke="#162b36" stroke-width="1.5"/>`;
  body += `<line x1="${pad.l}" y1="${pad.t}" x2="${pad.l}" y2="${pad.t + ph}" stroke="#162b36" stroke-width="1.5"/>`;
  if (opts.xMin < 0 && opts.xMax > 0) {
    body += `<line x1="${sx(0)}" y1="${pad.t}" x2="${sx(0)}" y2="${pad.t + ph}" stroke="#9fb5c1" stroke-dasharray="4 3"/>`;
  }
  body += `<text x="${pad.l + pw / 2}" y="${H - 10}" text-anchor="middle" font-size="12" font-weight="600" fill="#162b36">${esc(opts.xLabel)}</text>`;
  body += `<text x="16" y="${pad.t + ph / 2}" text-anchor="middle" transform="rotate(-90 16 ${pad.t + ph / 2})" font-size="12" font-weight="600" fill="#162b36">${esc(opts.yLabel)}</text>`;

  let seriesBody = "";
  for (const s of opts.series) {
    const pts = s.points.map((p) => `${sx(p.x).toFixed(2)},${sy(p.y).toFixed(2)}`).join(" ");
    seriesBody += `<polyline points="${pts}" fill="none" stroke="${s.color}" stroke-width="${s.width || 2.4}" ${s.dash ? `stroke-dasharray="${s.dash}"` : ""} stroke-linejoin="round"/>`;
  }
  body += `<g clip-path="url(#${opts.clipId})">${seriesBody}</g>`;

  const qx = sx(opts.q.x), qy = sy(opts.q.y);
  body += `<line x1="${qx}" y1="${pad.t + ph}" x2="${qx}" y2="${qy}" stroke="#d93845" stroke-width="1" stroke-dasharray="3 3" opacity="0.7"/>`;
  body += `<line x1="${pad.l}" y1="${qy}" x2="${qx}" y2="${qy}" stroke="#d93845" stroke-width="1" stroke-dasharray="3 3" opacity="0.7"/>`;
  body += `<circle cx="${qx}" cy="${qy}" r="6" fill="#d93845" stroke="#fff" stroke-width="2"/>`;
  const tx = Math.min(Math.max(qx + 10, pad.l + 6), pad.l + pw - 130);
  const ty = Math.max(qy - 12, pad.t + 18);
  body += `<rect x="${tx - 4}" y="${ty - 13}" width="128" height="18" rx="3" fill="#fff" stroke="#f0b6bc"/>`;
  body += `<text x="${tx}" y="${ty}" font-size="11" font-weight="700" fill="#b32430">Q(${fmt(opts.q.x)}, ${fmt(opts.q.y)})</text>`;
  body += `<text x="${pad.l + pw}" y="${pad.t - 6}" text-anchor="end" font-size="11" fill="#5b7280">${esc(opts.caption)}</text>`;

  container.innerHTML = svgCanvas(W, H, body);
}

function drawTransfer(result) {
  const q = result.q;
  const curve = result.transfer_curve.map((p) => ({ x: p.vgs_v, y: p.id_ma }));
  const bias = result.bias_line.map((p) => ({ x: p.vgs_v, y: p.id_ma }));
  const nearQ = [...curve, ...bias]
    .filter((p) => Math.abs(p.x - q.vgsq_v) <= 1.0)
    .map((p) => p.y);
  // โฟกัสรอบจุด Q: ไม่ปล่อยให้เส้นที่ยาวเกินช่วง (เช่น bias line ตั้งตรง) ดันแกนจน Q เล็กมาก
  const yTop = Math.max(
    q.idq_ma * 1.35,
    Math.min(Math.max(...nearQ, 1.0), Math.max(q.idq_ma * 1.6, 1.0)),
    1.0,
  ) * 1.08;
  const visible = [...curve, ...bias].filter((p) => p.y <= yTop && p.x >= -50 && p.x <= 50);
  const xs = visible.map((p) => p.x).concat(q.vgsq_v);
  const xMin = Math.min(...xs) - 0.25;
  const xMax = Math.max(...xs) + 0.25;
  drawChart($("chart-transfer"), {
    clipId: "clip-transfer",
    xMin, xMax, yMin: 0, yMax: yTop,
    xLabel: "VGS (V)", yLabel: "ID (mA)",
    caption: "Transfer (Shockley / Square-law) × Bias Line",
    q: { x: q.vgsq_v, y: q.idq_ma },
    series: [
      { points: curve, color: "#0e8f8a", width: 2.8 },
      { points: bias, color: "#b4692c", width: 2.2, dash: "7 4" },
    ],
  });
}

function drawDrain(result) {
  const q = result.q;
  const load = result.drain_load_line.map((p) => ({ x: p.vds_v, y: p.id_ma }));
  const xMax = Math.max(...load.map((p) => p.x), q.vdsq_v, 1.0);
  const yMax = Math.max(...load.map((p) => p.y), q.idq_ma, 1.0) * 1.12;
  drawChart($("chart-drain"), {
    clipId: "clip-drain",
    xMin: 0, xMax, yMin: 0, yMax,
    xLabel: "VDS (V)", yLabel: "ID (mA)",
    caption: "DC Drain Load Line เท่านั้น (ไม่มีเส้น Transfer บนแกนนี้)",
    q: { x: q.vdsq_v, y: q.idq_ma },
    series: [{ points: load, color: "#2966a8", width: 2.8 }],
  });
}

/* ---------- SVG schematic rendering ---------- */

function drawSchematic(result) {
  const v = state.values;
  const q = result.q;
  const device = result.device;
  const bias = result.bias;
  const W = 440, H = 340;
  let s = "";
  const wire = (x1, y1, x2, y2, color = "#162b36", w = 2) =>
    `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${color}" stroke-width="${w}"/>`;
  const resistorV = (x, y1, y2, label, lx, ly) => {
    const n = 6, step = (y2 - y1 - 12) / n;
    let d = `M ${x} ${y1 + 6}`;
    for (let i = 0; i < n; i++) d += ` L ${x + (i % 2 === 0 ? 8 : -8)} ${y1 + 6 + step * (i + 0.5)}`;
    d += ` L ${x} ${y2 - 6}`;
    return wire(x, y1, x, y1 + 6) +
      `<path d="${d}" fill="none" stroke="#b4692c" stroke-width="2.2"/>` +
      wire(x, y2 - 6, x, y2) +
      `<text x="${lx}" y="${ly}" font-size="11" font-weight="600" fill="#8a4a15">${esc(label)}</text>`;
  };
  const ground = (x, y) => wire(x - 11, y, x + 11, y) + wire(x - 7, y + 5, x + 7, y + 5) + wire(x - 3, y + 10, x + 3, y + 10);
  const tag = (x, y, text, color = "#0d4f5c") =>
    `<text x="${x}" y="${y}" font-size="11" font-weight="700" fill="${color}">${esc(text)}</text>`;

  // VDD rail + RD
  s += wire(90, 40, 270, 40);
  s += `<circle cx="270" cy="40" r="13" fill="#0e7c86"/>`;
  s += `<text x="270" y="44" text-anchor="middle" font-size="10" font-weight="700" fill="#fff">VDD</text>`;
  s += tag(288, 44, `VDD = ${f3(v.vdd_v)} V`);
  s += resistorV(270, 52, 108, `RD = ${f3(v.rd_kohm)} kΩ`, 288, 84);
  s += wire(270, 108, 270, 155);
  s += `<circle cx="270" cy="135" r="3.5" fill="#162b36"/>`;
  s += tag(282, 137, `D · VD=${f3(q.vd_v)} V`);

  // FET symbol, N-channel, Drain ด้านบน / Source ด้านล่าง (G / D / S)
  const gateX = device === "jfet" ? 261 : 258;
  if (device === "emosfet") {
    // Enhancement mode: ช่องขาดเป็น 3 ตอน (normally off) + gate ฉนวน
    for (const [y1, y2] of [[155, 172], [178, 192], [198, 215]]) {
      s += `<line x1="270" y1="${y1}" x2="270" y2="${y2}" stroke="#162b36" stroke-width="5" stroke-linecap="round"/>`;
    }
    s += `<line x1="${gateX}" y1="166" x2="${gateX}" y2="204" stroke="#162b36" stroke-width="3" stroke-linecap="round"/>`;
    s += wire(215, 185, gateX, 185);
    s += tag(296, 177, "e-MOSFET · N-channel", "#0e7c86");
    s += tag(296, 191, "gate ฉนวน · enhancement", "#5b7280");
  } else if (device === "dmosfet") {
    // Depletion mode: ช่องต่อเนื่อง (normally on) + gate ฉนวน
    s += `<line x1="270" y1="155" x2="270" y2="215" stroke="#162b36" stroke-width="5" stroke-linecap="round"/>`;
    s += `<line x1="${gateX}" y1="166" x2="${gateX}" y2="204" stroke="#162b36" stroke-width="3" stroke-linecap="round"/>`;
    s += wire(215, 185, gateX, 185);
    s += tag(296, 177, "d-MOSFET · N-channel", "#0e7c86");
    s += tag(296, 191, "gate ฉนวน · depletion", "#5b7280");
  } else {
    // JFET: p-n junction gate (ลูกศรชี้เข้า channel สำหรับ N-channel)
    s += `<line x1="270" y1="155" x2="270" y2="215" stroke="#162b36" stroke-width="5" stroke-linecap="round"/>`;
    s += `<line x1="${gateX}" y1="172" x2="${gateX}" y2="198" stroke="#162b36" stroke-width="3" stroke-linecap="round"/>`;
    s += wire(215, 185, gateX, 185);
    s += `<polygon points="${gateX},185 ${gateX - 10},180 ${gateX - 10},190" fill="#162b36"/>`;
    s += tag(296, 177, "JFET · N-channel", "#0e7c86");
    s += tag(296, 191, "gate junction", "#5b7280");
  }
  s += `<circle cx="270" cy="155" r="2.5" fill="#162b36"/>`;
  s += `<circle cx="270" cy="215" r="2.5" fill="#162b36"/>`;
  s += tag(232, 177, "G", "#0d4f5c");
  s += tag(282, 240, `S · VS=${f3(q.vs_v)} V`);
  s += tag(300, 213, `ID=${f3(q.idq_ma)} mA`);
  s += tag(300, 227, `VDS=${f3(q.vdsq_v)} V`);

  // Source → RS → GND
  if (Number(v.rs_kohm) > 0) {
    s += wire(270, 215, 270, 252);
    s += resistorV(270, 252, 305, `RS = ${f3(v.rs_kohm)} kΩ`, 288, 280);
    s += wire(270, 305, 270, 315);
  } else {
    s += wire(270, 215, 270, 315);
    s += tag(288, 280, "RS = 0 (Source → GND)", "#8a4a15");
  }
  s += ground(270, 315);

  // Gate network by bias
  if (bias === "fixed") {
    s += `<circle cx="75" cy="185" r="19" fill="#eef4f7" stroke="#162b36" stroke-width="2"/>`;
    s += `<text x="75" y="189" text-anchor="middle" font-size="11" font-weight="700" fill="#162b36">VG</text>`;
    s += wire(94, 185, 215, 185);
    s += tag(36, 225, `VG = ${f3(v.vg_v)} V`, "#8a4a15");
  } else if (bias === "self") {
    s += wire(215, 185, 90, 185);
    s += wire(90, 185, 90, 315);
    s += ground(90, 315);
    s += tag(24, 235, "Gate → GND", "#8a4a15");
    s += tag(24, 250, "VGS = −ID·RS", "#8a4a15");
  } else if (bias === "divider") {
    s += resistorV(90, 52, 112, `R1 = ${f3(v.r1_kohm)} kΩ`, 104, 84);
    s += wire(90, 112, 90, 185);
    s += `<circle cx="90" cy="185" r="3.5" fill="#162b36"/>`;
    s += wire(90, 185, 215, 185);
    s += resistorV(90, 185, 295, `R2 = ${f3(v.r2_kohm)} kΩ`, 104, 245);
    s += wire(90, 295, 90, 315);
    s += ground(90, 315);
    s += tag(108, 172, `VG = VDD·R2/(R1+R2) = ${f3(q.vg_v)} V`, "#8a4a15");
  } else if (bias === "feedback") {
    s += wire(270, 135, 140, 135);
    s += resistorV(140, 135, 185, `RG = ${f3(v.rg_kohm)} kΩ`, 18, 162);
    s += wire(140, 185, 215, 185);
    s += tag(18, 118, "Drain → Gate (IG ≈ 0)", "#8a4a15");
    s += tag(18, 205, `VG ≈ VD = ${f3(q.vg_v)} V`, "#8a4a15");
  }

  $("schematic").innerHTML = svgCanvas(W, H, s);
}

async function analyze() {
  const payload = readFormValues();
  try {
    const resp = await fetch("/api/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await resp.json();
    if (!resp.ok || data.status === "ERROR") {
      renderError(data.message || "คำขอไม่ถูกต้อง");
      return;
    }
    renderResults(data);
    drawSchematic(data);
    drawTransfer(data);
    drawDrain(data);
  } catch (err) {
    renderError(`ไม่สามารถเชื่อมต่อเซิร์ฟเวอร์: ${err.message}`);
  }
}

async function init() {
  try {
    const resp = await fetch("/api/cases");
    const data = await resp.json();
    state.cases = data.cases;
    state.byId = Object.fromEntries(state.cases.map((c) => [c.case, c]));
    populateCaseSelect();
    $("case-select").addEventListener("change", (e) => selectCase(e.target.value));
    $("device-select").addEventListener("change", (e) => switchDevice(e.target.value));
    $("bias-select").addEventListener("change", (e) => switchBias(e.target.value));
    $("analyze-btn").addEventListener("click", analyze);
    $("reset-btn").addEventListener("click", () => selectCase(state.caseId));
    $("params-form").addEventListener("submit", (e) => { e.preventDefault(); analyze(); });
    $("params-form").addEventListener("keydown", (e) => {
      if (e.key === "Enter") { e.preventDefault(); analyze(); }
    });
    const query = new URLSearchParams(window.location.search);
    const overrides = {};
    for (const key of PARAM_ORDER) {
      if (query.has(key)) overrides[key] = query.get(key);
    }
    const wanted = query.get("case");
    const initial = wanted && state.byId[wanted] ? wanted : state.cases[0].case;
    selectCase(initial, true, overrides);
  } catch (err) {
    renderError(`โหลดตารางเคสไม่สำเร็จ: ${err.message}`);
  }
}

init();
