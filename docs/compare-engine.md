# Compare engine (Python reference) — how it works and how to use it

Run R-010 (tube-analyst). Contract: `docs/comparison-method.md` (v1). Code: `calcs/compare/`. Tests: `python3 -m pytest calcs/compare`.

## In plain language

You choose a tube (top tube, down tube and so on), the size of the mandrel you will lay up on, and a list of plies from the mandrel outward. Each ply is either twill fabric (TW) or unidirectional (UD), at an angle measured from the tube's length. You also choose:
- the post-cure (40, 60 or 80 °C);
- room temperature or a hot day;
- low, nominal or high material properties;
- a design factor.

The engine then reports, for that carbon tube:
- **stiffness**: bending (EI), twisting (GJ) and stretching (EA);
- **weight**: grams per metre, and for the tube at its typical length;
- **strength**: the bending moment, torque and push/pull force at which the first ply would fail. It also checks the wall wrinkling (local buckling), and it divides every strength by the design factor.

For every strength it names the ply (counted from the inside), the material, the angle and the way that ply fails. If wrinkling governs, it says "local-buckling" instead.

The same numbers are worked out for steel tubes sold to framebuilders, so the web page can show the carbon tube against them. For steel the strength numbers are the loads at which the tube starts to yield, with no factor applied.

**Things to keep in mind**
- **The "hot day" setting matters much more than the post-cure setting.** At room temperature, PC60 and PC80 give nearly the same tube. On a hot day the resin softens, and the fibres' compression strength falls to roughly 0.4 of its room-temperature value after an 80 °C post-cure and 0.3 after a 60 °C post-cure. After a 40 °C post-cure the model gives the resin no strength at all on a hot day, so that combination is shown as unavailable. A post-cure at room temperature only has no datasheet basis and is always unavailable.
- **The material properties are estimates for hand wet layup with shrink tape.** They have not been measured yet. "Low" is the conservative set for strength. It is not always conservative for wall wrinkling, because low-quality plies are thicker (see Escalations in the R-010 report).
- The design factor is the only safety margin on the carbon side. No separate knock-down is applied for impact damage or fatigue.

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
                    "condition": "HOT"}, bundle)
r["stiffness"], r["capacities"], r["governing"]
```

Omitted inputs take the bundle `defaults`: `postcure` PC80, `condition` RT, `case` low, `designFactor` 1.5, and `length` = the tube's `typicalLength`.

## Conventions the JS engine must match (not fully stated in the contract)

1. **Strain rotation** (θ from the tube axis toward the hoop direction, c = cos θ, s = sin θ, engineering shear):
   ε1 = c²εx + s²εθ + scγ; ε2 = s²εx + c²εθ − scγ; γ12 = −2scεx + 2scεθ + (c² − s²)γ. Q̄ = T_εᵀ Q T_ε.
2. **Unit strain states:** bending and axial use a·{1,0,0}/a11. That is εx = 1, εθ = a12/a11 and γ = a16/a11. Torque uses a·{0,0,1}/a66. Bending and torque check `+` and `−`. Axial compression uses only `−` and axial tension only `+`.
3. **Failure index** per ply and component: ε1/ε1t if ε1 > 0, otherwise |ε1|/ε1c (the same for ε2); and |γ12|/γ12. A strain of exactly 0 gives an index of 0.
4. **Governing label and tie rule.** Candidates within a relative 1e-9 of the largest index count as tied. The winner among tied candidates is:
   - the lowest ply number (1 = innermost);
   - then the `+` side (`tension` for bending and axial, `positive` for torque) before the `−` side (`compression`, `negative`);
   - then ε1, then ε2, then γ12.

   Strength wins a tie with buckling.
5. **Labels:** `mode` is `strength` or `local-buckling`. `failureMode` is one of `eps1-tension`, `eps1-compression`, `eps2-tension`, `eps2-compression` or `gamma12`. `side` is `tension` or `compression` (bending and axial), or `positive` or `negative` (torque). `angle` is a float in degrees.
6. **Strain units:** the allowables in the bundle are dimensionless (mm/mm), not microstrain.
7. **Twill:** the TW ply is one fabric ply with E1 = E2 and the same allowables in both fibre directions. The angle is the warp direction.

## Bundle schema (`app/data/bundle.json`, `schema: compare-bundle/1`)

| Key | Content |
|---|---|
| `defaults` | `{postcure, condition, case, designFactor}` |
| `units` | units of every quantity |
| `materials` | `TW`, `UD`: label, library ID (`MAT-ECTW200`, `MAT-TBUD94`), process `ST` |
| `postcures[]` | `{id, label, available, tgOnsetC, hotAvailable, note, provenance}`; `RT-ONLY` has `available: false` and a `reason` |
| `conditions[]` | `{id: RT or HOT, label, tempC, moisturePct, provenance.ids}` |
| `cases` | `["low", "nominal", "high"]` |
| `plyProps[pc][condition][case][material]` | `{available, E1, E2, G12, nu12, t, rho, eps1t, eps1c, eps2t, eps2c, gamma12, info{Xt,Xc,Yt,Yc,S12,vf,voidPct,matrixRetention}, provenance{status, confidence, source, ids[]}}`, or `{available: false, reason}` |
| `tubes[]` | `{id, label, typicalLength, lengthNote, provenance}` |
| `benchmarks[]` | `{id, tube, discipline (null / "road" / "mtb"), useStated, family, material, od, wall, E, G, density, yield, EI, GJ, EA, massPerMetre, My, Ty, Ny, provenance{...}}`. The yield capacities are `null` when no yield record exists, and `yieldNote` then gives the reason. |
| `benchmarksSkipped[]` | `{id, reason}`: the library rows that were not used, and why |

**Where the data comes from:**
- **Ply properties:** `calcs/compare/plyprops.py` → `calcs/materials/ply_model.py`, run on the LB2 resin column that matches each post-cure. RT uses the RTD path and HOT uses the HW path, at `MAT-HEAT-RIDE-DESIGN-TEMP-REC` and `MAT-HEAT-RESIN-MOISTURE-NOMINAL`. PC60 RT reproduces the library records `MAT-PLY-*-ST-RTD-*` (tested).
- **Benchmarks:** `library/benchmarks/steel-road-mtb.yaml` when that file exists (the adapter raises an error if the schema is not what it expects), otherwise `metal-tubesets.yaml`.
  - Only steel is used: stainless (XCr) is excluded per D-016, and titanium is excluded because the tool targets steel (D-023).
  - Only round tubes with a constant OD are used; tapered tubes are skipped.
  - Each benchmark uses its thinnest (centre) wall.
  - E and G are the D-016 values. Density is the contract default.

## Test vectors (`app/data/test-vectors.json`, `schema: compare-test-vectors/1`)

Each vector holds `{id, description, design, expected, warnings, fragileTie}`. `design` is exactly what the engine receives, and some vectors omit optional inputs on purpose. `expected` holds:
- `resolvedInputs`;
- `laminate{t, Ex, Etheta, Gxtheta, nuxtheta, balanced, symmetric}`;
- `section{ID, OD, R, Rm}`;
- `stiffness`, `mass` and `strength` (unfactored);
- `buckling{epsCrAxial, epsCrBending, Mcr, Ncr}`;
- `capacities{Mcap, Tcap, NcapC, NcapT}`;
- `governing`.

Numbers must agree to a relative 1e-3, and labels and booleans exactly. Warnings are informative only. `fragileTie` is false in every vector: no competing candidate lies close enough to the tie threshold for rounding to flip a label.

## Checks in the test suite

- An isotropic tube reproduces textbook EI, GJ and EA, and the yield capacities My, Ty and Ny.
- A [0]n tube's bending strength equals min(ε1t, ε1c)·EI/R, and its Gxθ equals G12.
- A [±45] tube's torque strength equals 2·min(ε allowables)·GJ/R, and its Gxθ equals (Q11 + Q22 − 2Q12)/4.
- A quasi-isotropic laminate matches the published T300/5208 invariants (`REF-TSAI-T300-5208-INVARIANTS`).
- The buckling formula is checked by hand, as are the multi-ply mass, the unbalanced mirror symmetry, the design-factor scaling, and the defaults and error handling.
- PC60 RT reproduces the library RTD records. HOT matches the R-008 scenario path.
- The stored bundle and vectors match a fresh run of the generators.

## Limitations (beyond the contract's own scope)

- **Thick walls.** The contract smears the wall and evaluates all strains at the outer radius. Low-case walls are often thick (Rm/t < 10). In that range the smeared EI and GJ differ from a ply-by-ply sum by up to 16 %, in both directions (`runs/R-010/scripts/output/thickwall-check.txt`).
- **Not checked:** torsional buckling, ovalisation/Brazier, joints, fatigue and impact damage.
