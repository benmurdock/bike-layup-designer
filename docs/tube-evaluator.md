# Tube evaluator — how to use it

Run R-008 (tube-analyst), gate G2. Code: `calcs/laminate/`, `calcs/tube/`. Tests: `python3 -m pytest calcs`.

## In plain language

You describe a candidate frame in one small file. For each tube you give the mandrel size and the list of plies, from the mandrel outward. The evaluator then does four things:

1. It works out the tube itself: wall thickness, outside diameter, stiffness (bending EI, twisting GJ, stretching EA) and weight.
2. It compares those numbers with the build's targets, which are the steel benchmark tubes, and with the steel tube's weight.
3. It checks the tube against every load case in the build's requirements file. For each one it checks:
   - the strain in every ply (the main check);
   - Tsai-Wu (a second strength check);
   - wall wrinkling (local buckling), flattening (Brazier) and whole-tube buckling;
   - the wall rules: minimum thickness, fabric inside and outside, at least 10 % of fibres in each direction, and enough hoop fibre.
4. For every check it prints a **margin**. A margin of 0 or more is a PASS. Each line also names the load case, the ply and the spot on the tube where the result is worst.

Everything you might want to change has a default that comes from the build's requirements file, and you can override any of it:
- the heat/moisture scenario;
- the safety factors;
- the impact-damage and fatigue knock-downs;
- the strain cap;
- which material-property case to use;
- a load multiplier.

The run prints which values you changed.

**The material-property cases.** Each material property has a low, a nominal and a high estimate. By default the evaluator runs all three and keeps the worst result for each check (this is called "envelope"). This matters because "low" is not the worst case for every check. The low case has the lowest fibre content, so its plies are the thickest, and a thicker wall resists wrinkling better. Wall wrinkling and flattening are therefore worst in the *high* case, where the plies are thinnest.

A whole frame takes about 0.1–0.4 s to evaluate.

## Quick start

```
python3 -m calcs.tube.evaluate gravel-01 builds/gravel-01/designs/example-01.yaml
python3 -m calcs.tube.evaluate gravel-01 builds/gravel-01/designs/example-01.yaml --scenario SC-CONS-60
python3 -m calcs.tube.evaluate gravel-01 builds/gravel-01/designs/example-01.yaml --set kdam=0.6 --set load_factor=1.3
python3 -m calcs.tube.evaluate gravel-01 builds/gravel-01/designs/example-01.yaml --case low --json out.json
python3 -m calcs.tube.evaluate gravel-01 builds/gravel-01/designs/example-01.yaml --sensitivity
```

From Python (this is what the UI calls):

```python
from calcs.tube.evaluate import evaluate, format_result
res = evaluate("gravel-01", "builds/gravel-01/designs/example-01.yaml", scenario="SC-DEFAULT",
               overrides={"fos_impact": 1.5})
res["tubes"]["DT"]["checks"]      # list of {id, requirement, margin, pass, case, location, ply, detail, property_case}
res["tubes"]["DT"]["comparison"]  # EI/GJ/EA vs target and floor, mass vs benchmark mass
```

Override keys:

| Key | What it changes |
|---|---|
| `fos_static`, `fos_impact`, `fos_fatigue`, `fos_buckling` | Factors of safety |
| `kdam`, `kfat`, `strain_cap` | Damage and fatigue knock-downs, and the strain cap (µε). These rebuild the strain limits from the ply properties. |
| `property_case` | `envelope` (default), `low`, `nominal` or `high` |
| `load_factor` | Multiplies every load. Use 1.3 for the requirements' sensitivity case. |
| `knockdown` | Buckling knock-down coefficients `{axial_c, bending_c, phi_div, torsion}` |
| `tsai_wu` | Turns the secondary Tsai-Wu check on or off |
| `scenario_definition` | A custom scenario `{temp_id, moisture_id, postcure}` |

## Design file

`builds/<build-id>/designs/<name>.yaml`. Rules:
- Plies are listed from the inside (mandrel) to the outside.
- Angles are in degrees from the tube axis.
- A fabric ply at angle *a* has its warp at *a* and its weft at *a* + 90. So `[TW, 0]` is (0/90)f and `[TW, 45]` is (±45)f.

```yaml
design_id: DES-G01-EXAMPLE-01
materials:
  TW: {library: MAT-ECTW200, process: ST}    # library fabric ID + process (ST = shrink tape)
  UD: {library: MAT-TBUD94,  process: ST}
  # explicit properties are allowed (validation / other materials):
  # PP: {properties: {E1: .., E2: .., G12: .., nu12: .., t: .., kind: UD|FABRIC|ISO, density: <g/mm³>, Xt: .., ...}}
scenario_definitions:      # only needed while the requirements file defines scenarios in prose
  SC-DEFAULT: {temp_id: MAT-HEAT-RIDE-DESIGN-TEMP-REC, moisture_id: MAT-HEAT-RESIN-MOISTURE-NOMINAL, postcure: PC80}
tubes:
  DT:
    count: 1                                    # 2 for paired stays (mass)
    mandrel: {shape: round, od: 36.0}           # or {shape: oval, width: 12, height: 24} (height = in-plane)
    plies: [[TW, 0], [TW, 45], [UD, 0, 3], [TW, 45], [TW, 0]]   # [material, angle, (count)]
```

## What it computes (method)

| Step | Method | Code |
|---|---|---|
| Ply properties | Taken from `calcs/materials/ply_model.py` for the scenario's temperature, moisture and post-cure. Low, nominal and high cases are each kept self-consistent. Density is converted from g/cm³ to g/mm³. | `calcs/laminate/materials.py` |
| Laminate | Q, Q̄, A/B/D and the effective wall moduli Ex = 1/(t·a11), Gxθ = 1/(t·a66). Woven fabric is modelled as one fabric ply with E1 = E2. Coupling flags are reported for unbalanced walls (A16), unsymmetric walls (B) and bend–twist coupling (D16). | `calcs/laminate/clt.py` |
| Section | Each ply is its own annulus (round tubes) or a constant-wall offset of the mandrel ellipse (ovals), with the geometry from `calcs/sections`. EI, GJ and EA are worked out two ways: smeared (Ex·I) and ply by ply (each ply's modulus inside the laminate times its own I). The **lower** of the two is used. The ply-by-ply value accounts for where each ply sits through the wall, and it is the thick-tube correction when R/t < 10. | `calcs/tube/section.py` |
| Strains | εx = N/EA ± M·r/EI and γ = ±T·r/GJ, using each ply's outer radius. Hoop strain comes from the wall's membrane compliance with zero hoop load. The strains are then rotated into each ply. All 8 corners of (N tension or compression) × (bending tension or compression side) × (±T) are checked. These corners bound every point around the circumference, because ply strain is linear in the loads and Tsai-Wu is convex. Residual thermal strain is not included. | `calcs/tube/checks.py` |
| Strain limits | ε_ult = min(cap, KDAM·X/E). γ12 = KDAM·S12/G12. UD transverse limit = KDAM·Y/E2. Fatigue limit = KFAT·ult. These are the formulas of the requirements file. With default settings the evaluator reproduces the `REQ-*-STRAIN-*` records, and warns if it does not. | `calcs/laminate/materials.py` |
| Tsai-Wu | Plane stress with F12* = −½√(F11F22). Reported as the strength ratio R: the load multiplier to first-ply failure, so MS = R − 1. | `clt.tsai_wu` |
| Shell buckling | Orthotropic Donnell model, minimised over the axial and circumferential wave numbers. The bending capacity uses the same critical resultant. Torsion uses the long-cylinder lower bound. Knock-downs follow NASA SP-8007 using the coefficients in `REQ-*-BUCKLING-KNOCKDOWN`. The interaction rule is N/Ncr + M/Mcr + (T/Tcr)² ≤ 1, solved for the load multiplier. | `calcs/tube/buckling.py` |
| Brazier | M_br = (2√2/9)·π·R·√(12·(1/a11)·D22), with the bending knock-down applied. | `buckling.brazier_moment` |
| Column | Euler buckling of the whole tube, pinned ends, over the centre-to-centre length. This is an **additional check that is not in the requirements**. | `buckling.euler_column` |
| Ovals | For buckling, R is the largest radius of curvature of the wall. For Brazier, R is the smallest radius of curvature. Torsion uses the Bredt shear flow. These are approximations. | |

**Safety factors by load kind.**
- Static cases use `FOS-STATIC` for strain and `FOS-BUCKLING` for buckling.
- Impact-screen cases use `FOS-IMPACT-SCREEN` for both.
- Fatigue cases use `FOS-FATIGUE` with the `_fat` limits, and `FOS-BUCKLING` for buckling.

## Validation (tests)

- **Textbook CLT.**
  - Kaw (2nd ed.), Examples 2.6–2.7: Q and Q̄ at 60° for T300/5208, reproduced to 0.1 %.
  - Tsai & Hahn: the T300/5208 invariants and the quasi-isotropic Ex and Gxy, reproduced to 0.2 %.
  - Both were quoted from memory because there was no web access. The verifier should confirm them against the books.
- **Library ply records.** The library's `MAT-PLY-*-ST-HWR-*` and `-RTD-*` records are reproduced for all three property cases.
- **Isotropic check.** A steel tube run through the same path reproduces the `calcs/sections` values of EI, GJ and EA exactly. Each gravel-01 benchmark's thinnest section reproduces `REQ-G01-*-STIFFNESS-FLOOR`.
- **Rock West tubes.** Run with typical prepreg properties, because Rock West does not publish theirs (output: `runs/R-008/scripts/output/rockwest-validation.txt`).
  - The 0/±30 chainstay matches within 5 % on Ex, Ey and Gxy.
  - The 45203 down tube matches within 5 % on Ex and Gxy.
  - Weights match within 4 %.
  - The ±45-heavy down tubes are 28–48 % off. No single ply property set fits all the tubes, so the recorded layups or ply thicknesses are the suspects. These cases are marked as expected failures (`xfail`).
- **Buckling formulas.** Each reduces exactly to its published isotropic form (Timoshenko & Gere; Brazier).

## Limits and known simplifications

- Tubes are uniform along their length. Butts, tapers, local reinforcement and joints are out of scope.
- Twill crimp and the other fabric effects come from the materials model. Fabric plies use fibre-direction limits in both directions.
- B coupling is ignored in the membrane and buckling formulas (it is flagged). Residual thermal strains are not included.
- The torsion-buckling and Brazier formulas for an orthotropic wall are our own generalisations of the isotropic ones. Each reduces exactly to the isotropic case. They still need verifier review.
- The oval-section buckling radii are conservative approximations.
