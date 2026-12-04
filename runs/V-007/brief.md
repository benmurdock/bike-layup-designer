# Brief V-007 — Blind verification of the tube evaluator engine (R-008)

- **Role:** verifier · **Gate:** G2 · **Checks:** R-008 @ 7065459
- **Working copy:** `/home/claude/worktrees/V-007`, branch `run/V-007-verifier` (a copy of the R-008 branch with the author's code **present**, because you are checking an implementation)
- **Commit trailers:** `Agent-Role: verifier`, `Run: V-007`, `Gate: G2`

## Independence for a code check
Do not read `runs/R-008/` (the author's report and scripts) or `docs/tube-evaluator.md` until you have recorded your own reference numbers. For each item below, **first write your own independent implementation** in `runs/V-007/scripts/` (from textbook equations, not by reading the author's functions), compute the reference values, commit them, and only then compare with the author's code by calling its public API (`calcs.laminate`, `calcs.tube.evaluate`). You may read the author's source after that to diagnose differences.

## Check (priority order)
1. **CLT:** your own Q, Q̄, A/B/D, Ex, Gxθ for three layups (e.g. [0]₈, [±45]₂s, quasi-isotropic [0/±45/90]s) with given ply properties; compare with `calcs.laminate`.
2. **Laminated tube section:** your own EI, GJ, EA, mass for a round tube (mandrel 36 mm, layup of the DT in `builds/gravel-01/designs/example-01.yaml`) via (a) smeared and (b) ply-by-ply; and for the oval CS; compare.
3. **Strength checks:** for the DT under one static case (e.g. DB-PEDAL-OVERLOAD governing loads from the requirements file) compute ply strains at the critical points yourself and the margin against the scenario's strain limit; compare with the engine's reported margin, governing point and ply. Confirm the corner/sign logic covers the true worst point around the circumference (check with a fine angular sweep).
4. **Buckling:** independently implement isotropic and orthotropic axial/bending shell buckling (Donnell / SP-8007 knock-down), torsional buckling (long cylinder), Brazier, and Euler column; compare with the engine for the TT, CS (oval) and SS of the example. Specifically assess whether the author's orthotropic torsion and Brazier generalisations are standard or defensible.
5. **Envelope logic:** confirm the engine really takes the worst of low/nominal/high per check, and that the high case governing buckling is genuine.
6. **Overrides:** spot-check that `fos_static`, `kdam`, `property_case`, `load_factor`, `scenario` change results as expected.
7. Reference values in `calcs/laminate/tests/data/reference-cases.yaml` (quoted from memory by the author): confirm against textbooks or other sources via WebSearch/WebFetch where possible.

## Output
`builds/gravel-01/verification/VER-007.md` (table per skill `independent-verification`, tolerances: stiffness 2 %, strains/margins 5 %); scripts in `runs/V-007/scripts/`. Do not modify the author's code.

## Escalate
Any engine result that is non-conservative by more than tolerance; any check whose method is not defensible.
