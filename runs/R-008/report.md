# R-008 Raw report (as returned by tube-analyst; verbatim except the 30-line printed example, which is committed in full at runs/R-008/scripts/output/example-01-SC-DEFAULT.txt on the branch)

## Report — R-008 (tube-analyst, Gate G2): tube evaluator engine

**Commit:** `7065459` on branch `run/R-008-tube-analyst`. `python3 -m pytest calcs`: 202 passed, 7 xfailed (expected Rock West mismatches, Escalation 2).

### Escalations
1. **Safety: the "low" property case is not the worst case for buckling.** Low case = lowest fibre content = thickest plies. Wall buckling, Brazier and some stiffnesses (CS GJ; SS EI/GJ) are worst in the **high** case (thinnest wall). Example: CS shell buckling MS +0.35 low vs **−0.19 (FAIL)** high; HT +0.69 → +0.06 (`example-01-case-ranking.txt`). Evaluator defaults to `envelope` (low, nominal, high, worst per check). Decision needed: reword `REQ-G01-*-STRENGTH`/`-BUCKLING`, or CTO confirms envelope default.
2. **Rock West validation > 5 % off for 7 of 9 tubes with maker values; cause partly explained.** CLT reproduces textbook cases (0.1–0.2 %). With AS4/3501-6 properties only BM-RWC-45234 (Ex/Ey/Gxy 0.989/1.034/0.955) and BM-RWC-45203 (Ex, Gxy within 5 %; Ey 1.18; already flagged doubtful) match. Weights within 4 % for all all-carbon tubes with weights. ±45-heavy DTs (45265, 45242, 45274, 45277, 45276) 38–48 % above maker Ex; 46679 0.885; 45246 1.11. Best-fit single UD property set still leaves up to 28 % error (ν12 at lower bound) → suspect recorded layups/ply thicknesses (read through summariser). Recommend benchmark researcher re-read layup tabs directly.
3. **Requirements file holds some inputs only as prose** (heat scenarios; load-case kind parsed from notes prefix; buckling knock-down formula string; "pair of stays"; benchmark section geometry in notes). Evaluator uses machine-readable scenario definitions copied from `runs/R-007/scripts/make_requirements.py` (read, though not a listed input; cited by the requirements file). Default strain limits reproduce every `REQ-G01-STRAIN-*` (tested). Recommend structured fields: `scenarios.<id>.{temp_id, moisture_id, postcure}`, `kind:`, knock-down coefficients, `count:`.
4. **Added check not in requirements: Euler column buckling (pinned ends, no knock-down).** Example SS fails it (MS −0.46 under 1.5 × DB-PEDAL-OVERLOAD compression). Propose adding to `REQ-*-BUCKLING`.
5. **Example design fails everything strength-related by ~10–30× (MS ≈ −0.95), and most stiffness targets.** GJ 13–26 % of target (low G12 at 60 °C wet). Matches R-007 G4 feasibility. Trial tube/panel (Q-13) remains highest-value next step.

### Summary
Frame-agnostic tube evaluator: CLT; ply properties by library ID × heat scenario × property case; round and oval laminated sections; ply-strain (primary), Tsai-Wu (secondary), shell buckling, Brazier, column and wall-rule checks against every load case in the build's requirements file; stiffness vs targets, floors and steel benchmark; mass vs benchmark. Entry point `evaluate(build_id, design_file, scenario=..., overrides=...)` + CLI; defaults from requirements file; overrides reported. Whole frame (6 tubes × 16 load cases × 3 property cases) in 0.13 s warm / 0.32 s cold. Example design `DES-G01-EXAMPLE-01`, tests, docs, printouts.

### Files written
`calcs/laminate/{clt,materials,__init__}.py` + tests (`test_clt.py`, `test_materials_layer.py`, `conftest.py`, `data/reference-cases.yaml`); `calcs/tube/{section,checks,buckling,requirements,design,evaluate,validation,__init__}.py` + tests (`test_tube_section.py`, `test_tube_buckling.py`, `test_tube_validation.py`, `test_evaluate.py`, `conftest.py`); `builds/gravel-01/designs/example-01.yaml`; `docs/tube-evaluator.md`; `runs/R-008/scripts/{run_example,rockwest_validation}.py`; `runs/R-008/scripts/output/` (example-01 SC-DEFAULT txt/json, SC-CONS-60, SC-RT, SC-CONS-65, sensitivity, case-ranking; rockwest-validation.txt).

API: `evaluate(build_id, design_file, scenario="SC-DEFAULT", overrides=None, root=REPO_ROOT, tubes=None) -> dict`. Overrides: `fos_static`, `fos_impact`, `fos_fatigue`, `fos_buckling`, `kdam`, `kfat`, `strain_cap`, `property_case` (envelope|low|nominal|high), `load_factor`, `knockdown`, `tsai_wu`, `scenario_definition`.

### Key results
- Validation: Kaw Q/Q̄ at 60° (T300/5208) 0.1 %; Tsai invariants and quasi-isotropic Ex 69.7 GPa 0.2 %; library MAT-PLY records reproduced; steel tube via same path reproduces `calcs/sections` EI/GJ/EA exactly and `REQ-G01-*-STIFFNESS-FLOOR` within 0.1 %; buckling formulas reduce exactly to isotropic forms.
- Example `DES-G01-EXAMPLE-01`, SC-DEFAULT, envelope: every tube FAILS; frame tube mass 1016 g. Governing STRAIN-ULT MS: TT −0.967 (DB-IMPACT-ENERGY), DT −0.967 (DB-IMPACT-ENERGY), ST −0.946 (DB-PEDAL-OVERLOAD), HT −0.956, CS −0.954, SS −0.962. EI/target: TT 0.66, DT 0.88, ST 0.68, HT 0.27, CS 0.41, SS 0.29; GJ/target 0.13–0.26. CS shell buckling −0.19 (high); SS column −0.46; HT minimum wall misses by 0.03 % (high case). Example: TT ply 6 eps1 −16243 µε vs 535 µε limit.
- Sensitivity: SC-RT best governing margin −0.70; SC-CONS-60 worse than SC-DEFAULT; SC-CONS-65 no allowable; ×1.3 loads scale margins as (1+MS)/1.3 (tested).

### Assumptions
Example is balanced/symmetric, not optimised; HT bores and SS bend not modelled. Strains: εx, γ at each ply's outer radius; hoop from membrane compliance with zero hoop load; 8 load corners; no residual thermal strain; B coupling neglected for closed wall but flagged. Stiffness: lower of smeared and ply-by-ply (thick-tube correction for R/t < 10; most example tubes R/t 3–9); uniform tubes. Buckling: orthotropic Donnell (n ∈ {0, 4..}); torsion long-cylinder lower bound; orthotropic torsion and Brazier forms are generalisations reducing to isotropic; ovals use largest radius for buckling, smallest for Brazier; SP-8007 φ = √(R/t)/16. Wall-minimum uses thinnest case; mass uses heaviest case. Textbook values quoted from memory (no web); E-glass scrim properties assumed.

### Open questions
Q1 envelope as requirement rule; Q2 Euler buckling in REQ-*-BUCKLING and end fixity; Q3 structured requirement fields; Q4 re-read Rock West layups. Glossary proposals: property-case envelope; ply-by-ply stiffness; strength ratio (Tsai-Wu); load corner.

### Verifier first
1. `calcs/tube/buckling.py` (Donnell, orthotropic torsion and Brazier). 2. Envelope logic in `evaluate.py::evaluate_tube` and low-vs-high reversal. 3. `checks.py::strength` corner and limit-sign selection. 4. Kaw/Tsai reference values. 5. Rock West diagnostic.

---
## CTO check (2026-12-03 ~21:45 ET)
`pytest calcs` on branch: 202 passed, 7 xfailed. CLI runs. Cross-check with R-007 `steel_calibration.txt`: the proven steel benchmark tubes reach 2.5–3.2× yield under DB-FMASS/DB-IMPACT-ENERGY and up to 2.18× under DB-PEDAL-OVERLOAD — the requirement method (impact/overload screens treated as elastic strength cases) is miscalibrated against proven frames. Raised to owner as a methodology decision. Envelope default accepted by CTO (conservative). Euler column check accepted as an extra check. Blind verification of the engine: V-007.
