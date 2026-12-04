// Generates app/data/bundle.sample.json — SAMPLE NUMBERS ONLY, for exercising the page
// before run R-010's real bundle (app/data/bundle.json) is copied in.
// None of these values is a design input. Schema: compare-bundle/1 (docs/compare-engine.md).
// Usage: node runs/R-011/scripts/make_sample_bundle.js
"use strict";
const fs = require("fs");
const path = require("path");

const out = path.join(__dirname, "..", "..", "..", "app", "data", "bundle.sample.json");
const r = (x, n = 4) => Number(x.toPrecision(n));
const SAMPLE_PROV = { status: "assumed", confidence: "low", ids: [],
  source: "SAMPLE: runs/R-011/scripts/make_sample_bundle.js (invented values, not a design input)" };

// Invented nominal room-temperature ply properties after the best post-cure.
const base = {
  TW: { E1: 52000, E2: 52000, G12: 3600, nu12: 0.05, t: 0.25, rho: 1.40e-3,
        eps1t: 0.0100, eps1c: 0.0075, eps2t: 0.0100, eps2c: 0.0075, gamma12: 0.0150 },
  UD: { E1: 100000, E2: 7000, G12: 3600, nu12: 0.30, t: 0.32, rho: 1.45e-3,
        eps1t: 0.0120, eps1c: 0.0080, eps2t: 0.0045, eps2c: 0.0150, gamma12: 0.0160 }
};
// Invented knock-downs on matrix-dominated values; null = unavailable.
const matrixFactor = { PC80: { RT: 1.00, HOT: 0.55 }, PC60: { RT: 0.97, HOT: 0.45 }, PC40: { RT: 0.92, HOT: null } };
// Low case: weaker and thicker plies (lower fibre fraction); high: stronger and thinner.
const caseF = { low: { mod: 0.90, str: 0.80, t: 1.10 }, nominal: { mod: 1, str: 1, t: 1 }, high: { mod: 1.05, str: 1.10, t: 0.95 } };

const plyProps = {};
for (const pc of Object.keys(matrixFactor)) {
  plyProps[pc] = {};
  for (const cond of ["RT", "HOT"]) {
    plyProps[pc][cond] = {};
    for (const kase of Object.keys(caseF)) {
      const f = matrixFactor[pc][cond];
      if (f === null) { plyProps[pc][cond][kase] = { available: false, reason: "SAMPLE: resin has no strength on a hot day after this post-cure" }; continue; }
      const node = {};
      for (const mat of Object.keys(base)) {
        const b = base[mat], c = caseF[kase], fab = mat === "TW";
        node[mat] = {
          available: true,
          E1: r(b.E1 * c.mod), E2: r(b.E2 * c.mod * (fab ? 1 : f)), G12: r(b.G12 * c.mod * f),
          nu12: b.nu12, t: r(b.t * c.t), rho: b.rho,
          eps1t: r(b.eps1t * c.str), eps1c: r(b.eps1c * c.str * (0.3 + 0.7 * f)),
          eps2t: r(b.eps2t * c.str * (fab ? 1 : f)), eps2c: r(b.eps2c * c.str * (fab ? (0.3 + 0.7 * f) : f)),
          gamma12: r(b.gamma12 * c.str * f),
          provenance: SAMPLE_PROV
        };
      }
      plyProps[pc][cond][kase] = node;
    }
  }
}

// Invented steel tubes. Generic names: these are NOT real products.
const bm = (id, tube, discipline, od, wall, yieldMPa, era) => ({
  id: "SAMPLE-" + id, tube, tubeTypes: [tube], disciplines: discipline ? [discipline] : [], era: era || "current",
  maker: "Sample", grade: (discipline || "unclassified") + " " + id.split("-").pop(),
  material: "steel", od, wall, E: 210000, G: 81000, density: 7.85e-3, yield: yieldMPa,
  yieldNote: yieldMPa === null ? "SAMPLE: no yield record" : undefined,
  provenance: SAMPLE_PROV
});
// A few sample source links (D-027) so the page's pinned notes and table can be exercised.
// example.com is a reserved domain; the http: and javascript: entries must be rejected by the page.
const SAMPLE_LINKS = {
  "SAMPLE-TT-R-A": [{ label: "Sample maker page", url: "https://example.com/sample-tt-r-a", retrieved: "2026-12-04" },
                    { label: "Sample retailer listing", url: "https://example.com/shop/tt-r-a" }],
  "SAMPLE-TT-M-A": [{ label: "Insecure link (must be hidden)", url: "http://example.com/tt-m-a" },
                    { label: "Script link (must be hidden)", url: "javascript:alert(1)" }],
  "SAMPLE-TT-R-B": []
};
const benchmarks = [
  bm("TT-R-A", "TT", "road", 28.6, 0.5, 800), bm("TT-R-B", "TT", "road", 28.6, 0.6, 750), bm("TT-R-C", "TT", "road", 31.8, 0.5, 800),
  bm("TT-M-A", "TT", "mtb", 31.8, 0.7, 750), bm("TT-M-B", "TT", "mtb", 31.8, 0.8, 700),
  bm("TT-G-A", "TT", "gravel", 31.8, 0.6, 750), bm("TT-U-A", "TT", null, 30.0, 0.6, null), bm("TT-H-A", "TT", "road", 28.6, 0.9, 700, "historical"),
  bm("DT-R-A", "DT", "road", 31.8, 0.6, 800), bm("DT-R-B", "DT", "road", 34.9, 0.5, 800),
  bm("DT-M-A", "DT", "mtb", 34.9, 0.8, 750), bm("DT-M-B", "DT", "mtb", 38.1, 0.7, 750), bm("DT-U-A", "DT", null, 35.0, 0.6, 750),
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
  schema: "compare-bundle/1.2",
  sample: true,
  notice: "SAMPLE DATA — invented numbers for testing the page. Not for design.",
  method: "docs/comparison-method.md v1.2",
  generated: "2026-12-03",
  generator: "runs/R-011/scripts/make_sample_bundle.js",
  defaults: { postcure: "PC80", condition: "RT", case: "low", designFactor: 1.5 },
  units: { length: "mm", modulus: "MPa", density: "g/mm^3", strain: "mm/mm", EI: "N*mm^2", GJ: "N*mm^2", EA: "N" },
  materials: {
    TW: { label: "Twill fabric", id: "SAMPLE-TW", process: "ST" },
    UD: { label: "Unidirectional", id: "SAMPLE-UD", process: "ST" }
  },
  postcures: [
    { id: "PC40", label: "40 °C", available: true, tgOnsetC: 69, hotAvailable: false, note: "SAMPLE: resin softens from about 69 °C; no hot-day strength.", provenance: SAMPLE_PROV },
    { id: "PC60", label: "60 °C", available: true, tgOnsetC: 90, hotAvailable: true, note: "SAMPLE: resin softens from about 90 °C.", provenance: SAMPLE_PROV },
    { id: "PC80", label: "80 °C", available: true, tgOnsetC: 100, hotAvailable: true, note: "SAMPLE: resin softens from about 100 °C.", provenance: SAMPLE_PROV },
    { id: "RT-ONLY", label: "Room temp only", available: false, hotAvailable: false, reason: "No datasheet basis for a room-temperature-only cure." }
  ],
  conditions: [
    { id: "RT", label: "Room", tempC: 23, moisturePct: 0, provenance: { ids: [] } },
    { id: "HOT", label: "Hot day", tempC: 60, moisturePct: 1.5, provenance: { ids: [] } }
  ],
  cases: ["low", "nominal", "high"],
  plyProps,
  tubes: [
    { id: "TT", label: "Top tube", typicalLength: 560 }, { id: "DT", label: "Down tube", typicalLength: 640 },
    { id: "ST", label: "Seat tube", typicalLength: 520 }, { id: "HT", label: "Head tube", typicalLength: 150 },
    { id: "CS", label: "Chainstay", typicalLength: 430 }, { id: "SS", label: "Seatstay", typicalLength: 520 }
  ],
  benchmarks,
  benchmarksSkipped: []
};

for (const bmk of benchmarks) if (SAMPLE_LINKS[bmk.id]) bmk.links = SAMPLE_LINKS[bmk.id];

fs.mkdirSync(path.dirname(out), { recursive: true });
fs.writeFileSync(out, JSON.stringify(bundle, null, 1) + "\n");
console.log("wrote", out, "benchmarks:", benchmarks.length);
