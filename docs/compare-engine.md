# Compare engine (Python reference) — how it works and how to use it

Run R-010 (tube-analyst), rework-1 for contract v1.1 (D-024). Contract: `docs/comparison-method.md` (v1.1). Code: `calcs/compare/`. Tests: `python3 -m pytest calcs/compare`.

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
- **strength**: the bending moment, torque and push/pull force at which the first ply would fail. It also checks the wall wrinkling (local buckling), and it divides every strength by the design factor.

For every strength it names the ply (counted from the inside), the material, the angle and the way that ply fails. If wrinkling governs, it says "local-buckling" and names the property case that wrinkles first.

The same numbers are worked out for steel tubes sold to framebuilders, so the web page can show the carbon tube against them. For steel the strength numbers are the loads at which the tube starts to yield, with no factor applied.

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

## Conventions the JS engine must match (referenced by contract v1.1)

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
   - εcr, Mcr and Ncr are computed separately for each of low, nominal and high, at the selected post-cure and condition, each with that case's own t, Rm, R, Eθ/Ex, EI and EA.
   - Mcr is the minimum over the three cases, and so is Ncr.
   - If two cases tie, the earlier one in the order low, nominal, high wins.
   - The damage knock-down does not apply to buckling.
6. **Governing label and tie rule.** Candidates within a relative 1e-9 of the largest index count as tied. The winner among tied candidates is:
   - the lowest ply number (1 = innermost);
   - then the `+` side (`tension` for bending and axial, `positive` for torque) before the `−` side (`compression`, `negative`);
   - then ε1, then ε2, then γ12.

   Capacity = min(strength, buckling) ÷ designFactor. Strength wins a tie with buckling (buckling governs only if it is lower by more than a relative 1e-9).
7. **Labels:** `governing.<cap>` takes one of two forms:
   - `{mode: "strength", ply, material, angle, failureMode, side}`;
   - `{mode: "local-buckling", case}`.

   `failureMode` is one of `eps1-tension`, `eps1-compression`, `eps2-tension`, `eps2-compression` or `gamma12`. `side` is `tension` or `compression` (bending and axial), or `positive` or `negative` (torque). `angle` is a float in degrees. `case` is `low`, `nominal` or `high`.
8. **Strain units:** the allowables in the bundle are dimensionless (mm/mm), not microstrain.
9. **Twill:** the TW ply is one fabric ply with E1 = E2 and the same allowables in both fibre directions. The angle is the warp direction.

## Bundle schema (`app/data/bundle.json`, `schema: compare-bundle/1.1`)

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
| `benchmarks[]` | `{id, tube, discipline (null / "road" / "mtb"), useStated, family, material, od, wall, E, G, density, yield, EI, GJ, EA, massPerMetre, My, Ty, Ny, provenance{tube, od, wall, E, G, density, yield, status, confidence, source, computed_by}}`. The yield capacities are `null` when no yield record exists, and `yieldNote` then gives the reason. |
| `benchmarksSkipped[]` | `{id, reason}`: the library rows that were not used, and why |

**Where the data comes from:**
- **Ply properties:** `calcs/compare/plyprops.py` → `calcs/materials/ply_model.py`, run on the LB2 resin column that matches each post-cure. RT uses the RTD path and HOT uses the HW path, at `MAT-HEAT-RIDE-DESIGN-TEMP-REC` and `MAT-HEAT-RESIN-MOISTURE-NOMINAL`. PC60 RT reproduces the library records `MAT-PLY-*-ST-RTD-*` (tested).
- **Benchmark moduli and density:**
  - E and G come from `MAT-STEEL-TARGET-E` / `-G` in `library/benchmarks/target-moduli.yaml` (D-016). The titanium values are `MAT-TI-TARGET-E` / `-G`.
  - Density is `MAT-STEEL-4130-DENSITY-LIT` (7.8e-3 g/mm³). It replaces the contract's earlier default of 7.85e-3 (D-024 E6).
- **Benchmark source:** `library/benchmarks/steel-road-mtb.yaml` when it exists, otherwise `metal-tubesets.yaml`.
  - Only steel is used: stainless (XCr) is excluded per D-016, and titanium is excluded because the tool targets steel (D-023).
  - Only round tubes with a constant OD are used; tapered tubes are skipped.
  - Each benchmark uses its thinnest (centre) wall.
  - For an external bulge, the main OD (the first value) is used. For an oval, the listed round OD is used.
- **Adapter for `steel-road-mtb.yaml`:** the schema is not yet known, so the adapter is tolerant. It treats any mapping with a string `id` and an OD key as a tube, and fills missing scalar fields (discipline, material, source, status, yield ID) from the record's parent set.
  - Accepted field names:

    | Field | Accepted names |
    |---|---|
    | tube type | `type` / `tube` / `tube_type` / `role` / `segment`; the words "top tube", "chainstay" and so on also work |
    | OD | `od` / `od_mm` / `OD` / `outer_diameter_mm` |
    | wall | `wall_uniform` / `wall_centre` / `wall_min` / `wall` / `wall_mm` / `walls`; the minimum is taken |
    | discipline | `discipline` / `use` / `category`: "road" or "mtb"/"mountain"; anything else gives null |
    | yield | `yield_id` / `yield_ref` / `yield_mpa` / `yield`, or the material's `-UTS` → `-YIELD` record |

  - Unusable records are skipped with a reason. The adapter raises an error only if it finds no tube-like records at all.

## Test vectors (`app/data/test-vectors.json`, `schema: compare-test-vectors/1.1`)

Each vector holds `{id, description, design, expected, otherCondition, warnings, fragileTie}`. `design` is exactly what the engine receives, and some vectors omit optional inputs on purpose. `expected` holds:
- `resolvedInputs` (including `damageKnockdown`);
- `laminate{t, Ex, Etheta, Gxtheta, nuxtheta, balanced, symmetric}`;
- `section{ID, OD, R, Rm}`;
- `stiffness` (ply by ply), `mass` and `strength` (selected case, knock-down applied, unfactored);
- `buckling{Mcr, McrCase, Ncr, NcrCase, byCase{low|nominal|high: {epsCrAxial, epsCrBending, Mcr, Ncr}}}`;
- `capacities{Mcap, Tcap, NcapC, NcapT}`;
- `governing`.

`otherCondition` is the same design at the other condition (the UI shows both): `{condition, available: true, expected}`, or `{condition, available: false, reason}`. The second form appears when, for example, a PC40 design is moved to HOT.

Numbers must agree to a relative 1e-3, and labels, case names and booleans exactly. Warnings are informative only. `fragileTie` is false in every vector: no competing candidate, whether ply, mode or buckling case, lies close enough to a tie threshold for rounding to flip a label.

## Checks in the test suite

- An isotropic tube reproduces textbook EI, GJ and EA, and the yield capacities My, Ty and Ny.
- Two isotropic rings with equal ν give EI = ΣE_k·I_k by hand. Σ Ex,k·t_k = 1/a11.
- A [0]n tube's bending strength equals min(ε1t, ε1c)·EI/R, and its Gxθ equals G12.
- A [±45] tube's torque strength equals 2·min(ε allowables)·GJ/R, and its Gxθ equals (Q11 + Q22 − 2Q12)/4.
- A quasi-isotropic laminate matches the published T300/5208 invariants.
- The buckling formula is checked by hand. The buckling envelope equals the minimum over the per-case results.
- The damage knock-down scales strength exactly and leaves buckling unchanged.
- Mass, unbalanced mirror symmetry, design-factor scaling, and defaults and errors are tested.
- PC60 RT reproduces the library RTD records. HOT matches the R-008 scenario path.
- The adapter is tested on nested and aliased YAML.
- The stored bundle and vectors match a fresh run of the generators. The vectors cover the knock-down, buckling from the high case, unbalanced layups and an unavailable other condition.

## Limitations (beyond the contract's own scope)

- **Strains still come from the smeared membrane laminate**, evaluated at the outer radius.
- **Not checked:** torsional buckling, ovalisation/Brazier, joints and fatigue.
