/*
 * Tube comparison engine (JavaScript), written from docs/comparison-method.md (v1) only.
 * Independent of the Python reference in calcs/compare/ (run R-010); the two are
 * cross-checked with app/data/test-vectors.json (see app/engine.test.js).
 *
 * Units (internal): N, mm, MPa, N*mm, g. EI, GJ in N*mm^2; EA in N; mass per metre in g/m.
 * Strains are dimensionless (not microstrain).
 *
 * Usable in the browser (window.LayupEngine) and in Node (module.exports). No dependencies.
 */
(function (root, factory) {
  var api = factory();
  if (typeof module === "object" && module && module.exports) module.exports = api;
  if (root) root.LayupEngine = api;
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";

  var METHOD_VERSION = "comparison-method v1";
  var PI = Math.PI;

  function num(x, name) {
    var v = (x === null || x === undefined || x === "") ? NaN : Number(x);
    if (!isFinite(v)) throw new Error("Input " + name + " is not a finite number");
    return v;
  }

  // ---------- Ply properties ----------
  // Accepts the documented field names (docs/app.md) plus a few obvious aliases.
  function pick(o, names) {
    for (var i = 0; i < names.length; i++) {
      if (o[names[i]] !== undefined && o[names[i]] !== null) return o[names[i]];
    }
    return undefined;
  }
  function normProps(p, label) {
    if (!p) throw new Error("No ply property data for " + label);
    var out = {
      E1: pick(p, ["E1"]), E2: pick(p, ["E2"]), G12: pick(p, ["G12"]),
      nu12: pick(p, ["nu12", "v12", "nu"]), t: pick(p, ["t", "tply", "t_ply", "thickness"]),
      rho: pick(p, ["rho", "density"]),
      e1t: pick(p, ["e1t", "eps1t"]), e1c: pick(p, ["e1c", "eps1c"]),
      e2t: pick(p, ["e2t", "eps2t"]), e2c: pick(p, ["e2c", "eps2c"]),
      g12: pick(p, ["g12", "gamma12", "gam12"])
    };
    Object.keys(out).forEach(function (k) {
      out[k] = num(out[k], label + "." + k);
      if (!(out[k] > 0)) throw new Error("Ply property " + label + "." + k + " must be > 0");
    });
    return out;
  }

  // ---------- Small 3x3 helpers ----------
  function inv3(m) {
    var a = m[0][0], b = m[0][1], c = m[0][2],
        d = m[1][0], e = m[1][1], f = m[1][2],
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
  function mulVec(m, v) {
    return [
      m[0][0] * v[0] + m[0][1] * v[1] + m[0][2] * v[2],
      m[1][0] * v[0] + m[1][1] * v[1] + m[1][2] * v[2],
      m[2][0] * v[0] + m[2][1] * v[1] + m[2][2] * v[2]
    ];
  }

  // ---------- Classical laminate theory (membrane) ----------
  function plyQ(p) {
    var nu21 = p.nu12 * p.E2 / p.E1;
    var den = 1 - p.nu12 * nu21;
    return { Q11: p.E1 / den, Q22: p.E2 / den, Q12: p.nu12 * p.E2 / den, Q66: p.G12 };
  }
  // Standard transformation, theta (deg) from tube axis x toward hoop theta.
  function qbar(Q, angleDeg) {
    var th = angleDeg * PI / 180, m = Math.cos(th), n = Math.sin(th);
    var m2 = m * m, n2 = n * n, m4 = m2 * m2, n4 = n2 * n2, mn2 = m2 * n2;
    var Q11 = Q.Q11, Q22 = Q.Q22, Q12 = Q.Q12, Q66 = Q.Q66;
    return [
      [Q11 * m4 + 2 * (Q12 + 2 * Q66) * mn2 + Q22 * n4,
       (Q11 + Q22 - 4 * Q66) * mn2 + Q12 * (m4 + n4),
       (Q11 - Q12 - 2 * Q66) * m2 * m * n + (Q12 - Q22 + 2 * Q66) * m * n2 * n],
      [0,
       Q11 * n4 + 2 * (Q12 + 2 * Q66) * mn2 + Q22 * m4,
       (Q11 - Q12 - 2 * Q66) * m * n2 * n + (Q12 - Q22 + 2 * Q66) * m2 * m * n],
      [0, 0, (Q11 + Q22 - 2 * Q12 - 2 * Q66) * mn2 + Q66 * (m4 + n4)]
    ];
  }
  function symmetrize(q) {
    q[1][0] = q[0][1]; q[2][0] = q[0][2]; q[2][1] = q[1][2];
    return q;
  }

  /**
   * laminate(plies, propsByMaterial)
   *  plies: [{material, angle}] inside -> outside
   *  propsByMaterial: {TW: {...}, UD: {...}} resolved ply properties
   */
  function laminate(plies, propsByMaterial) {
    if (!Array.isArray(plies) || plies.length === 0) throw new Error("The layup has no plies");
    var A = [[0, 0, 0], [0, 0, 0], [0, 0, 0]], t = 0;
    var resolved = plies.map(function (ply, k) {
      var mat = String(ply.material);
      var p = normProps(propsByMaterial[mat], mat);
      var ang = num(ply.angle, "ply " + (k + 1) + " angle");
      var Qb = symmetrize(qbar(plyQ(p), ang));
      for (var i = 0; i < 3; i++) for (var j = 0; j < 3; j++) A[i][j] += Qb[i][j] * p.t;
      t += p.t;
      return { index: k + 1, material: mat, angle: ang, props: p };
    });
    var a = inv3(A);
    return {
      A: A, a: a, t: t, plies: resolved,
      Ex: 1 / (t * a[0][0]),
      Etheta: 1 / (t * a[1][1]),
      Gxtheta: 1 / (t * a[2][2]),
      nuxtheta: -a[0][1] / a[0][0]
    };
  }

  // ---------- Section ----------
  function section(ID, OD) {
    var I = PI * (Math.pow(OD, 4) - Math.pow(ID, 4)) / 64;
    return { ID: ID, OD: OD, R: OD / 2, Rm: (OD + ID) / 4, I: I, J: 2 * I,
             area: PI * (OD * OD - ID * ID) / 4 };
  }

  // ---------- Strength (first-ply failure, max strain) ----------
  // Global -> ply strain transform (engineering shear strain).
  function toPly(eps, angleDeg) {
    var th = angleDeg * PI / 180, m = Math.cos(th), n = Math.sin(th);
    var ex = eps[0], et = eps[1], g = eps[2];
    return [
      m * m * ex + n * n * et + m * n * g,
      n * n * ex + m * m * et - m * n * g,
      -2 * m * n * ex + 2 * m * n * et + (m * m - n * n) * g
    ];
  }
  var MODE = {
    e1t: "fibre tension", e1c: "fibre compression",
    e2t: "transverse tension", e2c: "transverse compression",
    g12: "in-plane shear", buckling: "local buckling"
  };
  // Failure index of one ply for a strain state; returns {fi, mode}.
  function plyFI(p, e) {
    var c = [];
    c.push(e[0] >= 0 ? { fi: e[0] / p.e1t, key: "e1t" } : { fi: -e[0] / p.e1c, key: "e1c" });
    c.push(e[1] >= 0 ? { fi: e[1] / p.e2t, key: "e2t" } : { fi: -e[1] / p.e2c, key: "e2c" });
    c.push({ fi: Math.abs(e[2]) / p.g12, key: "g12" });
    var best = c[0];
    for (var i = 1; i < 3; i++) if (c[i].fi > best.fi) best = c[i];
    return best;
  }
  /**
   * For a unit-load strain state (one sign), return worst ply.
   * unitStrain: global {ex, et, gxt} produced by load = 1 (N*mm or N).
   */
  function worstPly(lam, unitStrain) {
    var worst = { fi: -1 };
    lam.plies.forEach(function (ply) {
      var r = plyFI(ply.props, toPly(unitStrain, ply.angle));
      if (r.fi > worst.fi) worst = { fi: r.fi, key: r.key, ply: ply.index, material: ply.material, angle: ply.angle };
    });
    return worst;
  }
  // Strength capacity for a direction vector of unit strain, checking the given signs.
  function strengthCapacity(lam, unitStrain, signs, signNames) {
    var best = null;
    signs.forEach(function (s, i) {
      var w = worstPly(lam, unitStrain.map(function (v) { return v * s; }));
      if (!(w.fi > 0)) return;
      var cap = 1 / w.fi;
      if (!best || cap < best.capacity) {
        best = { capacity: cap, ply: w.ply, material: w.material, angle: w.angle,
                 mode: MODE[w.key], side: signNames[i] };
      }
    });
    if (!best) best = { capacity: Infinity, ply: null, mode: "no strain", side: null };
    return best;
  }

  // ---------- Local buckling (simplified orthotropic, per contract) ----------
  function bucklingStrain(lam, sec, coeff) {
    var phi = Math.sqrt(sec.Rm / lam.t) / 16;
    var gk = 1 - coeff * (1 - Math.exp(-phi));
    return { gamma: gk, phi: phi,
             eps: gk * 0.6 * (lam.t / sec.Rm) * Math.sqrt(lam.Etheta / lam.Ex) };
  }

  /**
   * analyzeCarbon(input)
   *  input: {mandrelOD, plies, props: {TW:{..},UD:{..}}, designFactor=1.5, length (mm, optional)}
   */
  function analyzeCarbon(input) {
    var DF = input.designFactor === undefined ? 1.5 : num(input.designFactor, "designFactor");
    if (!(DF >= 1)) throw new Error("Design factor must be at least 1");
    var ID = num(input.mandrelOD, "mandrelOD");
    if (!(ID > 0)) throw new Error("Mandrel diameter must be > 0");
    var lam = laminate(input.plies, input.props || {});
    var OD = ID + 2 * lam.t;
    var sec = section(ID, OD);
    var EI = lam.Ex * sec.I, GJ = lam.Gxtheta * sec.J, EA = lam.Ex * sec.area;

    // Mass per metre: ply-by-ply annuli, inside -> outside.
    var ri = ID / 2, gPerMm = 0;
    lam.plies.forEach(function (ply) {
      gPerMm += ply.props.rho * PI * (Math.pow(ri + ply.props.t, 2) - ri * ri);
      ri += ply.props.t;
    });
    var massPerMetre = 1000 * gPerMm;
    var length = input.length === undefined || input.length === null ? null : num(input.length, "length");

    var a = lam.a;
    // Unit strain states (load = 1). Shape from a*{N}, scaled to the governing strain.
    var axialShape = [1, a[0][1] / a[0][0], a[0][2] / a[0][0]];         // = a*{1,0,0}/a11
    var shearShape = [a[0][2] / a[2][2], a[1][2] / a[2][2], 1];         // = a*{0,0,1}/a66
    var exPerM = sec.R / EI;          // bending: outer-fibre axial strain per N*mm
    var gPerT = sec.R / GJ;           // torsion: shear strain at R per N*mm
    var exPerN = 1 / EA;              // axial: strain per N

    var bend = strengthCapacity(lam, axialShape.map(function (v) { return v * exPerM; }),
      [1, -1], ["tension side", "compression side"]);
    var tors = strengthCapacity(lam, shearShape.map(function (v) { return v * gPerT; }),
      [1, -1], ["positive torque", "negative torque"]);
    var axT = strengthCapacity(lam, axialShape.map(function (v) { return v * exPerN; }), [1], ["tension"]);
    var axC = strengthCapacity(lam, axialShape.map(function (v) { return v * exPerN; }), [-1], ["compression"]);

    var bB = bucklingStrain(lam, sec, 0.731);
    var bA = bucklingStrain(lam, sec, 0.901);
    var Mcr = bB.eps * EI / sec.R;
    var Ncr = bA.eps * EA;

    function govern(str, cr) {
      if (cr !== undefined && cr < str.capacity) {
        return { value: cr, ply: null, material: null, angle: null, mode: MODE.buckling, side: "compression side" };
      }
      return { value: str.capacity, ply: str.ply, material: str.material, angle: str.angle, mode: str.mode, side: str.side };
    }
    var gM = govern(bend, Mcr), gT = govern(tors), gNc = govern(axC, Ncr), gNt = govern(axT);

    return {
      method: METHOD_VERSION,
      t: lam.t, ID: ID, OD: OD, R: sec.R, Rm: sec.Rm,
      Ex: lam.Ex, Etheta: lam.Etheta, Gxtheta: lam.Gxtheta, nuxtheta: lam.nuxtheta,
      I: sec.I, J: sec.J, area: sec.area,
      EI: EI, GJ: GJ, EA: EA,
      massPerMetre: massPerMetre,
      length: length,
      tubeMass: length === null ? null : massPerMetre * length / 1000,
      designFactor: DF,
      // Unfactored strength (first-ply failure) and buckling values
      Mstr: bend.capacity, Tstr: tors.capacity, NstrT: axT.capacity, NstrC: axC.capacity,
      epsCrBend: bB.eps, epsCrAxial: bA.eps, gammaBend: bB.gamma, gammaAxial: bA.gamma,
      Mcr: Mcr, Ncr: Ncr,
      // Reported capacities (min of strength and buckling) / design factor
      Mcap: gM.value / DF, Tcap: gT.value / DF, NcapC: gNc.value / DF, NcapT: gNt.value / DF,
      governing: { Mcap: gM, Tcap: gT, NcapC: gNc, NcapT: gNt }
    };
  }

  // ---------- Steel / titanium benchmark ----------
  var METAL_DEFAULTS = {
    steel: { E: 210000, G: 81000, rho: 7.85e-3 },      // D-016 target moduli; contract density
    titanium: { E: 115000, G: 45000, rho: null }        // D-016; density must come from the record
  };
  function analyzeMetal(rec, metals) {
    var OD = num(rec.OD, "benchmark " + rec.id + " OD");
    var wall = num(rec.wall, "benchmark " + rec.id + " wall");
    var ID = OD - 2 * wall;
    if (!(ID > 0) || !(wall > 0)) throw new Error("Benchmark " + rec.id + " has an impossible OD/wall");
    var matId = rec.material || "steel";
    var base = (metals && metals[matId]) || METAL_DEFAULTS[matId] || {};
    var E = num(rec.E !== undefined ? rec.E : base.E, rec.id + " E");
    var G = num(rec.G !== undefined ? rec.G : base.G, rec.id + " G");
    var rho = num(rec.rho !== undefined ? rec.rho : base.rho, rec.id + " density");
    var sy = num(rec.sy !== undefined ? rec.sy : rec.yield, rec.id + " yield strength");
    var sec = section(ID, OD);
    return {
      id: rec.id, OD: OD, ID: ID, t: wall,
      EI: E * sec.I, GJ: G * sec.J, EA: E * sec.area,
      massPerMetre: 1000 * rho * sec.area,
      My: sy * sec.I / sec.R,
      Ty: (sy / Math.sqrt(3)) * sec.J / sec.R,
      Ny: sy * sec.area,
      // Names shared with the carbon result, for the comparison scales:
      Mcap: sy * sec.I / sec.R,
      Tcap: (sy / Math.sqrt(3)) * sec.J / sec.R,
      NcapC: sy * sec.area
    };
  }

  // ---------- Band (road vs MTB) ----------
  function median(xs) {
    var s = xs.slice().sort(function (p, q) { return p - q; });
    var n = s.length;
    if (!n) return null;
    return n % 2 ? s[(n - 1) / 2] : (s[n / 2 - 1] + s[n / 2]) / 2;
  }
  // Band = between the road median and the MTB median; middle = their arithmetic mean.
  // (Contract says "middle of the road-MTB band" without defining it: see docs/app.md.)
  function band(roadVals, mtbVals) {
    var r = median(roadVals), m = median(mtbVals);
    if (r === null && m === null) return null;
    if (r === null) r = m;
    if (m === null) m = r;
    return { low: Math.min(r, m), high: Math.max(r, m), middle: (r + m) / 2, roadMedian: r, mtbMedian: m };
  }

  // ---------- Bundle helpers ----------
  function resolveProps(bundle, postcure, condition, kase) {
    var out = {};
    var pp = bundle.plyProps || {};
    Object.keys(pp).forEach(function (mat) {
      var node = pp[mat] && pp[mat][postcure] && pp[mat][postcure][condition] && pp[mat][postcure][condition][kase];
      if (node) out[mat] = node;
    });
    return out;
  }

  var METRICS = [
    { key: "EI", label: "Bending stiffness", sym: "EI", unit: "N·m²", scale: 1e-6, kind: "stiffness" },
    { key: "GJ", label: "Torsional stiffness", sym: "GJ", unit: "N·m²", scale: 1e-6, kind: "stiffness" },
    { key: "EA", label: "Axial stiffness", sym: "EA", unit: "MN", scale: 1e-6, kind: "stiffness" },
    { key: "massPerMetre", label: "Weight per metre", sym: "m", unit: "g/m", scale: 1, kind: "mass" },
    { key: "Mcap", label: "Bending strength", sym: "M", unit: "N·m", scale: 1e-3, kind: "strength" },
    { key: "Tcap", label: "Torsion strength", sym: "T", unit: "N·m", scale: 1e-3, kind: "strength" },
    { key: "NcapC", label: "Compression strength", sym: "N", unit: "kN", scale: 1e-3, kind: "strength" }
  ];

  /**
   * compare(design, bundle)
   *  design: {tube, mandrelOD, plies, postcure, condition, case, designFactor, length}
   */
  function compare(design, bundle) {
    var d = bundle.defaults || {};
    var postcure = design.postcure || d.postcure || "PC80";
    var condition = design.condition || d.condition || "RT";
    var kase = design.case || d.case || "low";
    var pc = (bundle.postcures || []).filter(function (p) { return p.id === postcure; })[0];
    if (pc && pc.available === false) {
      throw new Error("Post-cure " + (pc.label || postcure) + " is unavailable: " + (pc.reason || "no data"));
    }
    var tubeDef = (bundle.tubes || []).filter(function (t) { return t.id === design.tube; })[0] || {};
    var length = design.length !== undefined && design.length !== null && design.length !== ""
      ? design.length : tubeDef.typicalLength;
    var props = resolveProps(bundle, postcure, condition, kase);
    design.plies.forEach(function (p) {
      if (!props[p.material]) {
        throw new Error("No property data for " + p.material + " / " + postcure + " / " + condition + " / " + kase);
      }
    });
    var carbon = analyzeCarbon({
      mandrelOD: design.mandrelOD, plies: design.plies, props: props,
      designFactor: design.designFactor === undefined ? (d.designFactor || 1.5) : design.designFactor,
      length: length === undefined ? null : length
    });
    var bms = (bundle.benchmarks || []).filter(function (b) { return b.tube === design.tube; });
    var steel = bms.map(function (b) {
      var r = analyzeMetal(b, bundle.metals);
      r.name = b.name; r.category = b.category; r.record = b;
      return r;
    });
    var metrics = METRICS.map(function (m) {
      var road = steel.filter(function (s) { return s.category === "road"; }).map(function (s) { return s[m.key]; });
      var mtb = steel.filter(function (s) { return s.category === "mtb"; }).map(function (s) { return s[m.key]; });
      var b = band(road, mtb);
      return {
        key: m.key, label: m.label, sym: m.sym, unit: m.unit, scale: m.scale, kind: m.kind,
        carbon: carbon[m.key], band: b,
        ratio: b && b.middle ? carbon[m.key] / b.middle : null,
        governing: carbon.governing[m.key] || null
      };
    });
    return { carbon: carbon, steel: steel, metrics: metrics,
             used: { postcure: postcure, condition: condition, case: kase, props: props } };
  }

  return {
    METHOD_VERSION: METHOD_VERSION,
    METRICS: METRICS,
    laminate: laminate,
    section: section,
    analyzeCarbon: analyzeCarbon,
    analyzeMetal: analyzeMetal,
    band: band,
    median: median,
    resolveProps: resolveProps,
    compare: compare,
    _internal: { plyQ: plyQ, qbar: qbar, toPly: toPly, plyFI: plyFI, inv3: inv3 }
  };
});
