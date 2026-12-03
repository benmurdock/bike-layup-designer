# Brief V-005 — Blind verification of design temperatures and heat effects (R-004)

- **Role:** verifier
- **Gate:** G1
- **Checks:** R-004 (materials-researcher), commit eefc1b5
- **Working copy:** `/home/claude/worktrees/V-005`, branch `run/V-005-verifier`
- **Commit trailers:** `Agent-Role: verifier`, `Run: V-005`, `Gate: G1`

## What you are given
- `library/materials/heat-effects.yaml` (inputs, sources and claimed results)
- the `MAT-PLY-*-HWR-*` records in `library/materials/ply-estimates-wet-layup.yaml`
- existing merged material records and `library/verification/VER-002.md` for context

Not given: the author's `HEAT.md`, new code (`calcs/materials/solar_heating.py`, `generate_heat_effects.py`, changes to `knockdowns.py`/`ply_model.py`) or report. Do not open other branches, worktrees or `runs/R-004/`. After recording your own numbers you may read `library/materials/HEAT.md` from branch `run/R-004-materials-researcher` via `git show` to diagnose discrepancies; say so.

## What to check (priority order)
1. **Sources:** Hassanpour Table 2 moisture (4.496 % at 37.8 °C); Gibhardt wet Tg range and Tg definition; Le Guen humidity data; Hong & Karbhari 2022 (66 °C exposure, size of shear loss); McKague 1978 / NASA TM-84299 thermal spike; Q-Lab 102 °C panel; BIKE Magazin; Heshmati 2017; ASTM E1980 / D4803 reference values; Davis & Sakata.
2. **Solar heating model:** write your own steady-state energy balance for a thin-walled tube in sun (absorbed direct + diffuse + ground-reflected; radiation to sky and ground; forced and natural convection using standard correlations, e.g. Churchill-Bernstein / Hilpert and Churchill-Chu with air properties from a standard table). Reproduce the claimed crown temperatures for black and light finishes, parked and riding (1 m/s, 5 m/s), at 25–45 °C ambient, within 3 K; explain larger differences.
3. **Moisture and wet Tg:** recompute design and nominal moisture at 85 % RH from the cited data, wet Tg, operating limit and retention at 60 °C and 70 °C with your own implementation.
4. **Recommendation review:** is a 60 °C riding design temperature (light finish, ambient ≤ 40 °C) and a 70 °C unloaded survival temperature reasonable and conservative? Is the conclusion "LB2 is not shown adequate in summer sun" robust to reasonable changes in moisture and ambient, or does it depend on stacked worst cases?

## Output
`library/verification/VER-005.md`; scripts in `runs/V-005/scripts/`. Do not edit given files.

## Escalate
Any claimed temperature more than 3 K below your estimate (non-conservative); any source value that does not match.
