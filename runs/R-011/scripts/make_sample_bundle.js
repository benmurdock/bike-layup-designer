// Generates app/data/bundle.sample.json — SAMPLE NUMBERS ONLY, for exercising the page
// before run R-010 delivers the real bundle (app/data/bundle.json).
// None of these values is a design input. Schema: docs/app.md ("Bundle schema").
// Usage: node runs/R-011/scripts/make_sample_bundle.js
"use strict";
const fs = require("fs");
const path = require("path");

const out = path.join(__dirname, "..", "..", "..", "app", "data", "bundle.sample.json");
const r = (x, n = 4) => Number(x.toPrecision(n));

// Sample nominal room-temperature ply properties after the best post-cure (invented, plausible).
const base = {
  TW: { E1: 52000, E2: 52000, G12: 3600, nu12: 0.05, t: 0.25, rho: 1.40e-3,
        e1t: 0.0100, e1c: 0.0075, e2t: 0.0100, e2c: 0.0075, g12: 0.0150 },
  UD: { E1: 100000, E2: 7000, G12: 3600, nu12: 0.30, t: 0.32, rho: 1.45e-3,
        e1t: 0.0120, e1c: 0.0080, e2t: 0.0045, e2c: 0.0150, g12: 0.0160 }
};
// Sample knock-downs on matrix-dominated values (E2 of UD, G12, e1c, e2t/e2c of UD, g12).
const matrixFactor = {
  PC80: { RT: 1.00, HOT: 0.75 },
  PC60: { RT: 0.97, HOT: 0.62 },
  PC40: { RT: 0.92, HOT: 0.35 }
};
const caseFactor = { low: { mod: 0.92, str: 0.80 }, nominal: { mod: 1, str: 1 }, high: { mod: 1.05, str: 1.10 } };

const plyProps = {};
for (const mat of Object.keys(base)) {
  plyProps[mat] = {};
  for (const pc of Object.keys(matrixFactor)) {
    plyProps[mat][pc] = {};
    for (const cond of ["RT", "HOT"]) {
      plyProps[mat][pc][cond] = {};
      for (const kase of Object.keys(caseFactor)) {
        const b = base[mat], f = matrixFactor[pc][cond], c = caseFactor[kase];
        const fab = mat === "TW";
        // Fabric: the matrix factor acts on G12, compression and shear only.
        plyProps[mat][pc][cond][kase] = {
          E1: r(b.E1 * c.mod),
          E2: r(b.E2 * c.mod * (fab ? 1 : f)),
          G12: r(b.G12 * c.mod * f),
          nu12: b.nu12, t: b.t, rho: b.rho,
          e1t: r(b.e1t * c.str),
          e1c: r(b.e1c * c.str * (0.5 + 0.5 * f)),
          e2t: r(b.e2t * c.str * (fab ? 1 : f)),
          e2c: r(b.e2c * c.str * (fab ? (0.5 + 0.5 * f) : f)),
          g12: r(b.g12 * c.str * f),
          status: "assumed", confidence: "low",
          source: "SAMPLE: runs/R-011/scripts/make_sample_bundle.js (invented values, not a design input)"
        };
      }
    }
  }
}

// Sample steel tubes. Names are deliberately generic: these are NOT real products.
const bm = (id, tube, category, OD, wall, sy) => ({
  id: "SAMPLE-" + id, name: "Sample " + (category === "road" ? "road" : "MTB") + " " + id.split("-").pop(),
  maker: "sample", tube, category, material: "steel", OD, wall, sy,
  status: "assumed", confidence: "low",
  source: "SAMPLE: runs/R-011/scripts/make_sample_bundle.js (invented, not a real tube)"
});
const benchmarks = [
  bm("TT-R-A", "TT", "road", 28.6, 0.5, 800), bm("TT-R-B", "TT", "road", 28.6, 0.6, 750), bm("TT-R-C", "TT", "road", 31.8, 0.5, 800),
  bm("TT-M-A", "TT", "mtb", 31.8, 0.7, 750), bm("TT-M-B", "TT", "mtb", 31.8, 0.8, 700),
  bm("DT-R-A", "DT", "road", 31.8, 0.6, 800), bm("DT-R-B", "DT", "road", 34.9, 0.5, 800),
  bm("DT-M-A", "DT", "mtb", 34.9, 0.8, 750), bm("DT-M-B", "DT", "mtb", 38.1, 0.7, 750),
  bm("ST-R-A", "ST", "road", 28.6, 0.6, 750), bm("ST-R-B", "ST", "road", 28.6, 0.5, 800),
  bm("ST-M-A", "ST", "mtb", 28.6, 0.8, 700), bm("ST-M-B", "ST", "mtb", 31.8, 0.7, 750),
  bm("HT-R-A", "HT", "road", 36.0, 1.0, 700), bm("HT-R-B", "HT", "road", 34.0, 1.1, 700),
  bm("HT-M-A", "HT", "mtb", 44.0, 1.2, 700), bm("HT-M-B", "HT", "mtb", 44.0, 1.5, 650),
  bm("CS-R-A", "CS", "road", 22.2, 0.7, 750), bm("CS-R-B", "CS", "road", 19.0, 0.8, 750),
  bm("CS-M-A", "CS", "mtb", 22.2, 0.9, 700), bm("CS-M-B", "CS", "mtb", 25.4, 0.8, 700),
  bm("SS-R-A", "SS", "road", 16.0, 0.7, 750), bm("SS-R-B", "SS", "road", 14.0, 0.8, 750),
  bm("SS-M-A", "SS", "mtb", 16.0, 0.9, 700), bm("SS-M-B", "SS", "mtb", 19.0, 0.8, 700)
];

const bundle = {
  schema: "tube-bundle/1",
  sample: true,
  notice: "SAMPLE DATA — invented numbers for testing the page. Not for design.",
  method: "docs/comparison-method.md v1",
  generated: "2026-12-03",
  generator: "runs/R-011/scripts/make_sample_bundle.js",
  defaults: { postcure: "PC80", condition: "RT", case: "low", designFactor: 1.5 },
  tubes: [
    { id: "TT", name: "Top tube", typicalLength: 560 },
    { id: "DT", name: "Down tube", typicalLength: 640 },
    { id: "ST", name: "Seat tube", typicalLength: 520 },
    { id: "HT", name: "Head tube", typicalLength: 150 },
    { id: "CS", name: "Chainstay", typicalLength: 430 },
    { id: "SS", name: "Seatstay", typicalLength: 520 }
  ],
  materials: [
    { id: "TW", name: "Twill fabric", short: "Twill", fabric: true, note: "Woven: fibres at the angle and at angle + 90°. Angle = warp direction." },
    { id: "UD", name: "Unidirectional", short: "UD", fabric: false, note: "All fibres at the ply angle." }
  ],
  postcures: [
    { id: "PC40", label: "40 °C", available: true, tgOnset: 69, note: "Resin softens from about 69 °C (datasheet Tg onset)." },
    { id: "PC60", label: "60 °C", available: true, tgOnset: 90, note: "Resin softens from about 90 °C (datasheet Tg onset)." },
    { id: "PC80", label: "80 °C", available: true, tgOnset: 100, note: "Resin softens from about 100 °C (datasheet Tg onset)." },
    { id: "RTONLY", label: "Room temp only", available: false, reason: "No datasheet basis for a room-temperature-only cure." }
  ],
  postcureNote: "Post-cure sets how hot the resin can get before it softens. A hotter post-cure keeps more strength and stiffness on a hot day.",
  conditions: [
    { id: "RT", label: "Room", note: "Room temperature, dry." },
    { id: "HOT", label: "Hot day", note: "Frame at 60 °C with nominal moisture (R-004 heat model)." }
  ],
  cases: [
    { id: "low", label: "Low", note: "Conservative end of each ply property range (default)." },
    { id: "nominal", label: "Nominal", note: "Best estimate of each ply property." },
    { id: "high", label: "High", note: "Optimistic end of each range. Not for safety decisions." }
  ],
  metals: {
    steel: { E: 210000, G: 81000, rho: 7.85e-3, source: "D-016; docs/comparison-method.md" }
  },
  plyProps,
  benchmarks
};

fs.mkdirSync(path.dirname(out), { recursive: true });
fs.writeFileSync(out, JSON.stringify(bundle, null, 1) + "\n");
console.log("wrote", out, "benchmarks:", benchmarks.length);
