# Brief R-007 — Per-tube requirements for gravel-01

- **Role:** chief-engineer
- **Gate:** G1
- **Working copy:** `/home/claude/worktrees/R-007`, branch `run/R-007-chief-engineer`
- **Commit trailers:** `Agent-Role: chief-engineer`, `Run: R-007`, `Gate: G1`

## Inputs (all merged and verified)
- Decisions: `decisions/DECISIONS.md` — especially D-003 (strain-limit primary check), D-008 (stiffness from framebuilders' metal tubes), D-014 (harder target when in doubt), D-016 (moduli for targets), D-018 (load additions), D-020 (heat as scenario input)
- Build: `builds/gravel-01/build.yaml`, `builds/gravel-01/requirements/placeholder-geometry.yaml`, `builds/gravel-01/requirements/loads-method.md` (Appendix A = tube load envelopes and fatigue ranges), `builds/gravel-01/gates/G1-open-items.md`
- Library: `library/benchmarks/*` (+ `library/verification/VER-001.md`), `library/standards/*`, `library/materials/*` (incl. `HEAT.md`, ply estimates and failure strains), verification reports VER-002…VER-005
- Calcs: `calcs/` (frame model, materials)

## Task
Write the per-tube requirements for TT, DT, ST, HT, CS, SS (and note BB shell / joints as interfaces handed to the joints specialist). For each tube:
1. **Stiffness targets** EI (both planes where relevant), GJ, EA, from a cited framebuilders' steel gravel/all-road tubeset appropriate to a ~75 kg, 173 cm rider. Choose the tubeset and justify it; per D-014 prefer the stiffer defensible choice. Compute section properties **in code** (add a frame-agnostic `calcs/sections/` module with tests, or a script in `runs/R-007/scripts/`) using D-016 moduli; account for butting by stating which section (thinnest centre section, conservative for targets? or butt?) and why.
2. **Strength design loads:** the governing axial, torque and bending values (and fatigue ranges with cycle counts) per tube from Appendix A, each referenced to its load case ID.
3. **Factor(s) of safety** for static/impact and fatigue cases, and the **design strain limit(s)** (D-003) per scenario. Propose values with cited basis (composites practice, bicycle industry practice, CMH-17 guidance, scatter of wet layup); these are decisions the owner approves at G1, so state them clearly as proposals.
4. **Stability and local requirements:** local/shell buckling, crushing/ovalization (clamps, impacts), minimum wall/outer impact ply rules.
5. **Geometry limits:** tube lengths and end angles from the working geometry; OD ranges compatible with a straight 1-1/8" head tube, T47 BB shell and typical gravel clearances (owner said tire/drivetrain specifics aren't needed — use typical values and flag them).
6. **Heat scenarios (D-020):** state requirements as scenario-dependent where allowables depend on temperature/moisture: default scenario (LB2, PC80, light finish, nominal moisture, 60 °C) and conservative (design moisture, 65 °C).
7. A **one-page plain-language summary** for the owner first: what each tube must do and why, the proposed safety factors and strain limits, and what is being asked of him.

Every requirement cites the IDs it derives from (REQ- records per the provenance skill). Also check consistency of units/IDs/conventions across the inputs and list any mismatches found.

## Required outputs
- `builds/gravel-01/requirements/tube-requirements.yaml` (REQ- records)
- `builds/gravel-01/requirements/TUBE-REQUIREMENTS.md` (plain-language summary first, then per-tube detail)
- section-property code with tests (frame-agnostic) or run scripts
- glossary additions proposed in your report (you own `docs/glossary.md` — you may add terms proposed in earlier reports: GEO- prefix exists; consider MOL, wet Tg, thermal spike, solar absorptance, riding design temperature, survival temperature, property case, kink-band compression, post-cure, ramp/soak, HDT)

## Escalate
- Any input inconsistency that changes a requirement by more than 10 %.
- If no defensible factor of safety can be proposed without test data.
