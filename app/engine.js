/*
 * Tube comparison engine (JavaScript), written from docs/comparison-method.md (v1.2, D-024, D-025)
 * and the conventions/schemas in docs/compare-engine.md. Independent of the Python reference
 * in calcs/compare/ (run R-010); the two are cross-checked with app/data/test-vectors.json.
 *
 * Units (internal): N, mm, MPa, N*mm, g. EI, GJ in N*mm^2; EA in N; mass per metre in g/m.
 * Strains are dimensionless (mm/mm).
 *
 * Usable in the browser (window.LayupEngine) and in Node (module.exports). No dependencies.
 */
(function (root, factory) {
  var api = factory();
  if (typeof module === "object" && module && module.exports) module.exports = api;
  if (root) root.LayupEngine = api;
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";

  var METHOD_VERSION = "comparison-method v1.2";
  var PI = Math.PI;
  var TIE = 1e-9;
  var CASES = ["low", "nominal", "high"];

  function num(x, name) {
    var v = (x === null || x === undefined || x === "") ? NaN : Number(x);
    if (!isFinite(v)) throw new Error("Input " + name + " is not a finite number");
    return v;
  }
  function fin(v) { return isFinite(v) ? v : null; }
  function pick(o, names) {
    for (var i = 0; i < names.length; i++) {
      if (o[names[i]] !== undefined && o[names[i]] !== null) return o[names[i]];
    }
    return undefined;
  }

  // ---------- Ply properties (compare-bundle/1 names, with a few aliases) ----------
  function normProps(p, label) {
    if (!p) throw new Error("No ply property data for " + label);
    if (p.available === false) throw new Error(label + " is unavailable: " + (p.reason || "no data"));
    var out = {
      E1: pick(p, ["E1"]), E2: pick(p, ["E2"]), G12: pick(p, ["G12"]),
      nu12: pick(p, ["nu12", "v12"]), t: pick(p, ["t", "tply"]), rho: pick(p, ["rho", "density"]),
      e1t: pick(p, ["eps1t", "e1t"]), e1c: pick(p, ["eps1c", "e1c"]),
      e2t: pick(p, ["eps2t", "e2t"]), e2c: pick(p, ["eps2c", "e2c"]),
      g12: pick(p, ["gamma12", "g12"])
    };
    Object.keys(out).forEach(function (k) {
      out[k] = num(out[k], label + "." + k);
      if (!(out[k] > 0)) throw new Error("Ply property " + label + "." + k + " must be > 0");
    });
    return out;
  }

  // ---------- 3x3 helpers ----------
  function inv3(m) {
    var a = m[0][0], b = m[0][1], c = m[0][2], d = m[1][0], e = m[1][1], f = m[1][2],
        g = m[2][0], h = m[2][1], i = m[2][2];
    var A = e * i - f * h, B = -(d * i - f * g), C = d * h - e * g;
    var det = a * A + b * B + c * C;
    if (!(Math.abs(det) > 0)) throw new Error("Laminate A matrix is singular");
    return [
      [A / det, -(b * i - c * h) / det, (b * f - c * e) / det],
      [B / det, (a * i - c * g) / det, -(a * f - c * d) / det],
      [C / det, -(a * h - b * g) / det, (a * e - b * d) / det]
    ];
  }

  // ---------- CLT (membrane) ----------
  function plyQ(p) {
    var nu21 = p.nu12 * p.E2 / p.E1, den = 1 - p.nu12 * nu21;
    return { Q11: p.E1 / den, Q22: p.E2 / den, Q12: p.nu12 * p.E2 / den, Q66: p.G12 };
  }
  // Qbar = T_eps^T Q T_eps; theta from tube axis x toward hoop.
  function qbar(Q, angleDeg) {
    var th = angleDeg * PI / 180, m = Math.cos(th), n = Math.sin(th);
    var m2 = m * m, n2 = n * n, m4 = m2 * m2, n4 = n2 * n2, mn2 = m2 * n2;
    var Q11 = Q.Q11, Q22 = Q.Q22, Q12 = Q.Q12, Q66 = Q.Q66;
    var q11 = Q11 * m4 + 2 * (Q12 + 2 * Q66) * mn2 + Q22 * n4;
    var q22 = Q11 * n4 + 2 * (Q12 + 2 * Q66) * mn2 + Q22 * m4;
    var q12 = (Q11 + Q22 - 4 * Q66) * mn2 + Q12 * (m4 + n4);
    var q66 = (Q11 + Q22 - 2 * Q12 - 2 * Q66) * mn2 + Q66 * (m4 + n4);
    var q16 = (Q11 - Q12 - 2 * Q66) * m2 * m * n + (Q12 - Q22 + 2 * Q66) * m * n2 * n;
    var q26 = (Q11 - Q12 - 2 * Q66) * m * n2 * n + (Q12 - Q22 + 2 * Q66) * m2 * m * n;
    return [[q11, q12, q16], [q12, q22, q26], [q16, q26, q66]];
  }

  /** laminate(plies, propsByMaterial): plies inside -> outside, props resolved per material. */
  function laminate(plies, propsByMaterial) {
    if (!Array.isArray(plies) || plies.length === 0) throw new Error("The layup has no plies");
    var A = [[0, 0, 0], [0, 0, 0], [0, 0, 0]], t = 0;
    var resolved = plies.map(function (ply, k) {
      var mat = String(ply.material);
      var p = normProps(propsByMaterial[mat], mat);
      var ang = num(ply.angle, "ply " + (k + 1) + " angle");
      var Qb = qbar(plyQ(p), ang);
      for (var i = 0; i < 3; i++) for (var j = 0; j < 3; j++) A[i][j] += Qb[i][j] * p.t;
      t += p.t;
      return { index: k + 1, material: mat, angle: ang, props: p, Qbar: Qb };
    });
    var a = inv3(A);
    // Wall bending stiffness (v1.2): flat laminate about its own mid-plane, z = -t/2 (inside) .. +t/2.
    var D = [[0, 0, 0], [0, 0, 0], [0, 0, 0]], zb = -t / 2;
    resolved.forEach(function (ply) {
      var zt = zb + ply.props.t, f = (zt * zt * zt - zb * zb * zb) / 3;
      for (var i = 0; i < 3; i++) for (var j = 0; j < 3; j++) D[i][j] += ply.Qbar[i][j] * f;
      zb = zt;
    });
    // Balanced: no in-plane extension-shear coupling (A16 = A26 = 0 to 1e-9 of A11+A22).
    var scale = Math.abs(A[0][0]) + Math.abs(A[1][1]);
    var balanced = Math.abs(A[0][2]) <= TIE * scale && Math.abs(A[1][2]) <= TIE * scale;
    // Symmetric: each ply and its mirror about the mid-plane have the same thickness and the same Qbar
    // (to 1e-9). Compared mechanically, not by label: a twill at +45 and at -45 is the same ply.
    var symmetric = true, qs = Math.abs(A[0][0]) + Math.abs(A[1][1]) + 1e-300;
    for (var k = 0; k < plies.length && symmetric; k++) {
      var p1 = resolved[k], p2 = resolved[plies.length - 1 - k];
      if (Math.abs(p1.props.t - p2.props.t) > TIE * Math.max(p1.props.t, p2.props.t)) { symmetric = false; break; }
      var qmax = 0;
      for (var i = 0; i < 3; i++) for (var j = 0; j < 3; j++) qmax = Math.max(qmax, Math.abs(p1.Qbar[i][j]), Math.abs(p2.Qbar[i][j]));
      for (i = 0; i < 3 && symmetric; i++) for (j = 0; j < 3; j++) {
        if (Math.abs(p1.Qbar[i][j] - p2.Qbar[i][j]) > TIE * qmax) { symmetric = false; break; }
      }
    }
    return {
      A: A, a: a, D: D, t: t, plies: resolved, balanced: balanced, symmetric: symmetric,
      Ex: 1 / (t * a[0][0]), Etheta: 1 / (t * a[1][1]), Gxtheta: 1 / (t * a[2][2]),
      nuxtheta: -a[0][1] / a[0][0]
    };
  }
  // Unit strain shapes (compare-engine.md convention 2).
  function shapes(lam) {
    var a = lam.a;
    return {
      axial: [1, a[0][1] / a[0][0], a[0][2] / a[0][0]],   // a*{1,0,0}/a11
      shear: [a[0][2] / a[2][2], a[1][2] / a[2][2], 1]     // a*{0,0,1}/a66
    };
  }

  // ---------- Section and ply-by-ply stiffness (v1.1) ----------
  function ringI(ri, ro) { return PI * (Math.pow(2 * ro, 4) - Math.pow(2 * ri, 4)) / 64; }
  function section(ID, OD) {
    var I = PI * (Math.pow(OD, 4) - Math.pow(ID, 4)) / 64;
    return { ID: ID, OD: OD, R: OD / 2, Rm: (OD + ID) / 4, I: I, J: 2 * I, area: PI * (OD * OD - ID * ID) / 4 };
  }
  function tubeStiffness(lam, ID) {
    var sh = shapes(lam), ax = sh.axial, s = sh.shear;
    var ri = ID / 2, EI = 0, EA = 0, GJ = 0, mass = 0;
    lam.plies.forEach(function (ply) {
      var q = ply.Qbar, ro = ri + ply.props.t;
      var Ik = ringI(ri, ro), Ak = PI * (ro * ro - ri * ri);
      var Exk = q[0][0] + q[0][1] * ax[1] + q[0][2] * ax[2];
      var Gk = q[0][2] * s[0] + q[1][2] * s[1] + q[2][2] * s[2];
      EI += Exk * Ik; EA += Exk * Ak; GJ += Gk * 2 * Ik;
      mass += ply.props.rho * Ak;
      ri = ro;
    });
    return { EI: EI, EA: EA, GJ: GJ, massPerMetre: 1000 * mass };
  }

  // ---------- Strength (first-ply failure, max strain) ----------
  function toPly(eps, angleDeg) {
    var th = angleDeg * PI / 180, c = Math.cos(th), s = Math.sin(th);
    var ex = eps[0], et = eps[1], g = eps[2];
    return [
      c * c * ex + s * s * et + s * c * g,
      s * s * ex + c * c * et - s * c * g,
      -2 * s * c * ex + 2 * s * c * et + (c * c - s * s) * g
    ];
  }
  function compFI(e, allowT, allowC) {
    if (e > 0) return { fi: e / allowT, dir: "tension" };
    if (e < 0) return { fi: -e / allowC, dir: "compression" };
    return { fi: 0, dir: "tension" };
  }
  /**
   * Capacity for one load type. unit: global strain per unit load (+ direction).
   * sides: [{sign, name}] in tie-break order. kd: damage knock-down on allowables.
   */
  function strengthCapacity(lam, unit, sides, kd) {
    var cands = [];
    sides.forEach(function (sd, si) {
      var eps = unit.map(function (v) { return v * sd.sign; });
      lam.plies.forEach(function (ply) {
        var p = ply.props, e = toPly(eps, ply.angle);
        var c1 = compFI(e[0], p.e1t * kd, p.e1c * kd);
        var c2 = compFI(e[1], p.e2t * kd, p.e2c * kd);
        var c3 = Math.abs(e[2]) / (p.g12 * kd);
        [
          { fi: c1.fi, fm: "eps1-" + c1.dir, comp: 0 },
          { fi: c2.fi, fm: "eps2-" + c2.dir, comp: 1 },
          { fi: c3, fm: "gamma12", comp: 2 }
        ].forEach(function (c) {
          cands.push({ fi: c.fi, failureMode: c.fm, comp: c.comp, ply: ply.index, material: ply.material,
                       angle: ply.angle, side: sd.name, sideOrder: si });
        });
      });
    });
    var max = 0;
    cands.forEach(function (c) { if (c.fi > max) max = c.fi; });
    if (!(max > 0)) return { capacity: Infinity, gov: null };
    var tied = cands.filter(function (c) { return c.fi >= max * (1 - TIE); });
    tied.sort(function (x, y) { return (x.ply - y.ply) || (x.sideOrder - y.sideOrder) || (x.comp - y.comp); });
    var w = tied[0];
    return { capacity: 1 / max, gov: { mode: "strength", failureMode: w.failureMode, ply: w.ply,
                                        material: w.material, angle: w.angle, side: w.side } };
  }

  // ---------- Local buckling ----------
  function bucklingFor(lam, ID) {
    var OD = ID + 2 * lam.t, sec = section(ID, OD), st = tubeStiffness(lam, ID);
    var phi = Math.sqrt(sec.Rm / lam.t) / 16;
    var base = 0.6 * (lam.t / sec.Rm) * Math.sqrt(lam.Etheta / lam.Ex);
    var epsB = (1 - 0.731 * (1 - Math.exp(-phi))) * base;
    var epsA = (1 - 0.901 * (1 - Math.exp(-phi))) * base;
    // Torsional buckling, long cylinder (v1.2, D-025), kT = 0.67.
    var D22 = lam.D[1][1];
    var NxtCr = 0.67 * Math.pow(12, 0.75) / (3 * Math.SQRT2) * Math.pow(D22, 0.75) *
                Math.pow(1 / lam.a[0][0], 0.25) / Math.pow(sec.Rm, 1.5);
    return { epsCrAxial: epsA, epsCrBending: epsB, Mcr: epsB * st.EI / sec.R, Ncr: epsA * st.EA,
             D22: D22, Tcr: NxtCr * 2 * PI * sec.Rm * sec.Rm };
  }

  /**
   * analyzeCarbon(input)
   *  input: {mandrelOD, plies, props: {TW:{..},UD:{..}} (selected case),
   *          bucklingProps: [{case, props}] (all cases for buckling; default [{case: input.case, props}]),
   *          designFactor=1.5, damageKnockdown=1, length (mm or null), case (label only)}
   */
  function analyzeCarbon(input) {
    var DF = input.designFactor === undefined || input.designFactor === null ? 1.5 : num(input.designFactor, "designFactor");
    if (!(DF >= 1)) throw new Error("Design factor must be at least 1");
    var KD = input.damageKnockdown === undefined || input.damageKnockdown === null ? 1 : num(input.damageKnockdown, "damageKnockdown");
    if (!(KD > 0 && KD <= 1)) throw new Error("Damage knock-down must be greater than 0 and at most 1");
    var ID = num(input.mandrelOD, "mandrelOD");
    if (!(ID > 0)) throw new Error("Mandrel diameter must be > 0");
    var lam = laminate(input.plies, input.props || {});
    var OD = ID + 2 * lam.t, sec = section(ID, OD), st = tubeStiffness(lam, ID);
    var length = input.length === undefined || input.length === null ? null : num(input.length, "length");
    var sh = shapes(lam);
    var scaleV = function (v, k) { return v.map(function (x) { return x * k; }); };

    var bend = strengthCapacity(lam, scaleV(sh.axial, sec.R / st.EI),
      [{ sign: 1, name: "tension" }, { sign: -1, name: "compression" }], KD);
    var tors = strengthCapacity(lam, scaleV(sh.shear, sec.R / st.GJ),
      [{ sign: 1, name: "positive" }, { sign: -1, name: "negative" }], KD);
    var axT = strengthCapacity(lam, scaleV(sh.axial, 1 / st.EA), [{ sign: 1, name: "tension" }], KD);
    var axC = strengthCapacity(lam, scaleV(sh.axial, 1 / st.EA), [{ sign: -1, name: "compression" }], KD);

    // Buckling: worst of the supplied property cases (v1.1).
    var bsets = input.bucklingProps && input.bucklingProps.length ? input.bucklingProps
      : [{ case: input.case || null, props: input.props }];
    // Envelope: minimum over cases; on a tie the earlier case (low, nominal, high) wins.
    var bM = null, bN = null, bT = null, byCase = {};
    bsets.forEach(function (bs) {
      var b = bucklingFor(laminate(input.plies, bs.props), ID);
      if (bs.case !== null && bs.case !== undefined) byCase[bs.case] = b;
      if (!bM || b.Mcr < bM.Mcr) bM = { Mcr: b.Mcr, case: bs.case };
      if (!bN || b.Ncr < bN.Ncr) bN = { Ncr: b.Ncr, case: bs.case };
      if (!bT || b.Tcr < bT.Tcr) bT = { Tcr: b.Tcr, case: bs.case };
    });

    function govern(str, cr, crCase, mode) {
      // Strength wins a tie with buckling.
      if (cr !== undefined && cr < str.capacity * (1 - TIE)) {
        return { value: cr, gov: { mode: mode, case: crCase } };
      }
      return { value: str.capacity, gov: str.gov };
    }
    var gM = govern(bend, bM.Mcr, bM.case, "local-buckling"), gT = govern(tors, bT.Tcr, bT.case, "torsional-buckling"),
        gNc = govern(axC, bN.Ncr, bN.case, "local-buckling"), gNt = govern(axT);

    return {
      method: METHOD_VERSION,
      resolvedInputs: { mandrelOD: ID, case: input.case || null, designFactor: DF, damageKnockdown: KD, length: length },
      laminate: { t: lam.t, Ex: lam.Ex, Etheta: lam.Etheta, Gxtheta: lam.Gxtheta, nuxtheta: lam.nuxtheta,
                  balanced: lam.balanced, symmetric: lam.symmetric },
      section: { ID: ID, OD: OD, R: sec.R, Rm: sec.Rm },
      stiffness: { EI: st.EI, GJ: st.GJ, EA: st.EA },
      mass: { massPerMetre: st.massPerMetre, length: length, mass: length === null ? null : st.massPerMetre * length / 1000 },
      // Selected case, knock-down applied, unfactored. Infinite (no strain) is reported as null.
      strength: { M: fin(bend.capacity), T: fin(tors.capacity), Nc: fin(axC.capacity), Nt: fin(axT.capacity) },
      buckling: { Mcr: bM.Mcr, McrCase: bM.case, Ncr: bN.Ncr, NcrCase: bN.case, Tcr: bT.Tcr, TcrCase: bT.case, byCase: byCase },
      capacities: { Mcap: fin(gM.value / DF), Tcap: fin(gT.value / DF), NcapC: fin(gNc.value / DF), NcapT: fin(gNt.value / DF) },
      governing: { Mcap: gM.gov, Tcap: gT.gov, NcapC: gNc.gov, NcapT: gNt.gov }
    };
  }

  // ---------- Steel benchmark ----------
  var METAL_DEFAULTS = {
    steel: { E: 210000, G: 81000, rho: 7.8e-3 },    // D-016; MAT-STEEL-4130-DENSITY-LIT (contract v1.1)
    titanium: { E: 115000, G: 45000, rho: null }    // D-016; density must come from the record
  };
  function analyzeMetal(rec) {
    var id = rec.id || "benchmark";
    var shape0 = rec.section ? String(rec.section).toLowerCase() : "round";
    if (shape0 !== "round") return bundleSteelValues(rec);
    var OD = num(pick(rec, ["od", "OD"]), id + " OD");
    var wall = num(rec.wall, id + " wall");
    var ID = OD - 2 * wall;
    if (!(ID > 0) || !(wall > 0)) throw new Error("Benchmark " + id + " has an impossible OD/wall");
    var base = METAL_DEFAULTS[String(rec.material || "steel").toLowerCase()] || METAL_DEFAULTS.steel;
    var E = num(pick(rec, ["E"]) !== undefined ? rec.E : base.E, id + " E");
    var G = num(pick(rec, ["G"]) !== undefined ? rec.G : base.G, id + " G");
    var rho = num(pick(rec, ["density", "rho"]) !== undefined ? pick(rec, ["density", "rho"]) : base.rho, id + " density");
    var syRaw = pick(rec, ["yield", "sy"]);
    var sy = syRaw === undefined ? null : num(syRaw, id + " yield");
    var yieldEstimated = !!rec.yieldEstimated;
    if (sy === null && pick(rec, ["uts", "UTS"]) !== undefined) {    // v1.2: 0.95 x UTS when no yield
      sy = 0.95 * num(pick(rec, ["uts", "UTS"]), id + " UTS"); yieldEstimated = true;
    }
    var sec = section(ID, OD);
    return {
      section: "round", fromBundle: false, yieldEstimated: yieldEstimated,
      id: id, OD: OD, ID: ID, t: wall,
      EI: E * sec.I, GJ: G * sec.J, EA: E * sec.area, massPerMetre: 1000 * rho * sec.area,
      My: sy === null ? null : sy * sec.I / sec.R,
      Ty: sy === null ? null : (sy / Math.sqrt(3)) * sec.J / sec.R,
      Ny: sy === null ? null : sy * sec.area
    };
  }

  /**
   * Steel values for display (v1.2): the bundle's values are authoritative (compare-engine.md).
   * Each value comes from the record; only a missing value on a round tube is computed here.
   */
  var STEEL_KEYS = ["EI", "EIlateral", "GJ", "EA", "massPerMetre", "My", "Ty", "Ny"];
  function bundleSteelValues(rec) {
    var shape = rec.section ? String(rec.section).toLowerCase() : "round";
    var dims = rec.dims || null;
    var out = { id: rec.id, section: shape, dims: dims, OD: pick(rec, ["od", "OD"]) === undefined ? null : Number(pick(rec, ["od", "OD"])),
                t: rec.wall === undefined || rec.wall === null ? (dims ? dims.wall : null) : Number(rec.wall),
                yieldEstimated: !!rec.yieldEstimated, computed: [] };
    var calc = null;
    STEEL_KEYS.forEach(function (k) {
      var v = rec[k];
      if (v !== null && v !== undefined && isFinite(v)) { out[k] = Number(v); return; }
      out[k] = null;
      if (shape === "round" && k !== "EIlateral" && !(k in rec && v === null && /^[MTN]y$/.test(k))) {
        // Absent from the record (e.g. the sample bundle): compute it for a round tube.
        try { calc = calc || analyzeMetal(rec); out[k] = calc[k]; if (out[k] !== null) out.computed.push(k); } catch (e) { /* leave null */ }
      }
    });
    if (shape === "round" && out.EIlateral === null) out.EIlateral = out.EI;
    return out;
  }

  // ---------- Band (road vs MTB) ----------
  function median(xs) {
    var s = xs.slice().sort(function (p, q) { return p - q; }), n = s.length;
    if (!n) return null;
    return n % 2 ? s[(n - 1) / 2] : (s[n / 2 - 1] + s[n / 2]) / 2;
  }
  // Band: road median to MTB median; middle = their mean (the contract does not define it; docs/app.md).
  // No band unless both groups have at least one tube (a one-sided "band" would mislead).
  function band(roadVals, mtbVals) {
    var r = median(roadVals), m = median(mtbVals);
    if (r === null || m === null) return null;
    return { low: Math.min(r, m), high: Math.max(r, m), middle: (r + m) / 2, roadMedian: r, mtbMedian: m };
  }

  // ---------- Benchmarks: tube types, disciplines, era (compare-bundle/1.2) ----------
  function tubeTypesOf(b) { return Array.isArray(b.tubeTypes) && b.tubeTypes.length ? b.tubeTypes : [b.tube]; }
  function disciplinesOf(b) {
    if (Array.isArray(b.disciplines)) return b.disciplines.map(function (d) { return String(d).toLowerCase(); });
    var d = b.discipline === undefined ? b.category : b.discipline;
    return d === null || d === undefined ? [] : [String(d).toLowerCase()];
  }
  function eraOf(b) { return b.era ? String(b.era).toLowerCase() : "current"; }
  // Display group: road, mtb, both (road and MTB), gravel, unclassified.
  function discipline(b) {
    var ds = disciplinesOf(b), r = ds.indexOf("road") >= 0, m = ds.indexOf("mtb") >= 0;
    if (r && m) return "both";
    if (r) return "road";
    if (m) return "mtb";
    if (ds.indexOf("gravel") >= 0) return "gravel";
    return "unclassified";
  }
  /**
   * computeBand(benchmarks, tube, steelKey, valueOf): v1.2 band rules — era current, tube type listed,
   * metric present; both-tagged tubes count in both; no band unless both disciplines have a tube.
   */
  function computeBand(benchmarks, tube, steelKey, valueOf) {
    var road = [], mtb = [], roadIds = [], mtbIds = [];
    benchmarks.forEach(function (b) {
      if (eraOf(b) !== "current" || tubeTypesOf(b).indexOf(tube) < 0) return;
      var v = valueOf ? valueOf(b, steelKey) : b[steelKey];
      if (v === null || v === undefined || !isFinite(v)) return;
      var ds = disciplinesOf(b);
      if (ds.indexOf("road") >= 0) { road.push(v); roadIds.push(b.id); }
      if (ds.indexOf("mtb") >= 0) { mtb.push(v); mtbIds.push(b.id); }
    });
    var bd = band(road, mtb);
    if (!bd) return { available: false, nRoad: road.length, nMtb: mtb.length, reason: "needs at least one current road and one current MTB tube" };
    return { available: true, roadMedian: bd.roadMedian, mtbMedian: bd.mtbMedian, middle: bd.middle, low: bd.low, high: bd.high,
             nRoad: road.length, nMtb: mtb.length, roadIds: roadIds, mtbIds: mtbIds };
  }
  // Band for display/ratios: the bundle's bands[tube][steelKey] (schema 1.2), else computed from benchmarks.
  function metalValue(b, k) { return bundleSteelValues(b)[k]; }
  function bandFor(bundle, tube, steelKey) {
    var bb = bundle.bands && bundle.bands[tube] && bundle.bands[tube][steelKey];
    if (bb) return bb;
    return computeBand(bundle.benchmarks || [], tube, steelKey, metalValue);
  }

  // ---------- Bundle (compare-bundle/1) ----------
  function caseIds(bundle) {
    var c = bundle.cases;
    if (!Array.isArray(c) || !c.length) return CASES.slice();
    return c.map(function (x) { return typeof x === "string" ? x : x.id; });
  }
  // plyProps[pc][condition][case][material]
  function propsNode(bundle, pc, cond, kase) {
    var pp = bundle.plyProps || {};
    return pp[pc] && pp[pc][cond] && pp[pc][cond][kase] || null;
  }
  function resolveProps(bundle, pc, cond, kase, materials) {
    var node = propsNode(bundle, pc, cond, kase);
    var label = pc + " / " + cond + " / " + kase;
    if (!node) throw new Error("No ply properties for " + label);
    if (node.available === false) throw new Error(label + " is unavailable: " + (node.reason || "no data"));
    var out = {};
    materials.forEach(function (m) {
      var p = node[m];
      if (!p) throw new Error("No " + m + " properties for " + label);
      if (p.available === false) throw new Error(m + " at " + label + " is unavailable: " + (p.reason || "no data"));
      out[m] = p;
    });
    return out;
  }
  function uniqueMaterials(plies) {
    var seen = {};
    return (plies || []).map(function (p) { return String(p.material); }).filter(function (m) {
      if (seen[m]) return false; seen[m] = true; return true;
    });
  }
  function resolveInputs(design, bundle) {
    var d = bundle.defaults || {};
    var tube = (bundle.tubes || []).filter(function (t) { return t.id === design.tube; })[0] || {};
    var dflt = function (v, dv) { return v === undefined || v === null || v === "" ? dv : v; };
    return {
      tube: design.tube,
      mandrelOD: design.mandrelOD,
      postcure: dflt(design.postcure, d.postcure || "PC80"),
      condition: dflt(design.condition, d.condition || "RT"),
      case: dflt(design.case, d.case || "low"),
      designFactor: dflt(design.designFactor, d.designFactor === undefined ? 1.5 : d.designFactor),
      damageKnockdown: dflt(design.damageKnockdown, d.damageKnockdown === undefined ? 1 : d.damageKnockdown),
      length: dflt(design.length, tube.typicalLength === undefined ? null : tube.typicalLength)
    };
  }
  /** Carbon result for one design against the bundle (no steel). */
  function analyzeDesign(design, bundle) {
    var ri = resolveInputs(design, bundle);
    var pc = (bundle.postcures || []).filter(function (p) { return p.id === ri.postcure; })[0];
    if (pc && pc.available === false) {
      throw new Error("Post-cure " + (pc.label || ri.postcure) + " is unavailable: " + (pc.reason || "no data"));
    }
    if (pc && ri.condition === "HOT" && pc.hotAvailable === false) {
      throw new Error("Hot day is unavailable after " + (pc.label || ri.postcure) + " post-cure" + (pc.note ? ": " + pc.note : ""));
    }
    var mats = uniqueMaterials(design.plies);
    var props = resolveProps(bundle, ri.postcure, ri.condition, ri.case, mats);
    var bsets = [];
    caseIds(bundle).forEach(function (c) {
      try { bsets.push({ case: c, props: resolveProps(bundle, ri.postcure, ri.condition, c, mats) }); }
      catch (e) { /* case unavailable: not used for buckling */ }
    });
    var r = analyzeCarbon({ mandrelOD: ri.mandrelOD, plies: design.plies, props: props, bucklingProps: bsets,
      case: ri.case, designFactor: ri.designFactor, damageKnockdown: ri.damageKnockdown, length: ri.length });
    r.resolvedInputs = ri;
    r.propsUsed = props;
    // bandRatios (v1.2): carbon / bundle band middle; null where no band.
    r.bandRatios = {};
    METRICS.forEach(function (m) {
      var bd = bandFor(bundle, design.tube, m.steel), v = metricValue(r, m);
      r.bandRatios[m.key] = bd && bd.available !== false && bd.middle && v !== null ? v / bd.middle : null;
    });
    return r;
  }

  var METRICS = [
    { key: "EI", path: ["stiffness", "EI"], steel: "EI", label: "Bending stiffness", sym: "EI", unit: "N·m²", scale: 1e-6, kind: "stiffness" },
    { key: "GJ", path: ["stiffness", "GJ"], steel: "GJ", label: "Torsional stiffness", sym: "GJ", unit: "N·m²", scale: 1e-6, kind: "stiffness" },
    { key: "EA", path: ["stiffness", "EA"], steel: "EA", label: "Axial stiffness", sym: "EA", unit: "MN", scale: 1e-6, kind: "stiffness" },
    { key: "massPerMetre", path: ["mass", "massPerMetre"], steel: "massPerMetre", label: "Weight per metre", sym: "m", unit: "g/m", scale: 1, kind: "mass" },
    { key: "Mcap", path: ["capacities", "Mcap"], steel: "My", label: "Bending strength", sym: "M", unit: "N·m", scale: 1e-3, kind: "strength" },
    { key: "Tcap", path: ["capacities", "Tcap"], steel: "Ty", label: "Torsion strength", sym: "T", unit: "N·m", scale: 1e-3, kind: "strength" },
    { key: "NcapC", path: ["capacities", "NcapC"], steel: "Ny", label: "Compression strength", sym: "N", unit: "kN", scale: 1e-3, kind: "strength" }
  ];
  function metricValue(result, m) { return result ? result[m.path[0]][m.path[1]] : null; }

  /**
   * compare(design, bundle): selected condition, the other condition, steel benchmarks and metrics.
   * The other condition's result is always computed (v1.1); if unavailable, other.error says why.
   */
  function compare(design, bundle) {
    var carbon = analyzeDesign(design, bundle);
    var otherCond = carbon.resolvedInputs.condition === "HOT" ? "RT" : "HOT";
    var other = { condition: otherCond, result: null, error: null };
    try { other.result = analyzeDesign(Object.assign({}, design, { condition: otherCond }), bundle); }
    catch (e) { other.error = e.message || String(e); }
    var steel = (bundle.benchmarks || []).filter(function (b) { return tubeTypesOf(b).indexOf(design.tube) >= 0; }).map(function (b) {
      var r = bundleSteelValues(b);
      r.discipline = discipline(b); r.era = eraOf(b); r.record = b;
      return r;
    });
    var metrics = METRICS.map(function (m) {
      var bd = bandFor(bundle, design.tube, m.steel);
      var b = bd && bd.available !== false ? bd : null;
      var cv = metricValue(carbon, m), ov = other.result ? metricValue(other.result, m) : null;
      return {
        key: m.key, label: m.label, sym: m.sym, unit: m.unit, scale: m.scale, kind: m.kind, steelKey: m.steel,
        carbon: cv, other: ov, band: b, bandInfo: bd || null,
        ratio: carbon.bandRatios[m.key],
        otherRatio: other.result ? other.result.bandRatios[m.key] : null,
        governing: carbon.governing[m.key] || null,
        otherGoverning: other.result ? other.result.governing[m.key] || null : null
      };
    });
    return { carbon: carbon, other: other, steel: steel, metrics: metrics };
  }

  return {
    METHOD_VERSION: METHOD_VERSION, METRICS: METRICS, CASES: CASES,
    laminate: laminate, section: section, tubeStiffness: tubeStiffness,
    analyzeCarbon: analyzeCarbon, analyzeDesign: analyzeDesign, analyzeMetal: analyzeMetal, bundleSteelValues: bundleSteelValues,
    resolveInputs: resolveInputs, resolveProps: resolveProps, metricValue: metricValue, discipline: discipline,
    disciplinesOf: disciplinesOf, tubeTypesOf: tubeTypesOf, eraOf: eraOf, computeBand: computeBand, bandFor: bandFor, metalValue: metalValue,
    band: band, median: median, compare: compare,
    _internal: { plyQ: plyQ, qbar: qbar, toPly: toPly, inv3: inv3, shapes: shapes, bucklingFor: bucklingFor }
  };
});
