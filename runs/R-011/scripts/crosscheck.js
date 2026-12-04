// Cross-check of app/engine.js against the Python reference outputs:
// 1. worst relative difference over every numeric value in app/data/test-vectors.json;
// 2. steel benchmark values recomputed by the JS engine vs those stored in app/data/bundle.json.
// Usage: node runs/R-011/scripts/crosscheck.js
"use strict";
const path = require("path");
const APP = path.join(__dirname, "..", "..", "..", "app");
const E = require(path.join(APP, "engine.js"));
const bundle = require(path.join(APP, "data", "bundle.json"));
const vec = require(path.join(APP, "data", "test-vectors.json"));

function walk(got, want, pfx, acc) {
  if (want !== null && typeof want === "object") { for (const k of Object.keys(want)) walk(got == null ? undefined : got[k], want[k], pfx + "." + k, acc); return; }
  if (typeof want === "number" && want !== 0 && typeof got === "number") {
    const rel = Math.abs(got - want) / Math.abs(want);
    acc.n++;
    if (rel > acc.max) { acc.max = rel; acc.where = pfx; }
  }
}
const acc = { n: 0, max: 0, where: "" };
for (const v of vec.vectors) {
  const c = E.compare(v.design, bundle);
  walk(c.carbon, v.expected, v.id, acc);
  if (v.otherCondition && v.otherCondition.available) walk(c.other.result, v.otherCondition.expected, v.id + ".other", acc);
}
console.log(`vectors: ${acc.n} non-zero numbers, worst relative difference ${acc.max.toExponential(3)} at ${acc.where}`);

const bacc = { n: 0, max: 0, where: "" };
const disc = {};
for (const b of bundle.benchmarks) {
  const r = E.analyzeMetal(b);
  disc[String(b.discipline)] = (disc[String(b.discipline)] || 0) + 1;
  for (const k of ["EI", "GJ", "EA", "massPerMetre", "My", "Ty", "Ny"]) {
    if (b[k] === null || b[k] === undefined) { if (r[k] !== null && k[0] !== "E" && k !== "GJ" && k !== "massPerMetre") { bacc.max = Infinity; bacc.where = b.id + "." + k + " (JS not null)"; } continue; }
    const rel = Math.abs(r[k] - b[k]) / Math.abs(b[k]);
    bacc.n++;
    if (rel > bacc.max) { bacc.max = rel; bacc.where = b.id + "." + k; }
  }
}
console.log(`steel benchmarks: ${bundle.benchmarks.length} tubes, ${bacc.n} values, worst relative difference ${bacc.max.toExponential(3)} at ${bacc.where}`);
console.log("disciplines:", JSON.stringify(disc));
const perTube = {};
for (const b of bundle.benchmarks) perTube[b.tube] = (perTube[b.tube] || 0) + 1;
console.log("benchmarks per tube:", JSON.stringify(perTube), "skipped:", (bundle.benchmarksSkipped || []).length);
