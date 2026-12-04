# Compare engine (Python reference) — how it works and how to use it

Run R-010 (tube-analyst), rework-2 for contract v1.2 (D-024, D-025). Contract: `docs/comparison-method.md` (v1.2). Code: `calcs/compare/`. Tests: `python3 -m pytest calcs/compare`.

## In plain language

You choose a tube (top tube, down tube and so on), the size of the mandrel you will lay up on, and a list of plies from the mandrel outward. Each ply is either twill fabric (TW) or unidirectional (UD), at an angle measured from the tube's length. You also choose:
- the post-cure (40, 60 or 80 °C);
- room temperature or a hot day;
- low, nominal or high material properties;
- a design factor;
- a damage knock-down.

The engine then reports, for that carbon tube:
- **stiffness**: bending (EI), twisting (GJ) and stretching (EA). Each is added up ply by ply, because these walls are thick for their size.
- **weight**: grams per metre, and for the tube at its typical length.
- **strength**: the bending moment, torque and push/pull force at which the first ply would fail. It also checks two kinds of buckling: wall wrinkling under bending or compression (local buckling), and the whole wall twisting into a spiral wave under torque (torsional buckling). It divides every strength by the design factor.

For every strength it names the ply (counted from the inside), the material, the angle and the way that ply fails. If buckling governs, it says "local-buckling" or "torsional-buckling" and names the property case that buckles first.

**Torsional buckling** matters for thin walls with little axial or hoop stiffness, for example thin all-±45 or all-0° walls. Their torque capacity can be several times lower than the first-ply-failure value. Thicker mixed layups are still limited by ply strength.

The same numbers are worked out for steel tubes sold to framebuilders (`library/benchmarks/steel-road-mtb.yaml`), so the web page can show the carbon tube against them. For steel the strength numbers are the loads at which the tube starts to yield, with no factor applied.
- Where the maker gives only an ultimate strength, yield is taken as 0.95 × the ultimate strength and marked "estimated".
- Where neither is published, the tube shows stiffness and weight only.

For each tube type and each number, a **road–MTB band** runs from the median of current road tubes to the median of current mountain-bike tubes. The carbon design is reported as a ratio to the middle of that band. Historical (1990s) tubes and gravel-only tubes are shown but do not set the band.

**Things to keep in mind**
- **The hot-day result is always shown next to the room-temperature one (D-024).** At room temperature, PC60 and PC80 give nearly the same tube. On a hot day the resin softens, and the fibres' compression strength falls to roughly 0.4 of its room-temperature value after an 80 °C post-cure and 0.3 after a 60 °C post-cure. After a 40 °C post-cure the model gives the resin no strength at all on a hot day, so that combination is unavailable. A post-cure at room temperature only has no datasheet basis and is always unavailable.
- **Wrinkling is always checked with the thinnest-ply property set**, whichever set you picked for strength, because thinner walls wrinkle sooner. Your choice of low, nominal or high affects only stiffness, weight and strength.
- **The damage knock-down** (1.0 = none) multiplies every allowable strain. Carbon can lose a large part of its compression strength after an impact that leaves little visible mark. The knock-down lowers strength but not wrinkling.
- **The material properties are estimates for hand wet layup with shrink tape.** They have not been measured yet.

## Running it

```
python3 runs/R-010/scripts/make_app_data.py           # bundle + vectors + summary for gravel-01
python3 -m calcs.compare.make_bundle gravel-01        # bundle only -> app/data/bundle.json
python3 -m calcs.compare.make_vectors                 # vectors only -> app/data/test-vectors.json
```

```python
import json
from calcs.compare.engine import compare_design, steel_benchmark
bundle = json.load(open("app/data/bundle.json"))
r = compare_design({"tube": "DT", "mandrelOD": 38,
                    "plies": [{"material": "TW", "angle": 0}, {"material": "UD", "angle": 0},
                              {"material": "TW", "angle": 45}],
                    "condition": "HOT", "damageKnockdown": 0.8}, bundle)
r["stiffness"], r["capacities"], r["governing"], r["buckling"]["McrCase"]
```

Omitted inputs take the bundle `defaults`: `postcure` PC80, `condition` RT, `case` low, `designFactor` 1.5, `damageKnockdown` 1.0, and `length` = the tube's `typicalLength`. Validation: `designFactor` must be ≥ 1, and `damageKnockdown` must be in (0, 1]. Booleans are rejected for both.

## Conventions the JS engine must match (referenced by contract v1.2)

1. **Strain rotation** (θ from the tube axis toward the hoop direction, c = cos θ, s = sin θ, engineering shear):
   ε1 = c²εx + s²εθ + scγ; ε2 = s²εx + c²εθ − scγ; γ12 = −2scεx + 2scεθ + (c² − s²)γ. Q̄ = T_εᵀ Q T_ε, so Q̄16 > 0 for a +θ UD ply with E1 > E2.
2. **Unit strain states:** bending and axial use e_ax = a·{1,0,0}/a11. That is εx = 1, εθ = a21/a11 and γ = a31/a11. Torque uses e_sh = a·{0,0,1}/a66. Bending and torque check `+` and `−`. Axial compression uses only `−` and axial tension only `+`.
3. **Ply-by-ply stiffness:**
   - Ex,k = (Q̄k·e_ax)[x] / e_ax[x] and Gk = (Q̄k·e_sh)[xθ] / e_sh[xθ].
   - Ring k spans diameters d_i,k to d_i,k + 2t_k, starting at the mandrel. Its Ik = π(do⁴ − di⁴)/64, Jk = 2Ik and Ak = π(do² − di²)/4.
   - EI = ΣEx,k·Ik, EA = ΣEx,k·Ak, GJ = ΣGk·Jk.
   - These EI, GJ and EA are the ones used for strains (εx = MR/EI, γ = TR/GJ, εx = N/EA) and for buckling (Mcr = εcr,bend·EI/R, Ncr = εcr,axial·EA).
4. **Failure index** per ply and component, with allowables multiplied by `damageKnockdown` (kd): ε1/(kd·ε1t) if ε1 > 0, otherwise |ε1|/(kd·ε1c) (the same for ε2); and |γ12|/(kd·γ12). A strain of exactly 0 gives an index of 0.
5. **Buckling case envelope:**
   - εcr, Mcr, Ncr and Tcr are computed separately for each of low, nominal and high, at the selected post-cure and condition, each with that case's own t, Rm, R, Eθ/Ex, EI, EA, D22 and a11.
   - Mcr, Ncr and Tcr are each the minimum over the three cases.
   - If two cases tie, the earlier one in the order low, nominal, high wins.
   - The damage knock-down does not apply to buckling.
5a. **Torsional buckling (v1.2):**
   - D = ΣQ̄k·(z_top³ − z_bot³)/3, with z measured from the wall mid-plane: −t/2 at the inside of ply 1 and +t/2 at the outside of the last ply.
   - Nxθ,cr = 0.67 · 12^(3/4)/(3√2) · D22^(3/4) · (1/a11)^(1/4) / Rm^(3/2).
   - Tcr = Nxθ,cr · 2π·Rm².
   - Tcap = min(T strength, Tcr) ÷ designFactor.
   - The `byCase` output gives D22 and Tcr for each case.
6. **Governing label and tie rule.** Candidates within a relative 1e-9 of the largest index count as tied. The winner among tied candidates is:
   - the lowest ply number (1 = innermost);
   - then the `+` side (`tension` for bending and axial, `positive` for torque) before the `−` side (`compression`, `negative`);
   - then ε1, then ε2, then γ12.

   Capacity = min(strength, buckling) ÷ designFactor. Strength wins a tie with buckling (buckling governs only if it is lower by more than a relative 1e-9).
7. **Labels:** `governing.<cap>` takes one of two forms:
   - `{mode: "strength", ply, material, angle, failureMode, side}`;
   - `{mode: "local-buckling", case}` (Mcap, NcapC) or `{mode: "torsional-buckling", case}` (Tcap).

   `failureMode` is one of `eps1-tension`, `eps1-compression`, `eps2-tension`, `eps2-compression` or `gamma12`. `side` is `tension` or `compression` (bending and axial), or `positive` or `negative` (torque). `angle` is a float in degrees. `case` is `low`, `nominal` or `high`.
7a. **Band ratios (v1.2):** `bandRatios` gives carbon ÷ `bundle.bands[tube][metric].middle` for each pair: EI↔EI, GJ↔GJ, EA↔EA, massPerMetre↔massPerMetre, Mcap↔My, Tcap↔Ty and NcapC↔Ny. The ratio is `null` when the band is not available.
8. **Strain units:** the allowables in the bundle are dimensionless (mm/mm), not microstrain.
9. **Twill:** the TW ply is one fabric ply with E1 = E2 and the same allowables in both fibre directions. The angle is the warp direction.

## Bundle schema (`app/data/bundle.json`, `schema: compare-bundle/1.2`)

| Key | Content |
|---|---|
| `defaults` | `{postcure, condition, case, designFactor, damageKnockdown}` |
| `units` | units of every quantity |
| `materials` | `TW`, `UD`: label, library ID (`MAT-ECTW200`, `MAT-TBUD94`), process `ST` |
| `postcures[]` | `{id, label, available, tgOnsetC, hotAvailable, note, provenance}`; `RT-ONLY` has `available: false` and a `reason` |
| `conditions[]` | `{id: RT or HOT, label, tempC, moisturePct, provenance.ids}` |
| `cases` | `["low", "nominal", "high"]` |
| `plyProps[pc][condition][case][material]` | `{available, E1, E2, G12, nu12, t, rho, eps1t, eps1c, eps2t, eps2c, gamma12, info{Xt,Xc,Yt,Yc,S12,vf,voidPct,matrixRetention}, provenance{status, confidence, source, ids[]}}`, or `{available: false, reason}` |
| `tubes[]` | `{id, label, typicalLength, lengthNote, provenance}` |
| `benchmarks[]` | `{id, tube (first type), tubeTypes[], disciplines[] (road / mtb / gravel; after any override), disciplineOverride?, era (current / historical), availabilityUnconfirmed, maker, grade, section ("round" / "ellipse"), dims (null, or {major, minor, wall} for an ellipse), od (null for an ellipse), wall, idMm, E, G, density, yield, yieldEstimated, yieldLowConfidence, yieldBasis, EI, EIlateral, GJ, EA, massPerMetre, My, Ty, Ny, sectionNotes[], provenance{tube, dimensions, wall, E, G, density, yieldRef, utsRef, gradeRef, source, status, confidence, disciplineEvidence, file, computedBy}}`. The yield capacities are `null` when neither yield nor UTS exists, and `yieldNote` then gives the reason. `provenance.dimensions` names the `metal-tubesets.yaml` row when the record uses `ref`. |
| `benchmarks[].links[]` | `{label, url, retrieved?}`, for click-through to sources (D-027); see below |
| `linksSummary` | `{benchmarks, withNoLinks[], sourcesWithoutHttpsUrl[], note}` |
| `benchmarksSkipped[]` | `{id, reason}`: the library rows that were not used, and why (tapered tubes) |
| `bands[tube][metric]` | metric is one of EI, GJ, EA, massPerMetre, My, Ty, Ny. Either `{available: true, roadMedian, mtbMedian, middle, low, high, nRoad, nMtb, roadIds[], mtbIds[]}` or `{available: false, reason, nRoad, nMtb}` |

**Band rules (contract v1.2, D-025):**
- Only `era: current` benchmarks that list the tube type and have the metric count.
- A tube tagged both `road` and `mtb` counts in both; a tube listed under several tube types counts in each.
- The median of an even count is the mean of the two middle values.
- middle = (road median + MTB median)/2; low and high are the smaller and larger median.
- A band is not available if either discipline has no qualifying tube.

**Where the data comes from:**
- **Ply properties:** `calcs/compare/plyprops.py` → `calcs/materials/ply_model.py`, run on the LB2 resin column that matches each post-cure. RT uses the RTD path and HOT uses the HW path, at `MAT-HEAT-RIDE-DESIGN-TEMP-REC` and `MAT-HEAT-RESIN-MOISTURE-NOMINAL`. PC60 RT reproduces the library records `MAT-PLY-*-ST-RTD-*` (tested).
- **Benchmark moduli and density:**
  - E and G come from `MAT-STEEL-TARGET-E` / `-G` in `library/benchmarks/target-moduli.yaml` (D-016). The titanium values are `MAT-TI-TARGET-E` / `-G`.
  - Density is `MAT-STEEL-4130-DENSITY-LIT` (7.8e-3 g/mm³). It replaces the contract's earlier default of 7.85e-3 (D-024 E6).
- **Benchmark source:** `library/benchmarks/steel-road-mtb.yaml` (R-009), read by `calcs/compare/benchmarks.py`.
  - Rows with `ref:` take their dimensions from that row of `metal-tubesets.yaml`. Rows of `metal-tubesets.yaml` that `steel-road-mtb.yaml` does not reference are not used.
  - Strength IDs (`yield_ref`, `uts_ref`) resolve against `metal-grades.yaml` plus the file's own `material_records`. Ranged records use the high end (D-014).
- **The steel values in the bundle are authoritative.** The JS engine displays the benchmark numbers (EI, EIlateral, GJ, EA, massPerMetre, My, Ty, Ny), the band values and the flags as given. It must not recompute them, and in particular it need not compute ellipse sections. Only the carbon design is computed in the browser.
- **Source links (D-027).** Each benchmark has `links`, resolved from the SRC- IDs in its library record. The source strings come from the `sources:` maps of `library/benchmarks/*.yaml`.
  - **Order:**
    1. Tube specs: the record's `source`, or for a `ref` row the referenced row's source (the Columbus table).
    2. Discipline label: the `discipline_evidence` source. "as BM-…" references are followed. If the evidence quotes the product row itself, the tube's own source is used.
    3. Strength: the yield record's source, or the UTS record's source when the yield is estimated.
  - **De-duplication:** links are de-duplicated by URL, and the roles are merged into one label (for example "Tube specs + Road label — Metal-Guru, Columbus Life Road kit").
  - **URLs:** only `https://` URLs are used. A source string that records a redirect ("A -> B") uses the final URL. Sources with no https URL are left out and listed in `linksSummary.sourcesWithoutHttpsUrl`.
  - **Labels:** the short label text is in `SOURCE_LABELS` in `calcs/compare/benchmarks.py`.
  - **Provenance:** `provenance` is unchanged.
- **Flags (VER-008 follow-ups, D-025 addendum 3):**
  - `availabilityUnconfirmed: true`: a current-era row whose source is the BFD 2018–19 catalogue (`SRC-BFD-2018`) or the Ceeway listing (`SRC-CEEWAY-TUBES`). These rows stay `current`, because D-025 addendum 3 defines current as modern design practice, but nobody has confirmed they can still be bought.
  - `yieldLowConfidence: true`: the yield comes from the generic 4130 tube record `MAT-STEEL-4130-TUBE-YIELD-LIT`.
  - The UI may show both flags. Neither one changes any number or the bands.
- **Discipline overrides** (the list is `DISCIPLINE_OVERRIDES` in `calcs/compare/benchmarks.py`; each benchmark it changes carries `disciplineOverride{from, to, reason}`):
  - `BM-SRM-BFD-CM4716-1000`: `[road, mtb]` → `[mtb]`, because VER-008 could not confirm the road listing.
- **Discipline override (D-025 addendum):** the Rene Herse × Kaisei tubes (6 records in R-009's file) are tagged `road` in the library from "modern allroad and randonneur bikes". That is an inference, not a maker label, so the generator re-tags them `gravel`: they show as marks but do not set the band. Each one carries `disciplineOverride{from, to, reason}`. The library file is unchanged; the override list is in `calcs/compare/benchmarks.py` (`DISCIPLINE_OVERRIDES`).
- **Section rules:**
  - The wall is `wall_centre`. If the record gives OD and ID instead of a wall, the wall is (OD − ID)/2. Otherwise it is the thinnest listed wall.
  - The OD is the main OD (the first value). For a tapered stay this is the large end, as recorded.
  - `shape: tapered` rows are skipped.
  - **Oval stays** (`oval: [major, minor]`) use the constant-wall ellipse routine `calcs/sections/tube.py::elliptical_tube` (D-025 addendum 2). The ellipse is used even when the record also gives a round parent OD.
    - The oval is stood vertically (height = major), and EI and My are taken about the axis that gives the larger value. This is the harder target (D-014).
    - My = σy·I/(major/2).
    - `EIlateral` is the other axis, kept for display.
    - GJ uses the module's Bredt–Batho thin-wall J.
    - EA and mass use the true area.
    - Ny = σy·A.
    - Ty = (σy/√3)·2·Am·t, from the Bredt shear flow in a uniform wall. Am is the mid-wall enclosed area, πab − (t/2)·P + π(t/2)², which is exact for the constant-wall offset curve.
  - For round tubes, `EIlateral` = EI and `dims` is null.

## Test vectors (`app/data/test-vectors.json`, `schema: compare-test-vectors/1.2`)

Each vector holds `{id, description, design, expected, otherCondition, warnings, fragileTie}`. `design` is exactly what the engine receives, and some vectors omit optional inputs on purpose. `expected` holds:
- `resolvedInputs` (including `damageKnockdown`);
- `laminate{t, Ex, Etheta, Gxtheta, nuxtheta, balanced, symmetric}`;
- `section{ID, OD, R, Rm}`;
- `stiffness` (ply by ply), `mass` and `strength` (selected case, knock-down applied, unfactored);
- `buckling{Mcr, McrCase, Ncr, NcrCase, Tcr, TcrCase, byCase{low|nominal|high: {epsCrAxial, epsCrBending, Mcr, Ncr, D22, Tcr}}}`;
- `capacities{Mcap, Tcap, NcapC, NcapT}`;
- `governing`;
- `bandRatios{EI, GJ, EA, massPerMetre, Mcap, Tcap, NcapC}` (null where no band).

`otherCondition` is the same design at the other condition (the UI shows both): `{condition, available: true, expected}`, or `{condition, available: false, reason}`. The second form appears when, for example, a PC40 design is moved to HOT.

Numbers must agree to a relative 1e-3, and labels, case names and booleans exactly. Warnings are informative only. `fragileTie` is false in every vector: no competing candidate, whether ply, mode or buckling case, lies close enough to a tie threshold for rounding to flip a label.

## Checks in the test suite

- An isotropic tube reproduces textbook EI, GJ and EA, and the yield capacities My, Ty and Ny.
- Two isotropic rings with equal ν give EI = ΣE_k·I_k by hand. Σ Ex,k·t_k = 1/a11.
- A [0]n tube's bending strength equals min(ε1t, ε1c)·EI/R, and its Gxθ equals G12.
- A [±45] tube's torque strength equals 2·min(ε allowables)·GJ/R, and its Gxθ equals (Q11 + Q22 − 2Q12)/4.
- A quasi-isotropic laminate matches the published T300/5208 invariants.
- The buckling formula is checked by hand. The buckling envelope equals the minimum over the per-case results.
- Torsional buckling of an isotropic tube matches the Timoshenko long-cylinder τcr with kT = 0.67, and D22 matches Et³/12(1−ν²). The torque label and the worst case are checked.
- The steel yield rule is checked for all three outcomes: a yield record, 0.95 × UTS, and no strength.
- Benchmark section rules are checked: `ref` rows, OD + ID, skipped tapered rows, and multi-type tubes.
- Ellipse benchmarks reduce to the round tube when major = minor. They match `elliptical_tube` (EI about the larger axis, EIlateral, GJ, mass, My), and the chainstay band now exists.
- The VER-008 override and flags are checked: CM4716 is MTB only, `availabilityUnconfirmed` follows the source and era rule, and `yieldLowConfidence` is set exactly when the yield comes from the generic 4130 record.
- The band rules are checked on a synthetic list (current only, both-tagged, even-count median, no-band). The bundle bands are recomputed independently, and the band ratios in the output are checked.
- The damage knock-down scales strength exactly and leaves buckling unchanged.
- Mass, unbalanced mirror symmetry, design-factor scaling, and defaults and errors are tested.
- PC60 RT reproduces the library RTD records. HOT matches the R-008 scenario path.
- The stored bundle and vectors match a fresh run of the generators. The vectors cover the knock-down, buckling from the high case, unbalanced layups and an unavailable other condition.

## Limitations (beyond the contract's own scope)

- **Strains still come from the smeared membrane laminate**, evaluated at the outer radius.
- **Not checked:** ovalisation/Brazier, joints and fatigue.
- **Torsional buckling uses the long-cylinder formula.** For short tubes (head tubes) the true buckling torque is higher, so the result is conservative there.

## Symmetric (CTO addition, 2026-12-04, from R-011)
A layup is `symmetric` when each ply k and its mirror ply n+1−k have equal thickness and equal rotated stiffness Q̄ (to 1e-9 relative). This is mechanical, not label-based: a twill ply at +45° equals one at −45° (fibres at θ and θ+90°), so `[TW 45 / TW −45]` is symmetric (vector V56). `balanced` uses the same mechanical comparison.
