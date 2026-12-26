/* Fleet Digital Twin GUI. Plain JS, no build step.
   Data: Server-Sent Events from /events (every MQTT message the GUI server
   subscribes to, topic without the run-mode prefix). Actions: POST /api/*. */
"use strict";

const $ = (s) => document.querySelector(s);
const NS = "http://www.w3.org/2000/svg";
const S = 90;                      // px per metre on the plant map
const st = {
  cfg: null, hb: {}, sched: null, schedTs: 0, twin: null, twinTs: 0, feedback: {}, myRequests: new Set(),
  trail: [], logFilter: { sched: true, plant: true, robot: true, hmi: true }, toggles: {}, taskEvents: {},
};

// ------------------------------------------------------------------ utils
function el(tag, attrs = {}, parent = null, text = null) {
  const e = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
  if (text !== null) e.textContent = text;
  if (parent) parent.appendChild(e);
  return e;
}
function h(tag, cls, text) { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
const fmtT = (ts) => new Date((ts || Date.now() / 1000) * 1000).toLocaleTimeString([], { hour12: false });
const deg = (r) => (r * 180 / Math.PI);
const rad = (d) => (d * Math.PI / 180);
async function post(path, body) {
  try {
    const r = await fetch(path, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
    const j = await r.json().catch(() => ({}));
    if (!r.ok) addLog("hmi", "GUI", j.error || `HTTP ${r.status}`, "err");
    return j;
  } catch (e) { addLog("hmi", "GUI", String(e), "err"); return {}; }
}

// ------------------------------------------------------------------ map geometry
let geo = null;
function setupMap() {
  const L = st.cfg.layout || {}, f = L.floor || { xmin: -6, xmax: 2, ymin: -3, ymax: 3, grid_m: 0.5 };
  geo = { f, W: (f.xmax - f.xmin) * S, H: (f.ymax - f.ymin) * S };
  const svg = $("#map");
  svg.setAttribute("viewBox", `0 0 ${geo.W} ${geo.H}`);
  svg.innerHTML = "";
  const g = el("g", {}, svg);
  for (let x = Math.ceil(f.xmin / f.grid_m) * f.grid_m; x <= f.xmax; x += f.grid_m)
    el("line", { x1: px(x), y1: 0, x2: px(x), y2: geo.H, stroke: "var(--grid)", "stroke-width": Math.abs(x) < 1e-6 ? 2 : 1 }, g);
  for (let y = Math.ceil(f.ymin / f.grid_m) * f.grid_m; y <= f.ymax; y += f.grid_m)
    el("line", { x1: 0, y1: py(y), x2: geo.W, y2: py(y), stroke: "var(--grid)", "stroke-width": Math.abs(y) < 1e-6 ? 2 : 1 }, g);
  el("text", { x: 6, y: geo.H - 6, class: "lbl-svg" }, g, `grid ${f.grid_m} m · map frame`);

  // static plant furniture
  const locs = (st.cfg.stations || {}).locations || {};
  for (const [name, p] of Object.entries(locs)) {
    if (p.x == null) continue;
    const off = offset(p, 0.8);
    if (L.bins && L.bins[name]) {
      const b = L.bins[name], c = b.kind === "bad" ? "var(--bad)" : "var(--good)";
      el("rect", { x: px(off.x) - 40, y: py(off.y) - 22, width: 80, height: 44, rx: 6, fill: "none", stroke: c, "stroke-width": 2 }, g);
      el("text", { x: px(off.x), y: py(off.y) + 4, "text-anchor": "middle", class: "lbl-strong", id: `bin-${name}` }, g, "0");
      el("text", { x: px(off.x) + 46, y: py(off.y) + 4, class: "lbl-svg" }, g, b.label || name);
    }
    if (L.sources && L.sources[name]) {
      el("rect", { x: px(off.x) - 24, y: py(off.y) - 20, width: 48, height: 40, rx: 4, fill: "var(--grid)", stroke: "var(--belt-dark)" }, g);
      el("text", { x: px(off.x), y: py(off.y) + 4, "text-anchor": "middle", class: "lbl-strong" }, g, L.sources[name].product || "parts");
      el("text", { x: px(off.x), y: py(off.y) - 26, "text-anchor": "middle", class: "lbl-svg" }, g, "cell output");
    }
  }
  const cv = L.conveyor;
  if (cv) {
    const [ex, ey] = cv.entry_xy, [xx, xy] = cv.exit_xy;
    el("line", { x1: px(ex), y1: py(ey), x2: px(xx), y2: py(xy), stroke: "var(--belt)", "stroke-width": 0.3 * S, "stroke-linecap": "butt" }, g);
    el("line", { x1: px(ex), y1: py(ey), x2: px(xx), y2: py(xy), stroke: "var(--belt-dark)", "stroke-width": 1, "stroke-dasharray": "6 6", id: "beltDash" }, g);
    const sens = [["S1", 0], ["S2", cv.camera_at / cv.length_m], ["S3", 1]];
    for (const [n, t] of sens) {
      const x = ex + (xx - ex) * t, y = ey + (xy - ey) * t;
      el("circle", { cx: px(x) - 0.2 * S, cy: py(y), r: 5, fill: "var(--grid)", stroke: "var(--belt-dark)", id: `map-${n}` }, g);
      el("text", { x: px(x) - 0.2 * S - 22, y: py(y) + 4, class: "lbl-svg" }, g, n);
    }
    const cx = ex + (xx - ex) * cv.camera_at / cv.length_m, cy = ey + (xy - ey) * cv.camera_at / cv.length_m;
    el("rect", { x: px(cx) + 0.18 * S, y: py(cy) - 8, width: 18, height: 16, rx: 3, fill: "var(--ink)", id: "map-cam" }, g);
    el("text", { x: px(cx) + 0.18 * S + 22, y: py(cy) + 4, class: "lbl-svg" }, g, "SC3000");
    el("text", { x: px(ex) - 0.2 * S, y: py(Math.max(ey, xy)) - 0.25 * S, "text-anchor": "middle", class: "lbl-strong" }, g, "QC conveyor");
  }
  for (const [name, p] of Object.entries(locs)) {
    if (p.x == null) continue;
    const dashed = p.twin_placeholder ? "4 3" : null;
    el("circle", { cx: px(p.x), cy: py(p.y), r: 0.12 * S, fill: "none", stroke: "var(--accent)", "stroke-width": 1.5, ...(dashed ? { "stroke-dasharray": dashed } : {}) }, g);
    const tip = offset(p, 0.2);
    el("line", { x1: px(p.x), y1: py(p.y), x2: px(tip.x), y2: py(tip.y), stroke: "var(--accent)", "stroke-width": 1.5 }, g);
    el("text", { x: px(p.x) + 0.16 * S, y: py(p.y) + 0.3 * S, class: "lbl-svg" }, g, name + (p.twin_placeholder ? " *" : ""));
  }
  el("polyline", { id: "trail", fill: "none", stroke: "var(--amr)", "stroke-opacity": .35, "stroke-width": 2, "stroke-dasharray": "3 4" }, svg);
  el("g", { id: "goal" }, svg);
  el("g", { id: "beltParts" }, svg);
  el("g", { id: "amr" }, svg);
}
const px = (x) => (x - geo.f.xmin) * S;
const py = (y) => (geo.f.ymax - y) * S;
const offset = (p, d) => ({ x: p.x + d * Math.cos(p.theta || 0), y: p.y + d * Math.sin(p.theta || 0) });

function partColor(p) {
  if (!p) return "var(--unk)";
  if (p.verdict === "OK") return "var(--good)";
  if (p.verdict === "NG" || p.verdict === "INVALID") return "var(--bad)";
  return "var(--unk)";
}
function drawPart(parent, x, y, p, size = 16) {
  const g = el("g", {}, parent);
  el("rect", { x: x - size / 2, y: y - size / 2, width: size, height: size, rx: 3, fill: partColor(p), stroke: "var(--card)", "stroke-width": 1.5 }, g);
  if ($("#showTruth").checked && p && p.defective)
    el("text", { x, y: y + 4, "text-anchor": "middle", style: "font: 700 11px system-ui; fill: #fff" }, g, "✕");
  el("title", {}, g, `${p ? p.id : ""} ${p && p.verdict ? p.verdict : ""}${p && p.defective ? " (truly defective)" : ""}`);
}

// ------------------------------------------------------------------ render: plant
function amrPose() {
  if (st.twin && st.twin.amr && st.twin.amr.x != null) return st.twin.amr;
  const hb = st.hb["robot_01/amr"];
  if (hb && hb.pose) return { x: hb.pose.x, y: hb.pose.y, theta: hb.pose.theta, battery: hb.battery, estop: hb.estop };
  return null;
}
function armTarget(tw) {
  const L = st.cfg.layout, a = tw.arm;
  if (!a || !a.location) return null;
  const locs = (st.cfg.stations || {}).locations || {};
  if (L.conveyor && a.location === L.conveyor.location) {
    const [ex, ey] = L.conveyor.entry_xy, [xx, xy] = L.conveyor.exit_xy;
    return a.action === "pick" ? { x: xx, y: xy } : { x: ex, y: ey };
  }
  const p = locs[a.location];
  return p ? offset(p, 0.8) : null;
}
function reach(j) {   // horizontal reach (m) and height from J2/J3, schematic
  const k = st.cfg.layout.arm.links_m || { d1: 0.22, a2: 0.28, a3: 0.225 };
  const a = rad(j[1]), b = rad(j[1] + j[2]);
  return { r: k.a2 * Math.sin(a) + k.a3 * Math.sin(b), z: k.d1 + k.a2 * Math.cos(a) + k.a3 * Math.cos(b) };
}

function renderPlant() {
  if (!geo) return;
  const pose = amrPose(), tw = st.twin;
  const amrG = $("#amr"); amrG.innerHTML = "";
  const goalG = $("#goal"); goalG.innerHTML = "";
  const partsG = $("#beltParts"); partsG.innerHTML = "";
  if (pose) {
    const fp = (st.cfg.layout.amr || {}).footprint_m || [0.85, 0.75];
    const g = el("g", { transform: `translate(${px(pose.x)} ${py(pose.y)}) rotate(${-deg(pose.theta)})` }, amrG);
    const col = pose.estop ? "var(--bad)" : "var(--amr)";
    el("rect", { x: -fp[0] / 2 * S, y: -fp[1] / 2 * S, width: fp[0] * S, height: fp[1] * S, rx: 8, fill: col, "fill-opacity": .18, stroke: col, "stroke-width": 2 }, g);
    el("path", { d: `M ${fp[0] / 2 * S - 4} 0 L ${fp[0] / 2 * S - 18} -8 L ${fp[0] / 2 * S - 18} 8 Z`, fill: col }, g);
    el("text", { x: 0, y: fp[1] / 2 * S - 6, "text-anchor": "middle", class: "lbl-svg", transform: "" }, g, "robot_01");
    // arm, top view
    if (tw && tw.arm) {
      const j = tw.arm.joints, rr = Math.max(0.05, reach(j).r);
      let ang = pose.theta + rad(j[0]);
      const tgt = armTarget(tw);
      if (tgt && tw.arm.progress > 0) {
        const want = Math.atan2(tgt.y - pose.y, tgt.x - pose.x);
        const dist = Math.hypot(tgt.y - pose.y, tgt.x - pose.x);
        ang = want;
        const ext = tw.arm.phase === "approach" ? tw.arm.progress : tw.arm.phase === "retract" ? 1 - tw.arm.progress : 1;
        const tipLen = 0.1 + Math.max(0, dist - 0.1) * Math.max(0, Math.min(1, ext));
        drawArmTop(amrG, pose, ang, tipLen, tw);
      } else drawArmTop(amrG, pose, ang, rr, tw);
    }
    // trail + goal
    const last = st.trail[st.trail.length - 1];
    if (!last || Math.hypot(last[0] - pose.x, last[1] - pose.y) > 0.03) { st.trail.push([pose.x, pose.y]); st.trail = st.trail.slice(-400); }
    $("#trail").setAttribute("points", st.trail.map(([x, y]) => `${px(x)},${py(y)}`).join(" "));
    if (tw && tw.amr && tw.amr.goal) {
      const [gx, gy] = tw.amr.goal;
      el("circle", { cx: px(gx), cy: py(gy), r: 10, fill: "none", stroke: "var(--warn)", "stroke-width": 2, "stroke-dasharray": "3 3" }, goalG);
    }
    const loc = (st.hb["robot_01/amr"] || {}).at_location;
    $("#amrLine").textContent = `ONIX  (${pose.x.toFixed(2)}, ${pose.y.toFixed(2)}, ${((deg(pose.theta) % 360 + 540) % 360 - 180).toFixed(0)}°)  at ${loc || "—"}  battery ${pose.battery != null ? Number(pose.battery).toFixed(0) + "%" : "?"}`
      + (tw && tw.amr ? `  loc ${tw.amr.localization}%${tw.amr.estop ? "  E-STOP" : ""}${tw.amr.blocked ? "  BLOCKED" : ""}${tw.amr.charging ? "  charging" : ""}` : "");
  }
  if (tw && st.cfg.layout.conveyor) {
    const cv = st.cfg.layout.conveyor, [ex, ey] = cv.entry_xy, [xx, xy] = cv.exit_xy;
    for (const p of tw.parts.filter((p) => p.where === "belt")) {
      const t = p.s / cv.length_m;
      drawPart(partsG, px(ex + (xx - ex) * t), py(ey + (xy - ey) * t), p);
    }
    const s = tw.conveyor.sensors;
    for (const n of ["S1", "S2", "S3"]) { const c = $(`#map-${n}`); if (c) c.setAttribute("fill", s[n.toLowerCase()] ? "var(--warn)" : "var(--grid)"); }
    const cam = $("#map-cam"); if (cam) cam.setAttribute("fill", tw.conveyor.camera_online ? "var(--ink)" : "var(--bad)");
    const dash = $("#beltDash"); if (dash) dash.style.strokeDashoffset = tw.conveyor.motor ? String(-(Date.now() / 40) % 12) : "0";
    for (const [name, b] of Object.entries(tw.bins || {})) {
      const t = document.getElementById(`bin-${name}`);
      if (t) t.textContent = $("#showTruth").checked ? `${b.count} (${b.good}✓ ${b.bad}✕)` : String(b.count);
    }
    const a = tw.arm;
    $("#armLine").textContent = `Nova 2  ${MODE[a.mode] || a.mode}${a.project ? "  " + a.project + " · " + (a.phase || "") : ""}${a.holding ? "  holding " + a.holding : ""}`;
  } else if (!tw) {
    const arm = st.hb["robot_01/arm"];
    $("#armLine").textContent = arm ? `Nova 2  ${arm.detail || ""}` : "Arm —";
  }
}
const MODE = { 3: "POWEROFF", 4: "DISABLED", 5: "ENABLE", 7: "RUNNING", 9: "ERROR", 10: "PAUSE", 11: "COLLISION" };

function drawArmTop(parent, pose, ang, len, tw) {
  const x2 = pose.x + len * Math.cos(ang), y2 = pose.y + len * Math.sin(ang);
  const col = tw.arm.mode === 9 || tw.arm.mode === 11 ? "var(--bad)" : "var(--ink)";
  el("line", { x1: px(pose.x), y1: py(pose.y), x2: px(x2), y2: py(y2), stroke: col, "stroke-width": 7, "stroke-linecap": "round", "stroke-opacity": .75 }, parent);
  el("circle", { cx: px(pose.x), cy: py(pose.y), r: 7, fill: col }, parent);
  const held = tw.parts.find((p) => p.where === "gripper");
  if (held) drawPart(parent, px(x2), py(y2), held, 14);
}

// ------------------------------------------------------------------ render: conveyor strip + arm side view
function renderStation() {
  const tw = st.twin, svg = $("#belt"); svg.innerHTML = "";
  const cv = (st.cfg.layout || {}).conveyor;
  if (!cv) return;
  const x0 = 50, x1 = 550, y = 62, k = (x1 - x0) / cv.length_m;
  el("rect", { x: x0 - 14, y: y - 16, width: x1 - x0 + 28, height: 32, rx: 16, fill: "var(--belt)" }, svg);
  for (let i = 0; i < 24; i++) {
    const off = tw && tw.conveyor.motor && !tw.conveyor.jam ? (Date.now() / 25) % 22 : 0;
    const x = x0 + ((i * 22 + off) % (x1 - x0));
    el("line", { x1: x, y1: y - 14, x2: x, y2: y + 14, stroke: "var(--belt-dark)", "stroke-width": 1 }, svg);
  }
  const sens = [["S1 entry", 0], ["S2 camera", cv.camera_at], ["S3 exit", cv.length_m]];
  for (const [n, s] of sens) {
    const x = x0 + s * k, on = tw && tw.conveyor.sensors[n.slice(0, 2).toLowerCase()];
    el("circle", { cx: x, cy: y + 30, r: 6, fill: on ? "var(--warn)" : "var(--grid)", stroke: "var(--belt-dark)" }, svg);
    el("text", { x, y: y + 50, "text-anchor": "middle", class: "lbl-svg" }, svg, n);
  }
  const camX = x0 + cv.camera_at * k;
  el("rect", { x: camX - 14, y: 6, width: 28, height: 18, rx: 4, fill: tw && !tw.conveyor.camera_online ? "var(--bad)" : "var(--ink)" }, svg);
  el("path", { d: `M ${camX - 10} 24 L ${camX + 10} 24 L ${camX + 22} ${y - 16} L ${camX - 22} ${y - 16} Z`, fill: "var(--accent)", "fill-opacity": tw && tw.conveyor.state === "WAIT_RESULT" ? .25 : .06 }, svg);
  if (!tw) { $("#optaState").textContent = "no twin data"; return; }
  for (const p of tw.parts.filter((p) => p.where === "belt")) drawPart(svg, x0 + p.s * k, y, p, 22);
  const c = tw.conveyor, pill = $("#optaState");
  pill.textContent = c.state + (c.fault !== "NONE" ? " · " + c.fault : "");
  pill.className = "pill " + (c.state === "FAULT" ? "bad" : c.warnings.length ? "warn" : c.motor ? "info" : "good");
  const last = c.last ? `last ${c.last.part}: ${c.last.result}${c.last.valid ? "" : " (invalid)"} cycle ${c.last.cycle}` : "no result yet";
  $("#optaLine").textContent = `motor ${c.motor ? "ON" : "off"} · ${c.in_state_s}s in state · ${last}${c.warnings.length ? " · ⚠ " + c.warnings.join(", ") : ""}`;
  renderArmSide();
}

function renderArmSide() {
  const tw = st.twin, svg = $("#armView"); svg.innerHTML = "";
  if (!tw || !tw.arm) return;
  const a = tw.arm, k = st.cfg.layout.arm.links_m, sc = 260, bx = 200, gy = 168;
  el("line", { x1: 20, y1: gy, x2: 580, y2: gy, stroke: "var(--line)", "stroke-width": 2 }, svg);
  el("rect", { x: bx - 80, y: gy - 36, width: 160, height: 30, rx: 6, fill: "var(--amr)", "fill-opacity": .2, stroke: "var(--amr)" }, svg);
  el("circle", { cx: bx - 50, cy: gy - 4, r: 6, fill: "var(--belt-dark)" }, svg);
  el("circle", { cx: bx + 50, cy: gy - 4, r: 6, fill: "var(--belt-dark)" }, svg);
  const j = a.joints, b0 = { x: bx, y: gy - 36 };
  const p1 = { x: b0.x, y: b0.y - k.d1 * sc * 0.45 };
  const A = rad(j[1]), B = rad(j[1] + j[2]), C = rad(j[1] + j[2] + j[4]);
  const p2 = { x: p1.x + k.a2 * sc * Math.sin(A), y: p1.y - k.a2 * sc * Math.cos(A) };
  const p3 = { x: p2.x + k.a3 * sc * Math.sin(B), y: p2.y - k.a3 * sc * Math.cos(B) };
  const p4 = { x: p3.x + (k.d5 + k.d6) * sc * 0.6 * Math.sin(C), y: p3.y - (k.d5 + k.d6) * sc * 0.6 * Math.cos(C) };
  const col = a.mode === 9 || a.mode === 11 ? "var(--bad)" : "var(--ink)";
  const pts = [b0, p1, p2, p3, p4];
  for (let i = 0; i < pts.length - 1; i++)
    el("line", { x1: pts[i].x, y1: pts[i].y, x2: pts[i + 1].x, y2: pts[i + 1].y, stroke: col, "stroke-width": i === 0 ? 14 : 10 - i * 1.5, "stroke-linecap": "round", "stroke-opacity": .85 }, svg);
  for (const p of pts.slice(1, 4)) el("circle", { cx: p.x, cy: p.y, r: 5, fill: "var(--card)", stroke: col, "stroke-width": 2 }, svg);
  const held = tw.parts.find((p) => p.where === "gripper");
  if (held) drawPart(svg, p4.x, p4.y + 8, held, 16);
  el("text", { x: 360, y: 30, class: "lbl-strong" }, svg, a.project ? a.project : "idle (travel pose)");
  el("text", { x: 360, y: 50, class: "lbl-svg" }, svg, a.phase ? `phase: ${a.phase}` : "");
  el("text", { x: 360, y: 70, class: "lbl-svg" }, svg, "J " + j.map((v) => v.toFixed(0)).join("  "));
  el("text", { x: 360, y: 90, class: "lbl-svg" }, svg, a.alarms && a.alarms.length ? `alarms ${a.alarms.join(",")}` : "");
  if (a.progress) {
    el("rect", { x: 360, y: 102, width: 200, height: 6, rx: 3, fill: "var(--grid)" }, svg);
    el("rect", { x: 360, y: 102, width: 200 * a.progress, height: 6, rx: 3, fill: "var(--accent)" }, svg);
  }
  const pill = $("#armMode");
  pill.textContent = MODE[a.mode] || a.mode;
  pill.className = "pill " + (a.mode === 5 ? "good" : a.mode === 7 ? "info" : "bad");
}

// ------------------------------------------------------------------ robots, jobs, KPIs
function renderRobots() {
  const box = $("#robots"); box.innerHTML = "";
  const robots = (st.sched && st.sched.robots) || [];
  const ids = new Set(robots.map((r) => r.id));
  for (const key of Object.keys(st.hb)) { const id = key.split("/")[0]; if (!ids.has(id)) { ids.add(id); robots.push({ id, status: "?", subsystems: {} }); } }
  for (const r of robots) {
    const card = h("div", "robot"), top = h("div", "top");
    top.appendChild(h("span", "name", `${r.id}${r.name ? " · " + r.name : ""}`));
    const pills = h("span");
    const sp = h("span", "pill " + (r.status === "idle" ? "good" : r.status === "busy" ? "info" : r.status === "error" ? "bad" : "warn"), r.status);
    pills.appendChild(sp);
    if (r.healthy === false) { pills.appendChild(document.createTextNode(" ")); pills.appendChild(h("span", "pill bad", r.health_problem || "unhealthy")); }
    top.appendChild(pills);
    card.appendChild(top);
    if (r.reason) card.appendChild(h("div", "hint", r.reason));
    const subs = h("div", "subs");
    const subNames = new Set([...Object.keys(r.subsystems || {}), ...Object.keys(st.hb).filter((k) => k.startsWith(r.id + "/")).map((k) => k.split("/")[1])]);
    for (const s of subNames) {
      const hb = st.hb[`${r.id}/${s}`] || {}, info = (r.subsystems || {})[s] || {};
      const row = h("div", "sub-row");
      row.appendChild(h("span", "", s));
      row.appendChild(h("span", "detail", hb.detail || info.detail || ""));
      const right = h("span");
      const online = hb.online ?? info.online;
      right.appendChild(h("span", "pill " + (!online ? "bad" : hb.busy ? "info" : (hb.ready ?? info.ready) ? "good" : "warn"),
        !online ? "offline" : hb.busy ? "busy" : (hb.ready ?? info.ready) ? "ready" : "not ready"));
      const bat = hb.battery ?? info.battery;
      if (bat != null) { const b = h("span", "bar"); const i = h("i"); i.style.width = `${bat}%`; i.style.background = bat < 25 ? "var(--bad)" : bat < 50 ? "var(--warn)" : "var(--good)"; b.appendChild(i); b.title = `${bat.toFixed ? bat.toFixed(0) : bat}%`; right.appendChild(document.createTextNode(" ")); right.appendChild(b); }
      row.appendChild(right);
      subs.appendChild(row);
    }
    card.appendChild(subs);
    if (st.cfg.control && r.status !== "?") {
      const row = h("div", "row");
      const reset = h("button", "", "Reset"); reset.title = "after a person has recovered the robot (error state)";
      reset.onclick = () => post("/api/command", { cmd: "reset_robot", robot_id: r.id });
      const maint = h("button", "", r.status === "maintenance" ? "End maintenance" : "Maintenance");
      maint.onclick = () => post("/api/command", { cmd: "set_maintenance", robot_id: r.id, on: r.status !== "maintenance" });
      row.append(reset, maint);
      card.appendChild(row);
    }
    box.appendChild(card);
  }
  if (!robots.length) box.appendChild(h("div", "hint", "No robots yet: waiting for heartbeats and the scheduler status."));
  const age = st.schedTs ? Math.round(Date.now() / 1000 - st.sched.ts) : null;
  $("#schedAge").textContent = st.sched ? (st.sched.scheduler === "stopped" ? "scheduler STOPPED" : `scheduler status ${age}s ago`) : "no scheduler status";
}

function renderJobs() {
  const tb = $("#jobs tbody"); tb.innerHTML = "";
  const tasks = (st.sched && st.sched.tasks) || [];
  $("#pending").textContent = st.sched ? `${st.sched.pending} waiting step(s)` : "";
  for (const t of tasks.slice(0, 25)) {
    const tr = h("tr");
    tr.appendChild(h("td", "mono", t.task_id));
    tr.appendChild(h("td", "", t.product));
    const s = h("td"); s.appendChild(h("span", "pill " + ({ completed: "good", active: "info", failed: "bad", cancelled: "warn" }[t.state] || ""), t.state)); tr.appendChild(s);
    tr.appendChild(h("td", "", (t.current || []).map((c) => `${c.action}@${c.zone} (${c.robot})`).join(", ") || (t.state === "active" ? "waiting" : "")));
    tr.appendChild(h("td", "", t.branch || ""));
    const act = h("td");
    if (t.state === "active" && st.cfg.control) { const b = h("button", "", "Cancel"); b.onclick = () => post("/api/command", { cmd: "cancel_task", task_id: t.task_id }); act.appendChild(b); }
    tr.appendChild(act);
    tb.appendChild(tr);
    if (t.error) { const er = h("tr"); const td = h("td", "err", t.error); td.colSpan = 6; er.appendChild(td); tb.appendChild(er); }
  }
  if (!tasks.length) { const tr = h("tr"); const td = h("td", "hint", "No jobs yet. Send a prompt or submit a structured job."); td.colSpan = 6; tr.appendChild(td); tb.appendChild(tr); }
}

function renderKpis() {
  const box = $("#kpis"); box.innerHTML = "";
  const tasks = (st.sched && st.sched.tasks) || [];
  const count = (s) => tasks.filter((t) => t.state === s).length;
  const tw = st.twin, s = tw ? tw.stats : null;
  const items = [
    ["Jobs done", count("completed"), "good"], ["Jobs failed", count("failed") + count("cancelled"), count("failed") ? "bad" : ""],
    ["Active", count("active"), ""],
  ];
  if (s) items.push(["Inspected", s.inspected, ""], ["OK", s.ok, "good"], ["NG", s.ng + s.invalid, "bad"],
    ["Routed right", s.correct, "good"], ["Misrouted", s.misrouted, s.misrouted ? "bad" : ""],
    ["Avg cycle", s.avg_cycle_s != null ? s.avg_cycle_s + "s" : "—", ""]);
  if (s && s.lost_on_restart) items.push(["Lost on twin restart", s.lost_on_restart, "bad"]);   // only after one happened
  for (const [k, v, c] of items) { const d = h("div", "kpi " + c); d.appendChild(h("div", "v", String(v))); d.appendChild(h("div", "k", k)); box.appendChild(d); }
}

// ------------------------------------------------------------------ operator feedback
// hmi/feedback messages of one request are merged, so needs_confirmation stays set after the
// answer: a request awaits the operator only until it is forwarded, discarded or given up,
// and not while this browser's own answer is on its way.
const awaiting = (f) => !!f.needs_confirmation && !f.forwarded && !f.discarded && f.ok !== false && !f.answered;
async function answer(f, confirm) {
  f.answered = confirm ? "confirm" : "reject"; renderFeedback();
  const r = await post("/api/confirm", { request_id: f.request_id, confirm });
  if (!r.ok) {                                                 // not sent: let the operator try again
    const cur = st.feedback[f.request_id] || f;                // (a message may have merged into a new object meanwhile)
    cur.answered = null; renderFeedback();
  }
}
function renderFeedback() {
  const box = $("#feedback"); box.innerHTML = "";
  const items = Object.values(st.feedback).sort((a, b) => b.ts - a.ts).slice(0, 4);
  for (const f of items) {
    const wait = awaiting(f);
    const d = h("div", "fb " + (wait ? "ask" : f.ok === false ? "bad" : f.forwarded ? "ok" : ""));
    const head = f.forwarded ? "Sent to the scheduler" : f.discarded ? "Discarded" : f.ok === false ? "Not accepted"
      : f.answered ? (f.answered === "confirm" ? "Confirming…" : "Rejecting…")
      : wait ? "Understood as (confirm before robots move)" : "Thinking…";
    d.appendChild(h("div", "", `${head} · ${f.request_id}`));
    if (f.prompt) d.appendChild(h("div", "hint", `“${f.prompt}”`));
    if (f.instruction) d.appendChild(h("pre", "mono", JSON.stringify(f.instruction, null, 0)));
    if (f.error) d.appendChild(h("div", "", f.error));
    if (wait && st.cfg.control) {
      const row = h("div", "row");
      const ok = h("button", "primary", "Confirm"); ok.onclick = () => answer(f, true);
      const no = h("button", "", "Reject"); no.onclick = () => answer(f, false);
      row.append(ok, no); d.appendChild(row);
    }
    box.appendChild(d);
  }
}

// ------------------------------------------------------------------ links (from the GUI server, every 2 s)
function renderLinks(p) {
  const tb = $("#links tbody"); tb.innerHTML = "";
  for (const r of (p && p.rows) || []) {
    const tr = h("tr"), name = h("td", "", r.name || "?");
    if (r.sim) { const b = h("span", "pill info", "SIM"); b.title = "emulated by the digital twin, not the real device"; name.append(" ", b); }
    const state = h("td"); state.appendChild(h("span", "pill " + ({ ok: "good", warn: "warn", bad: "bad" }[r.state] || ""), r.state));
    tr.append(name, h("td", "mono small", r.endpoint || ""), state,
      h("td", "mono small", r.age_s != null ? `${r.age_s.toFixed(1)} s` : "—"), h("td", "small", r.detail || ""));
    tb.appendChild(tr);
  }
  $("#linksAge").textContent = p && p.ts ? `judged by the GUI server · ${fmtT(p.ts)}` : "";
}

// ------------------------------------------------------------------ MQTT traffic (from the GUI server, every 2 s)
// The main message path, drawn from what was actually seen: a step is green with traffic in the
// last 60 s, grey without. No traffic means "not seen", never "broken".
const MQTT_FLOW = [
  ["hmi/user_prompt", "prompt"], ["scheduler/instructions", "instruction"], ["robots/+/+/task", "task"],
  ["robots/+/+/status", "result"], ["scheduler/events", "events"], ["robots/+/+/state", "heartbeats"],
];
function renderMqtt(p) {
  if (!p) return;
  const c = p.client || {};
  const since = c.connected_for_s != null ? `connected for ${Math.round(c.connected_for_s)} s` : "DISCONNECTED";
  const last = c.last_disconnect ? ` · last disconnect ${fmtT(c.last_disconnect.ts)} (${c.last_disconnect.reason})` : "";
  $("#mqttClient").textContent = `GUI client: ${since} · reconnects ${c.reconnects || 0}${last}`;
  const byTopic = {}; for (const r of p.topics || []) byTopic[r.topic] = r;
  const flow = $("#mqttFlow"); flow.innerHTML = "";
  MQTT_FLOW.forEach(([topic, label], i) => {
    const r = byTopic[topic], live = r && r.per_min > 0, bad = r && r.invalid > 0;
    const chip = h("span", "pill " + (bad ? "warn" : live ? "good" : ""), label);
    chip.title = `${topic}: ${r ? `${r.per_min} in the last 60 s, ${r.messages} in total, ${r.invalid} invalid` : "not seen yet"}`;
    if (i) flow.append(h("span", "arrow", "→"));
    flow.append(chip);
  });
  const tb = $("#mqtt tbody"); tb.innerHTML = "";
  for (const r of p.topics || []) {
    const tr = h("tr"), inv = h("td", "mono small");
    inv.appendChild(r.invalid ? h("span", "pill bad", String(r.invalid)) : document.createTextNode("0"));
    tr.append(h("td", "mono small", r.topic), h("td", "mono small", String(r.messages)), h("td", "mono small", String(r.per_min)),
      h("td", "mono small", String(r.retained)), h("td", "mono small", r.last_age_s != null ? `${r.last_age_s.toFixed(1)} s ago` : "—"),
      inv, h("td", "small", r.last_problem || ""));
    tb.appendChild(tr);
  }
  const d = Object.entries(p.heartbeat_delay || {}).map(([a, v]) => `${a} ${v.p50_ms} ms (max ${v.max_ms})`);
  $("#mqttDelay").textContent = d.length ? `Heartbeat delay, agent "ts" to GUI (includes any clock offset between the machines): ${d.join(" · ")}` : "";
  const b = p.broker || {}, keys = Object.keys(b);
  $("#mqttBroker").textContent = keys.length
    ? `Broker ($SYS, ${p.broker_age_s != null ? `${p.broker_age_s.toFixed(0)} s old` : ""}): ` +
      [["version", ""], ["uptime", ""], ["clients_connected", " clients"], ["messages_received", " msgs in"],
       ["messages_sent", " msgs out"], ["load_received_1min", " msgs/min in"], ["retained_messages", " retained"]]
        .filter(([k]) => b[k] != null).map(([k, u]) => `${b[k]}${u}`).join(" · ")
    : "Broker statistics: not published by this broker ($SYS) or not readable for this client";
  $("#mqttAge").textContent = p.ts ? `seen by the GUI server · ${fmtT(p.ts)}` : "";
}

// ------------------------------------------------------------------ log
function addLog(cat, src, msg, level = "", ts = null) {
  const li = h("li", level); li.dataset.cat = cat;
  li.append(h("span", "t", fmtT(ts)), h("span", "src", src), h("span", "msg", msg));
  if (!st.logFilter[cat]) li.style.display = "none";
  const log = $("#log"); log.prepend(li);
  while (log.children.length > 400) log.removeChild(log.lastChild);
}
function schedEventText(e) {
  const bits = [];
  for (const k of ["subtask_id", "action", "zone", "robot_id", "from_robot", "branch", "passed", "reason", "error"])
    if (e[k] != null && e[k] !== "") bits.push(k === "passed" ? (e[k] ? "PASS" : "FAIL") : String(e[k]));
  return `${e.event}${e.task_id ? " " + e.task_id : ""} ${bits.join(" · ")}`;
}

// ------------------------------------------------------------------ message dispatch
function onMsg(m) {
  const t = m.t, p = m.p;
  if (t === "_gui/links") { renderLinks(p); return; }
  if (t === "_gui/mqtt") { renderMqtt(p); return; }
  if (t === "_gui/broker") { const b = $("#brokerBadge"); b.textContent = p.connected ? `broker ${st.cfg ? st.cfg.broker : ""}` : "broker DISCONNECTED"; b.className = "badge " + (p.connected ? "ok" : "bad"); return; }
  if (t === "twin/state") { st.twin = p; st.twinTs = Date.now(); syncControls(); return; }
  if (t === "twin/info") return;
  if (t === "scheduler/status") { st.sched = p; st.schedTs = Date.now(); renderRobots(); renderJobs(); renderKpis(); return; }
  let mm = t.match(/^robots\/([^/]+)\/([^/]+)\/state$/);
  if (mm) { st.hb[`${mm[1]}/${mm[2]}`] = p || {}; renderRobots(); return; }
  mm = t.match(/^robots\/([^/]+)\/([^/]+)\/status$/);
  if (mm) { if (!m.retained && p) addLog("robot", `${mm[1]}/${mm[2]}`, `${p.subtask_id || ""} ${p.state}${p.reason ? " · " + p.reason : ""}${p.error ? " · " + p.error : ""}`, p.state === "failed" ? "err" : p.state === "done" ? "ok" : "", p.ts || m.ts); return; }
  if (t === "scheduler/events" && p) {
    const lvl = /failed|rejected/.test(p.event) ? "err" : /completed/.test(p.event) ? "ok" : /queued|retry|reassigned/.test(p.event) ? "warn" : "";
    addLog("sched", "scheduler", schedEventText(p), lvl, p.ts); return;
  }
  if (t === "hmi/feedback" && p && p.request_id) {
    const old = st.feedback[p.request_id] || {};
    // a late echo (e.g. "nothing awaiting confirmation" after a second confirm) must not undo the outcome
    if (!((old.forwarded || old.discarded) && p.ok === false)) { st.feedback[p.request_id] = { ...old, ...p, ts: Date.now() }; renderFeedback(); }
    addLog("hmi", "reasoning", p.forwarded ? `forwarded ${JSON.stringify(p.instruction)}` : p.needs_confirmation ? `awaiting confirmation ${JSON.stringify(p.instruction)}` : p.error || JSON.stringify(p), p.ok === false ? "err" : "ok", m.ts);
    return;
  }
  if (t === "hmi/user_prompt") { const txt = typeof p === "string" ? p : p && p.prompt; addLog("hmi", "operator", `prompt: ${txt}`, "", m.ts);
    if (p && p.request_id) { const old = st.feedback[p.request_id];
      if (!old) { st.feedback[p.request_id] = { request_id: p.request_id, prompt: txt, ts: Date.now() }; renderFeedback(); }
      else if (!old.prompt) { old.prompt = txt; renderFeedback(); } }
    return; }
  if (t === "twin/events" && p) { addLog("plant", p.kind, p.text, p.level === "warn" ? "warn" : p.correct === false ? "err" : p.correct ? "ok" : "", p.ts); return; }
  if (/autonomous\/product\/Transformation$/.test(t) && p) { if (!m.retained) addLog("plant", "Opta MQTT", `verdict ${p.result}${p.valid === false ? " (invalid)" : ""} cycle ${p.cycle}`, p.result === "OK" ? "ok" : "err", m.ts); return; }
  if (/^qc\/[^/]+\/request$/.test(t) && p) { addLog("plant", "qc agent", `waiting for the verdict of ${p.product || "part"} (${p.request_id || ""})`, "", m.ts); return; }
  if (/^cra\//.test(t)) { addLog("sched", t.replace("cra/", "central-"), typeof p === "string" ? p : (p && (p.text || p.message)) || JSON.stringify(p), t.endsWith("alerts") ? "warn" : "", m.ts); return; }
}

// ------------------------------------------------------------------ controls
function syncControls() {
  const tw = st.twin; if (!tw) return;
  const set = (id, v) => { const e = $(id); if (document.activeElement !== e) e.value = v; $(id + "Out").textContent = Number(v).toFixed(2).replace(/\.00$/, ""); };
  set("#defect", tw.camera.defect_rate || 0); set("#miss", tw.camera.miss_rate || 0); set("#speed", tw.speed || 1);
  const flags = { amr_estop: tw.amr.estop, amr_block: tw.amr.blocked, arm_alarm: tw.arm.mode === 9, belt_jam: tw.conveyor.jam, camera_offline: !tw.conveyor.camera_online };
  for (const [k, v] of Object.entries(flags)) { const b = document.querySelector(`[data-toggle="${k}"]`); if (b) b.classList.toggle("on", !!v); st.toggles[k] = !!v; }
}
function wireControls() {
  document.querySelectorAll("[data-twin]").forEach((b) => b.onclick = () => post("/api/twin", JSON.parse(b.dataset.twin)));
  document.querySelectorAll("[data-toggle]").forEach((b) => b.onclick = () => post("/api/twin", { cmd: b.dataset.toggle, on: !st.toggles[b.dataset.toggle] }));
  const slide = (id, fn) => { const e = $(id); e.oninput = () => $(id + "Out").textContent = e.value; e.onchange = () => post("/api/twin", fn(Number(e.value))); };
  slide("#defect", (v) => ({ cmd: "camera_rates", defect_rate: v }));
  slide("#miss", (v) => ({ cmd: "camera_rates", miss_rate: v }));
  slide("#speed", (v) => ({ cmd: "speed", value: v }));
  $("#sendPrompt").onclick = async () => {
    const text = $("#prompt").value.trim() || $("#prompt").placeholder;
    $("#promptHint").textContent = "sent, waiting for the model…";
    const r = await post("/api/prompt", { prompt: text });
    // The model's answer can arrive over SSE before this HTTP response does (the mock LLM answers in
    // milliseconds): add what this response knows, never overwrite an answer that is already here.
    if (r.request_id) {
      const old = st.feedback[r.request_id];
      if (!old) st.feedback[r.request_id] = { request_id: r.request_id, prompt: text, ts: Date.now() };
      else if (!old.prompt) old.prompt = text;
      renderFeedback();
    }
    setTimeout(() => $("#promptHint").textContent = "", 4000);
  };
  $("#sendJob").onclick = async () => {
    const n = Math.max(1, Math.min(50, Number($("#jCount").value) || 1));
    for (let i = 0; i < n; i++)
      await post("/api/job", { product: $("#jProduct").value, source: $("#jSource").value, quality_check: $("#jQc").value, success_dest: $("#jOk").value, fail_dest: $("#jNg").value });
  };
  document.querySelectorAll("[data-f]").forEach((c) => c.onchange = () => {
    st.logFilter[c.dataset.f] = c.checked;
    document.querySelectorAll(`#log li[data-cat="${c.dataset.f}"]`).forEach((li) => li.style.display = c.checked ? "" : "none");
  });
}
function fillSelects() {
  const locs = st.cfg.locations || [];
  const pick = (id, def) => { const s = $(id); s.innerHTML = ""; for (const l of locs) { const o = h("option", "", l); o.value = l; if (l === def) o.selected = true; s.appendChild(o); } };
  pick("#jSource", "manufacturing_1"); pick("#jQc", "quality_station"); pick("#jOk", "package_area"); pick("#jNg", "waste_area");
}

// ------------------------------------------------------------------ boot
async function boot() {
  st.cfg = await (await fetch("/api/config")).json();
  $("#describe").textContent = st.cfg.describe;
  const mb = $("#modeBadge");
  mb.textContent = st.cfg.mode === "twin" ? "DIGITAL TWIN · simulated plant" : "MIRROR · real plant" + (st.cfg.control ? " (control ON)" : " (read-only)");
  mb.className = "badge " + (st.cfg.mode === "twin" ? "sim" : "real");
  $("#orchBadge").textContent = `orchestrator: ${st.cfg.orchestrator === "central" ? "Central Reasoning Agent" : "Task Scheduler + reasoning agent"}`;
  $("#llmBadge").textContent = `LLM ${st.cfg.llm.model}`;
  if (st.cfg.mode !== "twin") { $("#faultCard").classList.add("disabled"); $("#faultCard .hint").textContent = "not available on the real plant"; }
  if (!st.cfg.control) { $("#controlHint").textContent = "read-only"; ["#sendPrompt", "#sendJob"].forEach((s) => $(s).disabled = true); }
  fillSelects();
  setupMap();
  wireControls();
  renderRobots(); renderJobs(); renderKpis(); renderFeedback();
  const es = new EventSource("/events");
  es.onmessage = (ev) => { try { onMsg(JSON.parse(ev.data)); } catch (e) { console.error(e); } };
  es.onerror = () => { const b = $("#brokerBadge"); b.textContent = "GUI server unreachable"; b.className = "badge bad"; };
  const frame = () => { renderPlant(); renderStation(); requestAnimationFrame(frame); };
  requestAnimationFrame(frame);
  setInterval(() => { renderKpis(); renderRobots(); }, 2000);
}
boot();
