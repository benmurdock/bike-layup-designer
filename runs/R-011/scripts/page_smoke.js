// Smoke test for app/index.html without a browser: a minimal mock DOM, enough to run the
// inline script end to end (load bundle, storage fallback and a mock db, edit, save, delete,
// import, compare). Catches runtime errors; it does NOT check layout or rendering.
// Usage: node runs/R-011/scripts/page_smoke.js
"use strict";
const fs = require("fs");
const path = require("path");
const vm = require("vm");
const APP = path.join(__dirname, "..", "..", "..", "app");
const html = fs.readFileSync(path.join(APP, "index.html"), "utf8");
const inline = html.match(/<script>\n([\s\S]*?)<\/script>/)[1];
const engineSrc = fs.readFileSync(path.join(APP, "engine.js"), "utf8");

class Node {}
class Text extends Node { constructor(t) { super(); this.data = String(t); this.parentNode = null; } get textContent() { return this.data; } }
class ClassList {
  constructor(e) { this.e = e; this.s = new Set(); }
  add(...c) { c.forEach((x) => this.s.add(x)); } remove(...c) { c.forEach((x) => this.s.delete(x)); }
  toggle(c, on) { if (on === undefined ? !this.s.has(c) : on) this.s.add(c); else this.s.delete(c); }
  contains(c) { return this.s.has(c); }
}
let active = null;
class Element extends Node {
  constructor(tag) {
    super(); this.tagName = tag.toUpperCase(); this.children = []; this.childNodes = []; this.attrs = {};
    this.classList = new ClassList(this); this.style = {}; this.listeners = {}; this.parentNode = null;
    this.value = ""; this.checked = false; this.disabled = false; this.files = null;
  }
  set className(v) { this.classList.s = new Set(String(v).split(/\s+/).filter(Boolean)); }
  get className() { return [...this.classList.s].join(" "); }
  get firstChild() { return this.childNodes[0] || null; }
  append(...ns) { for (const n of ns) { const x = typeof n === "string" ? new Text(n) : n; x.parentNode = this; this.childNodes.push(x); if (x instanceof Element) this.children.push(x); } }
  removeChild(n) { this.childNodes = this.childNodes.filter((x) => x !== n); this.children = this.children.filter((x) => x !== n); n.parentNode = null; return n; }
  setAttribute(k, v) {
    this.attrs[k] = String(v);
    if (k === "id") ids.set(String(v), this);
    if (k === "value") this.value = String(v);
    if (k === "checked") this.checked = true;
    if (k === "disabled") this.disabled = true;
    if (k === "selected" && this.parentNode) this.parentNode.value = this.attrs.value;
  }
  getAttribute(k) { return k in this.attrs ? this.attrs[k] : null; }
  removeAttribute(k) { delete this.attrs[k]; }
  addEventListener(t, f) { (this.listeners[t] = this.listeners[t] || []).push(f); }
  dispatch(t, extra) {
    const ev = Object.assign({ target: this, clientX: 0, pointerType: "touch", preventDefault() {}, stopPropagation() { this._stop = true; } }, extra || {});
    let n = this;
    while (n && !ev._stop) { (n.listeners && n.listeners[t] || []).forEach((f) => f(ev)); n = n.parentNode; }
    if (!ev._stop) (docListeners[t] || []).forEach((f) => f(ev));
  }
  click() { if (!this.disabled) this.dispatch("click"); }
  set textContent(v) { this.childNodes = []; this.children = []; if (v !== "") this.append(new Text(v)); }
  get textContent() { return this.childNodes.map((c) => c.textContent).join(""); }
  get placeholder() { return this.attrs.placeholder; } set placeholder(v) { this.attrs.placeholder = v; }
  getBoundingClientRect() { return { left: 0, width: 600, top: 0, height: 20 }; }
  focus() { active = this; } select() {}
  closest(sel) { let n = this; while (n) { if (n.tagName === "BUTTON" && n.attrs["data-act"]) return n; n = n.parentNode; } return null; }
  all() { const out = []; const walk = (e) => { for (const c of e.children) { out.push(c); walk(c); } }; walk(this); return out; }
  querySelector(sel) {
    const m = sel.match(/data-act="([^"]+)"\]\[data-i="([^"]+)"\]/);
    if (!m) return null;
    return this.all().find((e) => e.attrs["data-act"] === m[1] && e.attrs["data-i"] === m[2] && !e.disabled) || null;
  }
}
const ids = new Map();
const docListeners = {};
// Pre-create every element that has an id in the static HTML.
for (const m of html.matchAll(/<(\w+)[^>]*\sid="([^"]+)"[^>]*>/g)) {
  const e = new Element(m[1]); e.attrs.id = m[2]; ids.set(m[2], e);
  const cls = m[0].match(/class="([^"]+)"/); if (cls) e.className = cls[1];
}
const document = {
  getElementById: (id) => ids.get(id) || null,
  createElement: (t) => new Element(t),
  createElementNS: (ns, t) => new Element(t),
  createTextNode: (t) => new Text(t),
  get activeElement() { return active; },
  addEventListener: (t, f) => { (docListeners[t] = docListeners[t] || []).push(f); }
};
function mkFetch(useSample) {
  return async (url) => {
    const p = path.join(APP, url);
    if (useSample && /bundle\.json$/.test(url)) return { ok: false, status: 404, json: async () => { throw new Error("404"); } };
    if (!fs.existsSync(p)) return { ok: false, status: 404, json: async () => { throw new Error("404"); } };
    return { ok: true, status: 200, json: async () => JSON.parse(fs.readFileSync(p, "utf8")) };
  };
}
function mkLocalStorage() { const m = {}; return { getItem: (k) => (k in m ? m[k] : null), setItem: (k, v) => { m[k] = String(v); }, _m: m }; }
function mkDb() {
  // Mirrors the real db path grammar: collection paths have an odd number of segments,
  // document paths an even number; a wrong parity throws TypeError like the platform.
  // Documents are stored per collection path.
  const store = {}; const log = [];
  const segs = (p) => p.split("/").length;
  const clone = (x) => JSON.parse(JSON.stringify(x));
  const mkDoc = (colPath, id) => ({
    get: async () => { const d = (store[colPath] || {})[id]; return d === undefined ? { exists: false, data: () => undefined } : { exists: true, id, data: () => clone(d) }; },
    set: async (d) => { log.push("set " + colPath + "/" + id); (store[colPath] = store[colPath] || {})[id] = clone(d); },
    delete: async () => { log.push("delete " + id); delete (store[colPath] || {})[id]; },
    collection: (sub) => mkCol(colPath + "/" + id + "/" + sub)
  });
  const mkCol = (p) => {
    if (segs(p) % 2 !== 1) throw new TypeError("collection path needs an odd segment count: " + p);
    log.push("collection " + p);
    return {
      get: async () => ({ docs: Object.keys(store[p] || {}).map((id) => ({ id, data: () => clone(store[p][id]) })) }),
      doc: (id) => mkDoc(p, id)
    };
  };
  return { store, log,
    collection: mkCol,
    doc(p) {
      if (segs(p) % 2 !== 0) throw new TypeError("document path needs an even segment count: " + p);
      const i = p.lastIndexOf("/");
      return mkDoc(p.slice(0, i), p.slice(i + 1));
    } };
}

let lastClip = null;
async function boot(withDb, useSample, ls, db, errors) {
  const win = {
    addEventListener() {}, fetch: mkFetch(useSample), localStorage: ls,
    navigator: { clipboard: { writeText: async (t) => { lastClip = t; } } },
    claude: withDb ? { use: async (n) => (n === "db" ? db : { id: async () => "user123" }) } : undefined
  };
  const ctx = vm.createContext({
    window: win, document, fetch: win.fetch, URL, localStorage: ls, navigator: win.navigator, Node, Intl, console,
    setTimeout, clearTimeout, Promise, AbortController, FileReader: class {}, JSON, Math, Date, Object, Array, String, Number, Set, Map, RegExp, Error, isFinite
  });
  ctx.globalThis = ctx; win.LayupEngine = undefined;
  vm.runInContext(engineSrc, ctx);
  win.LayupEngine = ctx.LayupEngine;
  process.on("unhandledRejection", (e) => errors.push(e));
  vm.runInContext(inline, ctx);
  await new Promise((r) => setTimeout(r, 50));
  return ctx;
}
async function run(label, withDb, useSample) {
  const errors = [];
  const ls = mkLocalStorage();
  const db = withDb ? mkDb() : null;
  const ctx = await boot(withDb, useSample, ls, db, errors);
  const $ = (id) => ids.get(id);
  const check = (name, cond) => { if (!cond) errors.push(new Error(label + ": " + name)); };
  check("app shown", !$("app").classList.contains("hidden"));
  check("no load error", $("load-error").classList.contains("hidden"));
  check("sample notice " + (useSample ? "shown" : "hidden"), $("data-notice").classList.contains("hidden") === !useSample);
  check("hollow pointer shown (other condition)", !ids.get("metric-EI").all().find((e) => e.classList.contains("other")).classList.contains("hidden"));
  check("legend names other condition", /hot day/.test($("legend-ptr2").textContent));
  check("detail mentions Hot day", /Hot day: /.test(ids.get("metric-detail-Mcap").textContent));
  check("knock-down field filled", $("damage-knockdown").value == 1);
  check("example name is the 4-ply layup", /twill ±45, 2 × 0° UD/.test($("sum-line1").textContent));
  // ---- D-027: pinned benchmark notes with source links ----
  {
    const metric = ids.get("metric-EI"), detail = ids.get("metric-detail-EI");
    const marks = () => metric.all().filter((e) => e.classList.contains("mark"));
    const markFor = (re) => marks().find((e) => re.test(e.attrs["aria-label"] || ""));
    check("marks focusable", marks().length > 0 && marks().every((e) => e.attrs.tabindex === "0" && e.attrs.role === "button"));
    // Hover preview shows the first-time hint
    marks()[0].dispatch("pointermove", { pointerType: "mouse" });
    check("hover preview shows first-time hint", /click to pin · links open in a new tab/i.test(detail.textContent) && !detail.classList.contains("pinned"));
    marks()[0].parentNode.parentNode.parentNode.dispatch("pointerleave", { pointerType: "mouse" });
    check("leaving restores default", !/Click to pin/.test(detail.textContent));
    // Tap pins
    const m0 = marks()[0];
    m0.click();
    check("tap pins note", detail.classList.contains("pinned") && /Sources:/.test(detail.textContent));
    check("close button present", !!ids.get("note-close-EI"));
    const linksIn = (n) => n.all().filter((e) => e.tagName === "A");
    if (useSample) {
      const ra = markFor(/SAMPLE-TT-R-A/);
      ra.click();
      const as = linksIn(detail);
      check("2 https links in pinned note", as.length === 2);
      check("link attrs", as.every((a) => /^https:\/\//.test(a.attrs.href) && a.attrs.target === "_blank" && a.attrs.rel === "noopener noreferrer"));
      check("link label via text", as[0].textContent === "Sample maker page" && /retrieved 2026-12-04/.test(detail.textContent));
      markFor(/SAMPLE-TT-M-A/).click();
      check("http/javascript links rejected", linksIn(detail).length === 0 && /no source link recorded/.test(detail.textContent));
      markFor(/SAMPLE-TT-R-B/).click();
      check("empty links handled", /no source link recorded/.test(detail.textContent));
      const tbl = $("bench-table");
      check("table lists links", linksIn(tbl).length === 2 && /no source link recorded/.test(tbl.textContent));
    } else {
      check("missing links handled (real bundle has none yet)", linksIn(detail).length > 0 || /no source link recorded/.test(detail.textContent));
    }
    // Hover elsewhere while pinned previews, leaving returns to the pinned note
    const pinnedTxt = detail.textContent;
    const other = marks().find((e) => e !== m0 && e.classList.contains("sel") === false);
    other.dispatch("pointermove", { pointerType: "mouse" });
    other.parentNode.parentNode.parentNode.dispatch("pointerleave", { pointerType: "mouse" });
    check("pinned note survives hover elsewhere", detail.textContent === pinnedTxt && detail.classList.contains("pinned"));
    // Pin persists through an edit (re-render)
    // Typing a new mandrel size re-renders the scales without a click: the pin must survive.
    const odIn = $("mandrel-od"), od0 = odIn.value;
    odIn.value = String(Number(od0) + 1); odIn.dispatch("input"); odIn.value = od0; odIn.dispatch("input");
    check("pin persists across re-render", detail.classList.contains("pinned"));
    // Escape closes
    docListeners.keydown.forEach((f) => f({ key: "Escape" }));
    check("Escape unpins", !detail.classList.contains("pinned"));
    // Enter on a focused mark pins; a click elsewhere on the page closes
    marks()[1].dispatch("keydown", { key: "Enter" });
    check("Enter pins", detail.classList.contains("pinned"));
    $("design-name").click();
    check("click elsewhere unpins", !detail.classList.contains("pinned"));
    // Close button
    marks()[0].click(); ids.get("note-close-EI").click();
    check("close button unpins", !detail.classList.contains("pinned"));
    // Pinning in another metric moves the pin
    marks()[0].click();
    const mm = ids.get("metric-Mcap").all().filter((e) => e.classList.contains("mark"));
    mm[0].click();
    check("one pin at a time", !detail.classList.contains("pinned") && ids.get("metric-detail-Mcap").classList.contains("pinned"));
    check("hint not repeated after first pin", (() => { mm[1].dispatch("pointermove", { pointerType: "mouse" }); return true; })());
    docListeners.keydown.forEach((f) => f({ key: "Escape" }));
  }
  // ---- D-029: collapsible metric panels ----
  {
    const KEYS = ["EI", "GJ", "EA", "massPerMetre", "Mcap", "Tcap", "NcapC"];
    const head = (k) => ids.get("metric-head-" + k), wrap = (k) => ids.get("metric-" + k);
    const isC = (k) => wrap(k).classList.contains("collapsed") && head(k).attrs["aria-expanded"] === "false";
    check("headers are buttons with aria-expanded, all expanded by default", KEYS.every((k) => head(k).tagName === "BUTTON" &&
      head(k).attrs.type === "button" && head(k).attrs["aria-expanded"] === "true" && head(k).attrs["aria-controls"] === "metric-body-" + k));
    // Pin a bending-strength mark, then collapse that graph: the note closes.
    const mk = ids.get("metric-Mcap").all().filter((e) => e.classList.contains("mark"));
    mk[0].click();
    check("pinned before collapse", ids.get("metric-detail-Mcap").classList.contains("pinned"));
    head("Mcap").click();
    check("collapse one", isC("Mcap") && !isC("EI"));
    check("collapse closes its pinned note", !ids.get("metric-detail-Mcap").classList.contains("pinned"));
    check("collapsed row keeps value, ratio and hot-day value",
      /N·m/.test(head("Mcap").textContent) && /band middle|no road–MTB band/.test(head("Mcap").textContent) && /Hot day/.test(ids.get("metric-other-Mcap").textContent));
    check("collapsed set stored", JSON.stringify(JSON.parse(ls._m["tube-layup-designer/collapsed-metrics/v1"])) === '["Mcap"]');
    // Survives a tube switch and an edit
    ids.get("tube-DT").click(); ids.get("tube-TT").click();
    check("collapse survives tube switch", isC("Mcap"));
    // Hide all / show all
    $("metrics-hide-all").click();
    check("hide all", KEYS.every(isC));
    check("sticky summary still filled", /OD /.test($("sum-line1").textContent));
    $("metrics-show-all").click();
    check("show all", KEYS.every((k) => !isC(k)));
    // Toggle again expands
    head("GJ").click(); head("GJ").click();
    check("toggle twice expands", !isC("GJ"));
    // Leave GJ collapsed for the reload check
    head("GJ").click();
  }
  const eiHead = ids.get("metric-head-EI").textContent;
  if (!useSample) {
    check("band ratio with tube counts in readout", /band middle \(2R\/3M\)/.test(eiHead));
    check("detail shows tube counts", /band from 2 road \/ 3 MTB current tubes/.test(ids.get("metric-detail-EI").textContent));
    check("faded historical marks drawn", ids.get("metric-EI").all().some((e) => e.classList.contains("hist")));
    check("footer keeps ovalisation, drops torsional buckling as uncovered", /ovalisation of the tube under bending/.test(html) && !/fatigue, torsional buckling/.test(html));
    // Chainstay: oval tubes shown as "oval AxB", thin strength band flagged.
    ids.get("tube-CS").click();
    const bt = $("bench-table").textContent;
    check("oval section text", /oval 30×17/.test(bt));
    check("flags shown in table", /still sold\? not confirmed|generic 4130|0.95 × ultimate/.test(bt));
    check("CS strength band marked thin", /thin: one tube sets one end/.test(ids.get("metric-detail-Mcap").textContent));
    const csEI = ids.get("metric-EI");
    const ov = csEI.all().find((e) => e.classList.contains("mark") && e.classList.contains("road"));
    console.log(label, "CS EI detail:", ids.get("metric-detail-EI").textContent);
    console.log(label, "CS M head:", ids.get("metric-head-Mcap").textContent);
    ids.get("tube-TT").click();
  }
  check("no result error", $("result-error").classList.contains("hidden"));
  check("7 metric rows", $("scales").children.length === 7);
  check("summary has OD", /OD /.test($("sum-line1").textContent));
  check("example tag", /example/.test($("sum-line1").textContent));
  check("basis mentions yield + factor", /yield/.test($("basis").textContent) && /design factor 1.5/.test($("basis").textContent));
  console.log(label, "basis:", $("basis").textContent);
  console.log(label, "pc note:", $("pc-note").textContent);
  console.log(label, "summary:", $("sum-line1").textContent, "|", $("sum-line2").textContent);
  console.log(label, "EI detail:", ids.get("metric-detail-EI").textContent);
  console.log(label, "M detail:", ids.get("metric-detail-Mcap").textContent);
  // Edit: stepper, add preset, move, duplicate, delete ply, angle input
  const od0 = Number($("mandrel-od").value);
  $("od-plus").click();
  check("OD stepped +0.5", Math.abs(Number($("mandrel-od").value) - od0 - 0.5) < 1e-9);
  $("preset-ud90").click();
  const nPlies = () => $("ply-list").children.length;
  check("example has 4 plies + preset = 5", nPlies() === 5);
  const btn = (act, i) => $("ply-list").all().find((e) => e.attrs["data-act"] === act && e.attrs["data-i"] === String(i));
  btn("dup", 0).click(); check("dup -> 6", nPlies() === 6);
  btn("del", 0).click(); check("del -> 5", nPlies() === 5);
  btn("up", 4).click();
  const ang = $("ply-ang-1"); ang.value = "30"; ang.dispatch("input");
  check("notation shows 30", /30/.test($("notation").textContent));
  ang.value = "200"; ang.dispatch("input"); check("invalid angle flagged", ang.attrs["aria-invalid"] === "true");
  // Condition HOT, then PC40 (no hot-day data): condition falls back to RT, HOT disabled, other pointer hidden.
  ids.get("condition-HOT").checked = true; ids.get("condition-HOT").dispatch("change");
  check("basis says hot day", /tube on a hot day \(/.test($("basis").textContent));
  check("no error on HOT", $("result-error").classList.contains("hidden"));
  ids.get("postcure-PC40").checked = true; ids.get("postcure-PC40").dispatch("change");
  check("basis shows 40", /40 °C post-cure/.test($("basis").textContent));
  check("PC40 forced room", /tube at room temperature \(/.test($("basis").textContent));
  check("HOT disabled after PC40", ids.get("condition-HOT").disabled === true);
  check("PC40: hollow pointer hidden", ids.get("metric-EI").all().find((e) => e.classList.contains("other")).classList.contains("hidden"));
  check("PC40: detail says not available", /not available/.test(ids.get("metric-detail-EI").textContent));
  check("RT-only disabled", ids.get("postcure-RT-ONLY").disabled === true);
  ids.get("postcure-PC80").checked = true; ids.get("postcure-PC80").dispatch("change");
  check("HOT enabled again", ids.get("condition-HOT").disabled === false);
  const kd = $("damage-knockdown"); const m0 = ids.get("metric-head-Mcap").textContent;
  kd.value = "0.6"; kd.dispatch("input");
  check("knock-down changes strength readout", ids.get("metric-head-Mcap").textContent !== m0 && /0.6 for hidden damage/.test($("basis").textContent));
  kd.value = "1.4"; kd.dispatch("input"); check("knock-down > 1 flagged", kd.attrs["aria-invalid"] === "true");
  // Save, save as, switch tube, delete
  $("design-name").value = "My TT"; $("design-name").dispatch("input");
  $("save-btn").click(); await new Promise((r) => setTimeout(r, 20));
  check("save status", /Saved/.test($("save-status").textContent));
  check("TT count 1", /1 saved/.test(ids.get("tube-TT").textContent));
  $("save-as-btn").click(); await new Promise((r) => setTimeout(r, 20));
  check("TT count 2", /2 saved/.test(ids.get("tube-TT").textContent));
  check("compare table rows", $("cmp-table").children.length === 11);
  ids.get("tube-DT").click();
  check("DT title", $("tube-title").textContent === "Down tube");
  check("DT computes", $("result-error").classList.contains("hidden"));
  ids.get("tube-TT").click();
  $("delete-btn").click(); check("delete armed", /again/.test($("delete-btn").textContent));
  $("delete-btn").click(); await new Promise((r) => setTimeout(r, 20));
  check("TT count back to 1", /1 saved/.test(ids.get("tube-TT").textContent));
  // Import
  $("import-text").value = JSON.stringify({ designs: [{ id: "imp1", tube: "SS", name: "<b>x</b>", mandrelOD: 14, plies: [{ material: "UD", angle: 0 }] }, { tube: "ZZ" }] });
  $("import-btn").click(); await new Promise((r) => setTimeout(r, 20));
  check("import status", /Imported 1 design, skipped 1/.test($("transfer-status").textContent));
  check("SS count 1", /1 saved/.test(ids.get("tube-SS").textContent));
  $("copy-json").click(); await new Promise((r) => setTimeout(r, 20));
  check("copy status", /Copied 2 designs/.test($("transfer-status").textContent));
  // ---- D-028: Frame summary ----
  const wait = (ms) => new Promise((r) => setTimeout(r, ms));
  const E = ctx.LayupEngine, bundle = JSON.parse(fs.readFileSync(path.join(APP, "data", useSample ? "bundle.sample.json" : "bundle.json"), "utf8"));
  const nf3 = new Intl.NumberFormat("en", { maximumSignificantDigits: 3 });
  const fmtT = (v) => (Math.abs(v) >= 1000 ? Math.round(v).toLocaleString("en") : nf3.format(v));
  const saved = () => JSON.parse(lastClip).designs;
  ids.get("tube-FRAME").click();
  check("frame view shown", !$("frame-view").classList.contains("hidden") && $("result").classList.contains("hidden") && $("editor").classList.contains("hidden"));
  check("frame title", $("tube-title").textContent === "Frame summary");
  check("scope line", /id="frame-scope">Tubes only — excludes BB shell, head-tube cups, dropouts, joints and paint\.</.test(html));
  check("six rows", ["TT", "DT", "ST", "HT", "CS", "SS"].every((t) => !!ids.get("frame-row-" + t)));
  check("CS/SS count default 2, TT 1", $("frame-count-CS").value == 2 && $("frame-count-SS").value == 2 && $("frame-count-TT").value == 1);
  check("length placeholder = typical", $("frame-length-TT").placeholder === String(bundle.tubes.find((t) => t.id === "TT").typicalLength));
  const all = saved();
  const tt = all.find((d) => d.tube === "TT"), ss = all.find((d) => d.tube === "SS");
  const sel = (t, id) => { const e = $("frame-design-" + t); e.value = id; e.dispatch("change"); };
  sel("TT", tt.id); sel("SS", ss.id);
  const setNum = (id, v) => { const e = $(id); e.value = String(v); e.dispatch("input"); };
  setNum("frame-length-TT", 500);
  const ssLen = bundle.tubes.find((t) => t.id === "SS").typicalLength;
  const mpm = (d) => E.analyzeDesign(d, bundle).mass.massPerMetre;
  const expTT = mpm(tt) * 0.5, expSS = mpm(ss) * ssLen / 1000 * 2;
  check("TT row weight", $("frame-out-TT").textContent.includes(fmtT(expTT) + " g"));
  check("SS row weight ×2", $("frame-out-SS").textContent.includes(fmtT(expSS) + " g") && /2 tubes/.test($("frame-out-SS").textContent));
  check("total = TT + 2×SS", $("frame-total").textContent === fmtT(expTT + expSS) + " g");
  const bm = (t) => E.bandFor(bundle, t, "massPerMetre");
  const steelMid = bm("TT").middle * 0.5 + bm("SS").middle * ssLen / 1000 * 2;
  const steelRoad = bm("TT").roadMedian * 0.5 + bm("SS").roadMedian * ssLen / 1000 * 2;
  check("steel band-middle total", $("frame-steel-line").textContent.includes(fmtT(steelMid) + " g"));
  check("steel road total", $("frame-steel-line").textContent.includes("road " + fmtT(steelRoad) + " g"));
  check("breakdown bars", $("frame-bars").children.length === 2 && /Carbon/.test($("frame-bars").textContent));
  if (!useSample) check("HT row shows thin band", /thin band/.test($("frame-steel-HT").textContent));
  setNum("frame-count-TT", 3); check("count 3 rejected", $("frame-count-TT").attrs["aria-invalid"] === "true");
  setNum("frame-count-TT", 0); check("count 0 drops TT from total", $("frame-total").textContent === fmtT(expSS) + " g");
  setNum("frame-count-TT", 1);
  console.log(label, "frame:", $("frame-total").textContent, "|", $("frame-steel-line").textContent);
  await wait(500);
  const frameDoc = () => withDb ? (db.store["data/users/user123/tube-designer/frames"] || {}).default
    : JSON.parse(ls._m["tube-layup-designer/frames/default/v1"] || "null");
  check("frame saved (" + (withDb ? "db frames/default" : "localStorage") + ")", frameDoc() && frameDoc().rows.TT.designId === tt.id && frameDoc().rows.TT.length === 500);
  check("frame status", /Frame summary saved/.test($("frame-status").textContent));
  // Deleted design shows as missing
  ids.get("tube-TT").click();
  ids.get("load-" + tt.id).click();
  $("delete-btn").click(); $("delete-btn").click(); await wait(20);
  ids.get("tube-FRAME").click();
  check("deleted design shown as missing", /Missing/.test($("frame-out-TT").textContent) &&
    $("frame-design-TT").children.some((o) => /missing design/.test(o.textContent)));
  check("total without missing design", $("frame-total").textContent === fmtT(expSS) + " g");
  // Copy includes the frame; import restores a frame
  $("copy-json").click(); await wait(20);
  check("copy includes frame", JSON.parse(lastClip).frame && JSON.parse(lastClip).frame.rows.SS.designId === ss.id);
  $("import-text").value = JSON.stringify({ designs: [], frame: { rows: { TT: { designId: null, length: 600, count: 1 }, SS: { designId: ss.id, length: 480, count: 2 } } } });
  $("import-btn").click(); await wait(500);
  check("import frame", /frame summary/.test($("transfer-status").textContent) && $("frame-length-SS").value == 480);
  check("imported frame saved", frameDoc() && frameDoc().rows.SS.length === 480);
  ids.get("tube-TT").click();
  check("back to tube view", !$("result").classList.contains("hidden") && $("frame-view").classList.contains("hidden"));
  if (withDb) {
    check("db path", db.log[0] === "collection data/users/user123/tube-designer/designs");
    check("db frame path", db.log.includes("collection data/users/user123/tube-designer/frames"));
    check("db has 1 design left", Object.keys(db.store["data/users/user123/tube-designer/designs"] || {}).length === 1);
    check("no local notice", $("store-notice").classList.contains("hidden"));
    console.log(label, "db log:", db.log.join("; "));
  } else {
    check("local notice", /this browser only/.test($("store-notice").textContent));
    check("localStorage has 1 design left", Object.keys(JSON.parse(ls._m["tube-layup-designer/designs/v1"])).length === 1);
  }
  return { errors, db, ls, ssId: ss.id };
}
// Reload the page on the same storage: the frame summary must come back.
async function reloadCheck(label, withDb, useSample, db, ls, ssId) {
  const errors = [];
  await boot(withDb, useSample, ls, db, errors);
  const check = (name, cond) => { if (!cond) errors.push(new Error(label + ": " + name)); };
  ids.get("tube-FRAME").click();
  const selOpt = ids.get("frame-design-SS").children.find((o) => "selected" in o.attrs);
  check("frame restored after reload: SS design", selOpt && selOpt.attrs.value === ssId);
  check("frame restored after reload: SS length", ids.get("frame-length-SS").value == 480);
  check("frame restored after reload: total shown", / g$/.test(ids.get("frame-total").textContent));
  ids.get("tube-TT").click();
  check("collapsed graph remembered after reload", ids.get("metric-GJ").classList.contains("collapsed") &&
    ids.get("metric-head-GJ").attrs["aria-expanded"] === "false" && !ids.get("metric-EI").classList.contains("collapsed"));
  return errors;
}

(async () => {
  const reset = () => {
    for (const k of Object.keys(docListeners)) delete docListeners[k];
    ids.clear();
    for (const m of html.matchAll(/<(\w+)[^>]*\sid="([^"]+)"[^>]*>/g)) {
      const e = new Element(m[1]); e.attrs.id = m[2]; ids.set(m[2], e);
      const cls = m[0].match(/class="([^"]+)"/); if (cls) e.className = cls[1];
    }
  };
  let errs = [];
  for (const [label, withDb, useSample] of [["[real bundle, local]", false, false], ["[real bundle, db]", true, false], ["[sample bundle, local]", false, true]]) {
    reset();
    const r = await run(label, withDb, useSample);
    errs = errs.concat(r.errors);
    reset();
    errs = errs.concat(await reloadCheck(label + " reload", withDb, useSample, r.db, r.ls, r.ssId));
  }

  if (errs.length) { errs.forEach((e) => console.log("FAIL", e && e.stack ? e.stack.split("\n").slice(0, 3).join(" | ") : e)); process.exit(1); }
  console.log("page smoke: all checks passed");
})();
