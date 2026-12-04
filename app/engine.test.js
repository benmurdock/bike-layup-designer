// Node test for app/engine.js. Run: node app/engine.test.js   (no npm installs)
// 1. Hand-check cases (textbook isotropic tube, yield capacities, CLT identities).
// 2. If app/data/test-vectors.json exists (written by the Python reference, run R-010),
//    every expected output is checked to 0.1 % (format: docs/app.md, "Test vectors").
"use strict";
const fs = require("fs");
const path = require("path");
const E = require("./engine.js");

let pass = 0, fail = 0;
const failures = [];
function close(name, got, want, rel = 1e-9) {
  const ok = Number.isFinite(got) && Number.isFinite(want)
    ? Math.abs(got - want) <= rel * Math.max(Math.abs(want), 1e-12) + 1e-15
    : got === want;
  if (ok) pass++; else { fail++; failures.push(`${name}: got ${got}, want ${want}`); }
}
function truthy(name, cond) { if (cond) pass++; else { fail++; failures.push(name); } }
function throws(name, fn) { try { fn(); fail++; failures.push(name + " (did not throw)"); } catch (e) { pass++; } }

const PI = Math.PI;

// ---------- Isotropic ply ----------
const Eiso = 70000, nu = 0.3, Giso = Eiso / (2 * (1 + nu)), eAll = 0.004;
const iso = { E1: Eiso, E2: Eiso, G12: Giso, nu12: nu, t: 0.5, rho: 2.7e-3,
              e1t: eAll, e1c: eAll, e2t: eAll, e2c: eAll, g12: 1 };

// Laminate moduli are angle-independent for an isotropic ply.
for (const ang of [0, 17, 45, -60, 90]) {
  const L = E.laminate([{ material: "I", angle: ang }, { material: "I", angle: ang + 10 }], { I: iso });
  close(`iso Ex @${ang}`, L.Ex, Eiso);
  close(`iso Etheta @${ang}`, L.Etheta, Eiso);
  close(`iso Gxtheta @${ang}`, L.Gxtheta, Giso);
  close(`iso nuxtheta @${ang}`, L.nuxtheta, nu);
}

// Textbook tube: ID 30, 2 plies x 0.5 -> OD 32.
{
  const r = E.analyzeCarbon({ mandrelOD: 30, plies: [{ material: "I", angle: 0 }, { material: "I", angle: 0 }],
                              props: { I: iso }, designFactor: 1, length: 500 });
  const OD = 32, ID = 30, I = PI * (OD ** 4 - ID ** 4) / 64, J = 2 * I, A = PI * (OD ** 2 - ID ** 2) / 4;
  close("iso t", r.t, 1);
  close("iso OD", r.OD, OD);
  close("iso EI", r.EI, Eiso * I);
  close("iso GJ", r.GJ, Giso * J);
  close("iso EA", r.EA, Eiso * A);
  close("iso mass/m", r.massPerMetre, 1000 * 2.7e-3 * A);
  close("iso tube mass", r.tubeMass, 1000 * 2.7e-3 * A * 0.5);
  // Bending: eps_x at R reaches eAll first (|eps_theta| = nu*eps_x is smaller).
  close("iso Mstr", r.Mstr, eAll * Eiso * I / (OD / 2));
  close("iso Tstr (fibre strain at 0 deg ply is zero, shear limit 1)", r.Tstr, 1 * Giso * J / (OD / 2));
  close("iso NstrT", r.NstrT, eAll * Eiso * A);
  close("iso NstrC", r.NstrC, eAll * Eiso * A);
  truthy("iso bending mode fibre", /fibre/.test(r.governing.Mcap.mode) || r.governing.Mcap.mode === "local buckling");
  // Buckling, contract formulas:
  const t = 1, Rm = (OD + ID) / 4, phi = Math.sqrt(Rm / t) / 16;
  const gB = 1 - 0.731 * (1 - Math.exp(-phi)), gA = 1 - 0.901 * (1 - Math.exp(-phi));
  close("iso epsCrBend", r.epsCrBend, gB * 0.6 * t / Rm);
  close("iso epsCrAxial", r.epsCrAxial, gA * 0.6 * t / Rm);
  close("iso Mcr", r.Mcr, gB * 0.6 * t / Rm * Eiso * I / (OD / 2));
  close("iso Ncr", r.Ncr, gA * 0.6 * t / Rm * Eiso * A);
  close("iso Mcap = min/DF", r.Mcap, Math.min(r.Mstr, r.Mcr));
  close("iso NcapC = min/DF", r.NcapC, Math.min(r.NstrC, r.Ncr));
  close("iso Tcap", r.Tcap, r.Tstr);
  close("iso NcapT", r.NcapT, r.NstrT);
  // Design factor divides every capacity.
  const r2 = E.analyzeCarbon({ mandrelOD: 30, plies: [{ material: "I", angle: 0 }, { material: "I", angle: 0 }],
                               props: { I: iso }, designFactor: 2 });
  for (const k of ["Mcap", "Tcap", "NcapC", "NcapT"]) close("DF=2 " + k, r2[k], r[k] / 2);
  truthy("tubeMass null without length", r2.tubeMass === null);
}

// Thin wall: buckling governs and is reported as such.
{
  const thin = Object.assign({}, iso, { t: 0.05, e1c: 0.05, e1t: 0.05, e2t: 0.05, e2c: 0.05 });
  const r = E.analyzeCarbon({ mandrelOD: 60, plies: [{ material: "I", angle: 0 }], props: { I: thin }, designFactor: 1 });
  truthy("thin wall bending governed by buckling", r.governing.Mcap.mode === "local buckling");
  truthy("thin wall compression governed by buckling", r.governing.NcapC.mode === "local buckling");
  close("thin Mcap = Mcr", r.Mcap, r.Mcr);
}

// ---------- CLT identities on an orthotropic ply ----------
const ud = { E1: 120000, E2: 8000, G12: 4000, nu12: 0.3, t: 0.2, rho: 1.5e-3,
             e1t: 0.012, e1c: 0.008, e2t: 0.004, e2c: 0.015, g12: 0.016 };
{
  const Q = E._internal.plyQ(ud);
  const q90 = E._internal.qbar(Q, 90);
  close("Qbar(90)11 = Q22", q90[0][0], Q.Q22, 1e-9);
  close("Qbar(90)22 = Q11", q90[1][1], Q.Q11, 1e-9);
  truthy("Qbar(90)16 ~ 0", Math.abs(q90[0][2]) < 1e-6 * Q.Q11);
  // [+45/-45]: closed form
  const L = E.laminate([{ material: "U", angle: 45 }, { material: "U", angle: -45 }], { U: ud });
  const A11 = (Q.Q11 + Q.Q22 + 2 * Q.Q12 + 4 * Q.Q66) / 4, A12 = (Q.Q11 + Q.Q22 + 2 * Q.Q12 - 4 * Q.Q66) / 4;
  const A66 = (Q.Q11 + Q.Q22 - 2 * Q.Q12) / 4;
  close("±45 Ex", L.Ex, (A11 * A11 - A12 * A12) / A11);
  close("±45 Gxtheta", L.Gxtheta, A66);
  close("±45 nuxtheta", L.nuxtheta, A12 / A11);
  // 0 deg UD alone: Ex = E1, Etheta = E2, G = G12, nu = nu12
  const L0 = E.laminate([{ material: "U", angle: 0 }], { U: ud });
  close("UD0 Ex", L0.Ex, ud.E1); close("UD0 Etheta", L0.Etheta, ud.E2);
  close("UD0 G", L0.Gxtheta, ud.G12); close("UD0 nu", L0.nuxtheta, ud.nu12);
  // Strain transform: pure shear gamma at 45 deg -> eps1 = gamma/2, eps2 = -gamma/2, gamma12 = 0
  const e = E._internal.toPly([0, 0, 1e-3], 45);
  close("toPly45 e1", e[0], 5e-4); close("toPly45 e2", e[1], -5e-4);
  truthy("toPly45 g12 ~ 0", Math.abs(e[2]) < 1e-15);
  // Single UD 0 ply, axial tension: e1 = ex, e2 = -nu ex -> fibre tension at ex = e1t
  // unless transverse compression nu*ex = e2c first (0.3*0.012 < 0.015).
  const r = E.analyzeCarbon({ mandrelOD: 20, plies: [{ material: "U", angle: 0 }], props: { U: ud }, designFactor: 1 });
  close("UD0 NstrT", r.NstrT, ud.e1t * r.EA);
  truthy("UD0 tension mode", r.governing.NcapT.mode === "fibre tension");
  // Axial compression: e1 = -ex -> e1c (0.008); e2 = +nu ex = 0.0024 < e2t -> fibre compression
  close("UD0 NstrC", r.NstrC, ud.e1c * r.EA);
  // Unbalanced single +30 ply: strain shape from a*{1,0,0}
  const L30 = E.laminate([{ material: "U", angle: 30 }], { U: ud });
  truthy("unbalanced a16 non-zero", Math.abs(L30.a[0][2]) > 0);
  // Mass with different plies sums annuli.
  const r3 = E.analyzeCarbon({ mandrelOD: 20, plies: [{ material: "U", angle: 0 }, { material: "I", angle: 0 }],
                               props: { U: ud, I: iso }, designFactor: 1 });
  const m3 = 1000 * (ud.rho * PI * (10.2 ** 2 - 10 ** 2) + iso.rho * PI * (10.7 ** 2 - 10.2 ** 2));
  close("mixed-ply mass/m", r3.massPerMetre, m3);
}

// ---------- Metal benchmark ----------
{
  const s = E.analyzeMetal({ id: "X", OD: 28.6, wall: 0.6, sy: 800, material: "steel" });
  const OD = 28.6, ID = 27.4, I = PI * (OD ** 4 - ID ** 4) / 64, A = PI * (OD ** 2 - ID ** 2) / 4, R = OD / 2;
  close("steel EI", s.EI, 210000 * I);
  close("steel GJ", s.GJ, 81000 * 2 * I);
  close("steel EA", s.EA, 210000 * A);
  close("steel mass/m", s.massPerMetre, 1000 * 7.85e-3 * A);
  close("steel My", s.My, 800 * I / R);
  close("steel Ty", s.Ty, 800 / Math.sqrt(3) * 2 * I / R);
  close("steel Ny", s.Ny, 800 * A);
  throws("titanium without density throws", () => E.analyzeMetal({ id: "T", OD: 30, wall: 1, sy: 700, material: "titanium" }));
  const ti = E.analyzeMetal({ id: "T", OD: 30, wall: 1, sy: 700, material: "titanium", rho: 4.48e-3 });
  close("Ti EI", ti.EI, 115000 * PI * (30 ** 4 - 28 ** 4) / 64);
}

// ---------- Band ----------
{
  const b = E.band([1, 3, 2], [10, 20]);
  close("band road median", b.roadMedian, 2); close("band mtb median", b.mtbMedian, 15);
  close("band middle", b.middle, 8.5); close("band low", b.low, 2); close("band high", b.high, 15);
  const b2 = E.band([], [4]); close("band one-sided", b2.middle, 4);
  truthy("band empty", E.band([], []) === null);
}

// ---------- Input validation ----------
throws("no plies", () => E.analyzeCarbon({ mandrelOD: 20, plies: [], props: { U: ud } }));
throws("design factor < 1", () => E.analyzeCarbon({ mandrelOD: 20, plies: [{ material: "U", angle: 0 }], props: { U: ud }, designFactor: 0.9 }));
throws("missing material", () => E.analyzeCarbon({ mandrelOD: 20, plies: [{ material: "Q", angle: 0 }], props: { U: ud } }));

// ---------- Sample bundle smoke test ----------
const sampleP = path.join(__dirname, "data", "bundle.sample.json");
if (fs.existsSync(sampleP)) {
  const b = JSON.parse(fs.readFileSync(sampleP, "utf8"));
  for (const tube of b.tubes) {
    const c = E.compare({ tube: tube.id, mandrelOD: 28, plies: [{ material: "TW", angle: 45 }, { material: "UD", angle: 0 }] }, b);
    truthy("sample compare " + tube.id + " has 7 metrics with bands",
      c.metrics.length === 7 && c.metrics.every(m => m.band && Number.isFinite(m.ratio)));
  }
  throws("unavailable post-cure rejected", () => E.compare({ tube: "TT", mandrelOD: 28, postcure: "RTONLY",
    plies: [{ material: "UD", angle: 0 }] }, b));
}

// ---------- Test vectors from the Python reference ----------
const vecP = path.join(__dirname, "data", "test-vectors.json");
let vecReport = "test-vectors.json not present: skipped (hand-check cases only)";
if (fs.existsSync(vecP)) {
  const raw = JSON.parse(fs.readFileSync(vecP, "utf8"));
  const vectors = Array.isArray(raw) ? raw : (raw.vectors || raw.cases || []);
  const tol = 0.001;
  let bundle = null;
  const loadBundle = () => {
    if (bundle) return bundle;
    for (const f of ["bundle.json", "bundle.sample.json"]) {
      const p = path.join(__dirname, "data", f);
      if (fs.existsSync(p)) return (bundle = JSON.parse(fs.readFileSync(p, "utf8")));
    }
    throw new Error("vector needs a bundle but none found");
  };
  // Key normalisation so that e.g. "Ncap,c", "ncap_c", "NcapC" all match.
  const norm = k => String(k).toLowerCase().replace(/[^a-z0-9.]/g, "");
  function flatten(o, pre, out) {
    for (const k of Object.keys(o || {})) {
      const v = o[k], key = pre ? pre + "." + k : k;
      if (v && typeof v === "object" && !Array.isArray(v)) flatten(v, key, out);
      else out[norm(key)] = v;
    }
    return out;
  }
  let nChecked = 0;
  vectors.forEach((v, i) => {
    const id = v.id || "vector " + (i + 1);
    let res;
    try {
      const kind = v.kind || (v.input && v.input.tube ? "compare" : (v.input && v.input.wall !== undefined ? "metal" : "carbon"));
      if (kind === "metal") res = E.analyzeMetal(Object.assign({ id }, v.input));
      else if (kind === "compare") {
        const c = E.compare(v.input, v.bundle && typeof v.bundle === "object" ? v.bundle : loadBundle());
        res = Object.assign({}, c.carbon);
        c.metrics.forEach(m => { res["ratio_" + m.key] = m.ratio; if (m.band) { res["bandMiddle_" + m.key] = m.band.middle; } });
      } else res = E.analyzeCarbon(v.input);
    } catch (e) { fail++; failures.push(`${id}: engine threw ${e.message}`); return; }
    const got = flatten(res, "", {});
    const want = flatten(v.expected || {}, "", {});
    for (const k of Object.keys(want)) {
      nChecked++;
      if (!(k in got)) { fail++; failures.push(`${id}: output '${k}' not produced by the JS engine`); continue; }
      const g = got[k], w = want[k];
      if (typeof w === "number") {
        const ok = Number.isFinite(g) && (w === 0 ? Math.abs(g) < 1e-12 : Math.abs(g - w) / Math.abs(w) <= tol);
        if (ok) pass++; else { fail++; failures.push(`${id}: ${k} got ${g}, want ${w} (rel ${(Math.abs(g - w) / Math.abs(w)).toExponential(2)})`); }
      } else if (w === null) { if (g === null || g === undefined) pass++; else { fail++; failures.push(`${id}: ${k} got ${g}, want null`); } }
      else { if (String(g) === String(w)) pass++; else { fail++; failures.push(`${id}: ${k} got '${g}', want '${w}'`); } }
    }
  });
  vecReport = `test-vectors.json: ${vectors.length} vectors, ${nChecked} expected values checked at ${tol * 100} %`;
}

console.log(vecReport);
console.log(`${pass} passed, ${fail} failed`);
if (fail) { failures.forEach(f => console.log("  FAIL " + f)); process.exit(1); }
