// Node test for app/engine.js (comparison-method v1.1). Run: node app/engine.test.js  (no npm installs)
// 1. Hand-check cases (textbook isotropic tube, yield capacities, CLT identities, v1.1 rules).
// 2. If app/data/test-vectors.json exists (schema compare-test-vectors/1, from the Python
//    reference), every expected value is checked: numbers to 0.1 %, labels and booleans exactly.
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
function eq(name, got, want) { if (got === want) pass++; else { fail++; failures.push(`${name}: got ${JSON.stringify(got)}, want ${JSON.stringify(want)}`); } }
function truthy(name, cond) { if (cond) pass++; else { fail++; failures.push(name); } }
function throws(name, fn) { try { fn(); fail++; failures.push(name + " (did not throw)"); } catch (e) { pass++; } }
const PI = Math.PI;

// ---------- Isotropic ply ----------
const Eiso = 70000, nu = 0.3, Giso = Eiso / (2 * (1 + nu)), eAll = 0.004;
const iso = { E1: Eiso, E2: Eiso, G12: Giso, nu12: nu, t: 0.5, rho: 2.7e-3,
              eps1t: eAll, eps1c: eAll, eps2t: eAll, eps2c: eAll, gamma12: 1 };

for (const ang of [0, 17, 45, -60, 90]) {
  const L = E.laminate([{ material: "I", angle: ang }, { material: "I", angle: ang + 10 }], { I: iso });
  close(`iso Ex @${ang}`, L.Ex, Eiso);
  close(`iso Etheta @${ang}`, L.Etheta, Eiso);
  close(`iso Gxtheta @${ang}`, L.Gxtheta, Giso);
  close(`iso nuxtheta @${ang}`, L.nuxtheta, nu);
}

// Textbook tube: ID 30, 2 plies x 0.5 -> OD 32. Ply-by-ply sum equals E*I, G*J for isotropic.
const twoIso = [{ material: "I", angle: 0 }, { material: "I", angle: 0 }];
{
  const r = E.analyzeCarbon({ mandrelOD: 30, plies: twoIso, props: { I: iso }, designFactor: 1, length: 500, case: "x" });
  const OD = 32, ID = 30, I = PI * (OD ** 4 - ID ** 4) / 64, J = 2 * I, A = PI * (OD ** 2 - ID ** 2) / 4, R = OD / 2;
  close("iso t", r.laminate.t, 1);
  close("iso OD", r.section.OD, OD);
  close("iso Rm", r.section.Rm, 15.5);
  close("iso EI", r.stiffness.EI, Eiso * I);
  close("iso GJ", r.stiffness.GJ, Giso * J);
  close("iso EA", r.stiffness.EA, Eiso * A);
  close("iso mass/m", r.mass.massPerMetre, 1000 * 2.7e-3 * A);
  close("iso tube mass", r.mass.mass, 1000 * 2.7e-3 * A * 0.5);
  close("iso Mstr", r.strength.M, eAll * Eiso * I / R);
  close("iso Tstr", r.strength.T, 1 * Giso * J / R);
  close("iso NstrT", r.strength.Nt, eAll * Eiso * A);
  close("iso NstrC", r.strength.Nc, eAll * Eiso * A);
  // Tie rule: bending tension/compression tie and two identical plies tie -> ply 1, tension, eps1.
  eq("tie: bending ply", r.governing.Mcap.mode === "strength" ? r.governing.Mcap.ply : 1, 1);
  const s = E.analyzeCarbon({ mandrelOD: 30, plies: twoIso, props: { I: Object.assign({}, iso, { eps1c: 1, eps2c: 1, eps2t: 1 }) }, designFactor: 1 });
  eq("tie: strength gov mode", s.governing.Mcap.mode, "strength");
  eq("tie: ply 1", s.governing.Mcap.ply, 1);
  eq("tie: tension side first", s.governing.Mcap.side, "tension");
  eq("tie: failureMode", s.governing.Mcap.failureMode, "eps1-tension");
  // Torsion: the shear allowable of 1 is huge, so torsional buckling governs.
  eq("torsion: torsional buckling governs", r.governing.Tcap.mode, "torsional-buckling");
  eq("torsional label has only mode and case", Object.keys(r.governing.Tcap).sort().join(","), "case,mode");
  // Timoshenko long cylinder: tau_cr = kT * E/(3*sqrt(2)*(1-nu^2)^(3/4)) * (t/Rm)^(3/2); T = tau*t*2*pi*Rm^2
  const tauCr = 0.67 * Eiso / (3 * Math.SQRT2 * Math.pow(1 - nu * nu, 0.75)) * Math.pow(1 / 15.5, 1.5);
  close("iso Tcr (Timoshenko, kT 0.67)", r.buckling.Tcr, tauCr * 1 * 2 * PI * 15.5 * 15.5);
  close("iso D22 = E t^3 / 12(1-nu^2)", r.buckling.byCase.x.D22, Eiso / (12 * (1 - nu * nu)));
  eq("Tcr case", r.buckling.TcrCase, "x");
  const ts = E.analyzeCarbon({ mandrelOD: 30, plies: twoIso, props: { I: Object.assign({}, iso, { gamma12: 0.002 }) }, designFactor: 1 });
  eq("torsion: gamma12 governs when weaker", ts.governing.Tcap.failureMode, "gamma12");
  eq("torsion: positive side first", ts.governing.Tcap.side, "positive");
  eq("axial tension side", r.governing.NcapT.side, "tension");
  eq("angle is a number", typeof r.governing.NcapT.angle, "number");
  // Buckling, contract formulas:
  const t = 1, Rm = 15.5, phi = Math.sqrt(Rm / t) / 16;
  const gB = 1 - 0.731 * (1 - Math.exp(-phi)), gA = 1 - 0.901 * (1 - Math.exp(-phi));
  close("iso epsCrBending", r.buckling.byCase.x.epsCrBending, gB * 0.6 * t / Rm);
  close("iso epsCrAxial", r.buckling.byCase.x.epsCrAxial, gA * 0.6 * t / Rm);
  close("iso Mcr", r.buckling.Mcr, gB * 0.6 * t / Rm * Eiso * I / R);
  close("iso Ncr", r.buckling.Ncr, gA * 0.6 * t / Rm * Eiso * A);
  close("iso Mcap = min", r.capacities.Mcap, Math.min(r.strength.M, r.buckling.Mcr));
  eq("buckling case label", r.buckling.McrCase, "x");
  close("iso NcapC = min", r.capacities.NcapC, Math.min(r.strength.Nc, r.buckling.Ncr));
  close("iso Tcap = min", r.capacities.Tcap, Math.min(r.strength.T, r.buckling.Tcr));
  close("iso NcapT", r.capacities.NcapT, r.strength.Nt);
  truthy("iso balanced", r.laminate.balanced === true);
  truthy("iso symmetric", r.laminate.symmetric === true);
  // Design factor and damage knock-down
  const r2 = E.analyzeCarbon({ mandrelOD: 30, plies: twoIso, props: { I: iso }, designFactor: 2 });
  for (const k of ["Mcap", "Tcap", "NcapC", "NcapT"]) close("DF=2 " + k, r2.capacities[k], r.capacities[k] / 2);
  truthy("tubeMass null without length", r2.mass.mass === null);
  const r3 = E.analyzeCarbon({ mandrelOD: 30, plies: twoIso, props: { I: iso }, designFactor: 1, damageKnockdown: 0.7, case: "x" });
  for (const k of ["M", "T", "Nt", "Nc"]) close("KD=0.7 " + k, r3.strength[k], r.strength[k] * 0.7);
  close("KD does not change buckling", r3.buckling.Mcr, r.buckling.Mcr);
  throws("KD > 1 rejected", () => E.analyzeCarbon({ mandrelOD: 30, plies: twoIso, props: { I: iso }, damageKnockdown: 1.2 }));
  throws("KD = 0 rejected", () => E.analyzeCarbon({ mandrelOD: 30, plies: twoIso, props: { I: iso }, damageKnockdown: 0 }));
}

// Thin wall: buckling governs, labelled local-buckling.
{
  const thin = Object.assign({}, iso, { t: 0.05, eps1c: 0.05, eps1t: 0.05, eps2t: 0.05, eps2c: 0.05 });
  const r = E.analyzeCarbon({ mandrelOD: 60, plies: [{ material: "I", angle: 0 }], props: { I: thin }, designFactor: 1 });
  eq("thin bending mode", r.governing.Mcap.mode, "local-buckling");
  eq("buckling label has only mode and case", Object.keys(r.governing.Mcap).sort().join(","), "case,mode");
  eq("thin compression mode", r.governing.NcapC.mode, "local-buckling");
  close("thin Mcap = Mcr", r.capacities.Mcap, r.buckling.Mcr);
}

// Buckling uses the worst of the supplied cases (v1.1).
{
  const thick = Object.assign({}, iso, { t: 0.6 });
  const thin = Object.assign({}, iso, { t: 0.4 });
  const pl = [{ material: "I", angle: 0 }];
  const bT = E._internal.bucklingFor(E.laminate(pl, { I: thick }), 30);
  const bN = E._internal.bucklingFor(E.laminate(pl, { I: thin }), 30);
  const r = E.analyzeCarbon({ mandrelOD: 30, plies: pl, props: { I: thick }, case: "low", designFactor: 1,
    bucklingProps: [{ case: "low", props: { I: thick } }, { case: "high", props: { I: thin } }] });
  close("worst-case Mcr", r.buckling.Mcr, Math.min(bT.Mcr, bN.Mcr));
  close("worst-case Ncr", r.buckling.Ncr, Math.min(bT.Ncr, bN.Ncr));
  eq("worst case is the thin one", r.buckling.McrCase, "high");
}

// ---------- CLT identities, ply-by-ply stiffness ----------
const ud = { E1: 120000, E2: 8000, G12: 4000, nu12: 0.3, t: 0.2, rho: 1.5e-3,
             eps1t: 0.012, eps1c: 0.008, eps2t: 0.004, eps2c: 0.015, gamma12: 0.016 };
{
  const Q = E._internal.plyQ(ud);
  const q90 = E._internal.qbar(Q, 90);
  close("Qbar(90)11 = Q22", q90[0][0], Q.Q22);
  close("Qbar(90)22 = Q11", q90[1][1], Q.Q11);
  truthy("Qbar(90)16 ~ 0", Math.abs(q90[0][2]) < 1e-6 * Q.Q11);
  const L = E.laminate([{ material: "U", angle: 45 }, { material: "U", angle: -45 }], { U: ud });
  const A11 = (Q.Q11 + Q.Q22 + 2 * Q.Q12 + 4 * Q.Q66) / 4, A12 = (Q.Q11 + Q.Q22 + 2 * Q.Q12 - 4 * Q.Q66) / 4;
  close("±45 Ex", L.Ex, (A11 * A11 - A12 * A12) / A11);
  close("±45 Gxtheta", L.Gxtheta, (Q.Q11 + Q.Q22 - 2 * Q.Q12) / 4);
  close("±45 nuxtheta", L.nuxtheta, A12 / A11);
  truthy("±45 balanced", L.balanced); truthy("UD [45/-45] not symmetric", !L.symmetric);
  const twill = Object.assign({}, ud, { E2: ud.E1 });
  truthy("twill [45/-45] symmetric (same ply)", E.laminate([{ material: "T", angle: 45 }, { material: "T", angle: -45 }], { T: twill }).symmetric);
  truthy("UD [0/90/0] symmetric", E.laminate([{ material: "U", angle: 0 }, { material: "U", angle: 90 }, { material: "U", angle: 0 }], { U: ud }).symmetric);
  const L30 = E.laminate([{ material: "U", angle: 30 }], { U: ud });
  truthy("single +30 unbalanced", !L30.balanced && Math.abs(L30.a[0][2]) > 0);
  const L0 = E.laminate([{ material: "U", angle: 0 }], { U: ud });
  close("UD0 Ex", L0.Ex, ud.E1); close("UD0 Etheta", L0.Etheta, ud.E2);
  close("UD0 G", L0.Gxtheta, ud.G12); close("UD0 nu", L0.nuxtheta, ud.nu12);
  const e = E._internal.toPly([0, 0, 1e-3], 45);
  close("toPly45 e1", e[0], 5e-4); close("toPly45 e2", e[1], -5e-4);
  truthy("toPly45 g12 ~ 0", Math.abs(e[2]) < 1e-15);
  // Ply-by-ply [0/90] on a 20 mm mandrel, by hand from the contract text.
  const plies = [{ material: "U", angle: 0 }, { material: "U", angle: 90 }];
  const Lc = E.laminate(plies, { U: ud });
  const a = Lc.a, et = a[0][1] / a[0][0], gx = a[0][2] / a[0][0];
  const qs = [E._internal.qbar(Q, 0), E._internal.qbar(Q, 90)];
  const rings = [[10, 10.2], [10.2, 10.4]];
  let EI = 0, EA = 0, GJ = 0;
  const sh = [a[0][2] / a[2][2], a[1][2] / a[2][2], 1];
  rings.forEach(([ri, ro], k) => {
    const q = qs[k], Ik = PI * ((2 * ro) ** 4 - (2 * ri) ** 4) / 64, Ak = PI * (ro * ro - ri * ri);
    const Exk = q[0][0] + q[0][1] * et + q[0][2] * gx;
    EI += Exk * Ik; EA += Exk * Ak; GJ += (q[0][2] * sh[0] + q[1][2] * sh[1] + q[2][2] * sh[2]) * 2 * Ik;
  });
  const r = E.analyzeCarbon({ mandrelOD: 20, plies, props: { U: ud }, designFactor: 1 });
  close("ply-by-ply EI [0/90]", r.stiffness.EI, EI);
  close("ply-by-ply EA [0/90]", r.stiffness.EA, EA);
  close("ply-by-ply GJ [0/90]", r.stiffness.GJ, GJ);
  const smeared = Lc.Ex * PI * (20.8 ** 4 - 20 ** 4) / 64;
  truthy("ply-by-ply EI differs from smeared for [0/90]", Math.abs(r.stiffness.EI - smeared) / smeared > 1e-4);
  // Single UD 0 ply axial: tension = eps1t; compression = eps1c (eps2 = +nu*ex < eps2t).
  const u = E.analyzeCarbon({ mandrelOD: 20, plies: [{ material: "U", angle: 0 }], props: { U: ud }, designFactor: 1 });
  close("UD0 NstrT", u.strength.Nt, ud.eps1t * u.stiffness.EA);
  eq("UD0 tension failureMode", u.governing.NcapT.failureMode, "eps1-tension");
  close("UD0 NstrC", u.strength.Nc, ud.eps1c * u.stiffness.EA);
  // Mixed-ply mass
  const m = E.analyzeCarbon({ mandrelOD: 20, plies: [{ material: "U", angle: 0 }, { material: "I", angle: 0 }], props: { U: ud, I: iso }, designFactor: 1 });
  close("mixed-ply mass/m", m.mass.massPerMetre, 1000 * (ud.rho * PI * (10.2 ** 2 - 100) + iso.rho * PI * (10.7 ** 2 - 10.2 ** 2)));
}

// ---------- Metal benchmark ----------
{
  const s = E.analyzeMetal({ id: "X", od: 28.6, wall: 0.6, yield: 800, material: "steel", E: 210000, G: 81000, density: 7.85e-3 });
  const OD = 28.6, ID = 27.4, I = PI * (OD ** 4 - ID ** 4) / 64, A = PI * (OD ** 2 - ID ** 2) / 4, R = OD / 2;
  close("steel EI", s.EI, 210000 * I); close("steel GJ", s.GJ, 81000 * 2 * I); close("steel EA", s.EA, 210000 * A);
  close("steel mass/m", s.massPerMetre, 1000 * 7.85e-3 * A);
  close("steel default density 7.8e-3", E.analyzeMetal({ id: "Z", od: 28.6, wall: 0.6 }).massPerMetre, 1000 * 7.8e-3 * A);
  close("steel My", s.My, 800 * I / R); close("steel Ty", s.Ty, 800 / Math.sqrt(3) * 2 * I / R); close("steel Ny", s.Ny, 800 * A);
  const d = E.analyzeMetal({ id: "Y", od: 28.6, wall: 0.6 });
  close("steel defaults E", d.EI, 210000 * I);
  truthy("no yield -> null capacities", d.My === null && d.Ty === null && d.Ny === null);
  throws("titanium without density throws", () => E.analyzeMetal({ id: "T", od: 30, wall: 1, yield: 700, material: "titanium" }));
  eq("discipline null -> unclassified", E.discipline({ discipline: null }), "unclassified");
  eq("discipline gravel", E.discipline({ discipline: "gravel" }), "gravel");
}

// ---------- Band ----------
{
  const b = E.band([1, 3, 2], [10, 20]);
  close("band road median", b.roadMedian, 2); close("band mtb median", b.mtbMedian, 15);
  close("band middle", b.middle, 8.5); close("band low", b.low, 2); close("band high", b.high, 15);
  truthy("band needs both groups", E.band([], [4]) === null && E.band([3], []) === null);
  truthy("band empty", E.band([], []) === null);
}

// ---------- Band rules (v1.2) on a synthetic list ----------
{
  const L = [
    { id: "a", tubeTypes: ["TT"], disciplines: ["road"], era: "current", EI: 1 },
    { id: "b", tubeTypes: ["TT"], disciplines: ["road"], era: "current", EI: 3 },
    { id: "c", tubeTypes: ["TT", "DT"], disciplines: ["road", "mtb"], era: "current", EI: 10 },
    { id: "d", tubeTypes: ["TT"], disciplines: ["mtb"], era: "historical", EI: 100 },
    { id: "e", tubeTypes: ["TT"], disciplines: ["gravel"], era: "current", EI: 50 },
    { id: "f", tubeTypes: ["TT"], disciplines: ["mtb"], era: "current", EI: null }
  ];
  const b = E.computeBand(L, "TT", "EI");
  eq("band nRoad (both-tagged counts)", b.nRoad, 3); eq("band nMtb (historical, gravel, null excluded)", b.nMtb, 1);
  close("band road median", b.roadMedian, 3); close("band mtb median", b.mtbMedian, 10); close("band middle", b.middle, 6.5);
  eq("DT band unavailable (no road-only... both-tagged gives both)", E.computeBand(L, "DT", "EI").available, true);
  eq("no MTB -> no band", E.computeBand(L.slice(0, 2), "TT", "EI").available, false);
  eq("both-tagged display group", E.discipline(L[2]), "both");
}

// ---------- Validation ----------
throws("no plies", () => E.analyzeCarbon({ mandrelOD: 20, plies: [], props: { U: ud } }));
throws("design factor < 1", () => E.analyzeCarbon({ mandrelOD: 20, plies: [{ material: "U", angle: 0 }], props: { U: ud }, designFactor: 0.9 }));
throws("missing material", () => E.analyzeCarbon({ mandrelOD: 20, plies: [{ material: "Q", angle: 0 }], props: { U: ud } }));
throws("unavailable ply props", () => E.analyzeCarbon({ mandrelOD: 20, plies: [{ material: "U", angle: 0 }], props: { U: { available: false, reason: "x" } } }));

// ---------- Sample bundle smoke test ----------
const sampleP = path.join(__dirname, "data", "bundle.sample.json");
if (fs.existsSync(sampleP)) {
  const b = JSON.parse(fs.readFileSync(sampleP, "utf8"));
  for (const tube of b.tubes) {
    const c = E.compare({ tube: tube.id, mandrelOD: 28, plies: [{ material: "TW", angle: 45 }, { material: "UD", angle: 0 }] }, b);
    truthy("sample " + tube.id + ": 7 metrics with bands and a hot-day result",
      c.metrics.length === 7 && c.metrics.every((m) => m.band && Number.isFinite(m.ratio) && Number.isFinite(m.other)));
  }
  const p40 = E.compare({ tube: "TT", mandrelOD: 28, postcure: "PC40", plies: [{ material: "UD", angle: 0 }] }, b);
  truthy("PC40: room works, hot-day unavailable reported", Number.isFinite(p40.metrics[0].carbon) && p40.other.result === null && !!p40.other.error);
  throws("unavailable post-cure rejected", () => E.compare({ tube: "TT", mandrelOD: 28, postcure: "RT-ONLY", plies: [{ material: "UD", angle: 0 }] }, b));
  const ri = E.analyzeDesign({ tube: "TT", mandrelOD: 28, plies: [{ material: "UD", angle: 0 }] }, b).resolvedInputs;
  truthy("defaults resolved", ri.postcure === "PC80" && ri.condition === "RT" && ri.case === "low" && ri.designFactor === 1.5 && ri.damageKnockdown === 1 && ri.length === 560);
}

// ---------- Real bundle: recompute every band independently ----------
const realP = path.join(__dirname, "data", "bundle.json");
if (fs.existsSync(realP)) {
  const rb = JSON.parse(fs.readFileSync(realP, "utf8"));
  if (rb.bands) {
    let n = 0;
    for (const tube of Object.keys(rb.bands)) for (const k of Object.keys(rb.bands[tube])) {
      const want = rb.bands[tube][k], got = E.computeBand(rb.benchmarks, tube, k, E.metalValue);
      n++;
      eq(`band ${tube}.${k} available`, got.available, want.available);
      eq(`band ${tube}.${k} nRoad`, got.nRoad, want.nRoad);
      eq(`band ${tube}.${k} nMtb`, got.nMtb, want.nMtb);
      if (want.available && got.available) {
        for (const f of ["roadMedian", "mtbMedian", "middle", "low", "high"]) close(`band ${tube}.${k}.${f}`, got[f], want[f], 1e-3);
        eq(`band ${tube}.${k} roadIds`, got.roadIds.slice().sort().join(","), want.roadIds.slice().sort().join(","));
        eq(`band ${tube}.${k} mtbIds`, got.mtbIds.slice().sort().join(","), want.mtbIds.slice().sort().join(","));
      }
    }
    console.log(`bundle bands recomputed independently: ${n}`);
  }
}

// ---------- Test vectors from the Python reference ----------
const vecP = path.join(__dirname, "data", "test-vectors.json");
let vecReport = "test-vectors.json not present: skipped (hand-check cases only)";
if (fs.existsSync(vecP)) {
  const raw = JSON.parse(fs.readFileSync(vecP, "utf8"));
  const vectors = Array.isArray(raw) ? raw : (raw.vectors || raw.cases || []);
  const tol = 1e-3;
  const bundleP = path.join(__dirname, "data", "bundle.json");
  const bundle = fs.existsSync(bundleP) ? JSON.parse(fs.readFileSync(bundleP, "utf8")) : null;
  const norm = (k) => String(k).toLowerCase().replace(/[^a-z0-9.]/g, "");
  function flatten(o, pre, out) {
    if (o !== null && typeof o === "object") {
      const keys = Array.isArray(o) ? o.map((_, i) => String(i)) : Object.keys(o);
      if (!keys.length && pre) out[norm(pre)] = o;
      for (const k of keys) flatten(o[k], pre ? pre + "." + k : k, out);
    } else if (pre) out[norm(pre)] = o;
    return out;
  }
  let nChecked = 0, nOther = 0;
  function check(id, res, expected) {
    const got = flatten(res, "", {});
    const want = flatten(expected || {}, "", {});
    for (const k of Object.keys(want)) {
      nChecked++;
      if (!(k in got)) { fail++; failures.push(`${id}: expected '${k}' is not produced by the JS engine`); continue; }
      const g = got[k], w = want[k];
      if (typeof w === "number") {
        const ok = typeof g === "number" && (w === 0 ? Math.abs(g) < 1e-12 : Math.abs(g - w) / Math.abs(w) <= tol);
        if (ok) pass++; else { fail++; failures.push(`${id}: ${k} got ${g}, want ${w}` + (typeof g === "number" ? ` (rel ${(Math.abs(g - w) / Math.abs(w)).toExponential(2)})` : "")); }
      } else if (w === null) { if (g === null || g === undefined) pass++; else { fail++; failures.push(`${id}: ${k} got ${JSON.stringify(g)}, want null`); } }
      else if (typeof w === "object") { pass++; }   // empty object/array
      else { if (g === w) pass++; else { fail++; failures.push(`${id}: ${k} got ${JSON.stringify(g)}, want ${JSON.stringify(w)}`); } }
    }
  }
  vectors.forEach((v, i) => {
    const id = v.id || "vector " + (i + 1);
    const design = v.design || v.input;
    try {
      if (!design) throw new Error("vector has no design");
      if (design.props) { check(id, E.analyzeCarbon(design), v.expected); return; }
      if (!bundle) throw new Error("needs app/data/bundle.json (not present)");
      // Same path the page uses: compare() gives the selected and the other condition.
      const c = E.compare(design, bundle);
      check(id, c.carbon, v.expected);
      const oc = v.otherCondition;
      if (oc) {
        nOther++;
        eq(`${id} otherCondition.condition`, c.other.condition, oc.condition);
        if (oc.available) {
          if (!c.other.result) { fail++; failures.push(`${id} otherCondition: JS says unavailable (${c.other.error})`); }
          else check(id + " otherCondition", c.other.result, oc.expected);
        } else {
          truthy(`${id} otherCondition unavailable in JS too`, c.other.result === null && !!c.other.error);
        }
      }
    } catch (e) {
      fail++; failures.push(`${id}: engine threw ${e.message}`);
    }
  });
  vecReport = `test-vectors.json (${raw.schema || "no schema"}): ${vectors.length} vectors (${nOther} with otherCondition), ${nChecked} expected values checked at 0.1 %` +
    (bundle ? "" : " — app/data/bundle.json missing");
}

console.log(vecReport);
console.log(`${pass} passed, ${fail} failed`);
if (fail) { failures.forEach((f) => console.log("  FAIL " + f)); process.exit(1); }
