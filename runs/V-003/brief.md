# Brief V-003 — Blind verification of load cases and tube loads (R-003)

- **Role:** verifier
- **Gate:** G1
- **Checks:** run R-003 (loads-analyst), commit b86a30a
- **Working copy:** `/home/claude/worktrees/V-003`, branch `run/V-003-verifier`
- **Commit trailers:** `Agent-Role: verifier`, `Run: V-003`, `Gate: G1`

## What you are given
- `library/standards/load-cases.yaml` — every load-case record with sources (inputs + claims)
- `builds/gravel-01/requirements/placeholder-geometry.yaml` — working geometry, assumed model sections (`model_sections`) and assumed build details (`model_inputs`)
- `runs/V-003/claimed-results.md` — the author's generated output (design basis, source comparisons, riding-case magnitudes, tube load envelopes, fatigue ranges)

You are **not** given the author's standards recommendation (`library/standards/README.md`), method note (`loads-method.md` §1–5) or code (`calcs/frame/`). Do not open other branches, worktrees or `runs/R-003/`. After you have recorded your own numbers in VER-003.md, you may read the README and method note from branch `run/R-003-loads-analyst` (`git show run/R-003-loads-analyst:<path>`) to diagnose discrepancies and to review the recommendation; say that you did so and which findings it affected.

## What to check (priority order)
1. **Load magnitudes vs sources.** Confirm every load case used in the design basis against its cited public source, especially: ASTM F2868 §5.1.1 horizontal fatigue (800 / 600 N, which direction is which, cycle counts), ISO 4210-6 racing and mountain values (pedalling, horizontal, vertical fatigue; falling mass and falling frame), TBIS 4210-6 stage values, fork and brake-mount values. Confirm status labels and that nothing missing was filled from memory.
2. **Riding loads.** Confirm the sprint pedal force derivation inputs (Gross 2017 torque, crank length basis), Coleman pedal force, saddle 1500 N, kerb-strike loads (TUHH), off-road wheel impacts (De Lorenzo & Hull), braking deceleration, and the rider masses used for scaling.
3. **Geometry.** Confirm the Trek Checkpoint SL 5 54 cm and Ritchey WCS fork numbers against their sources, and whether size 54 suits a 173 cm rider per Trek's own size guide.
4. **Independent tube loads.** Write your own frame model from scratch (a 2D in-plane frame model is acceptable for in-plane cases; use 3D only where needed). Using the geometry and model sections given, independently compute tube axial forces and bending moments for at least: the horizontal fatigue design-basis case (forward and rearward), the vertical fatigue case, and the saddle riding case. Compare with the claimed baseline values (state which claimed column/variant you compare against). If your boundary conditions must differ, explain why and whether the difference is expected.
5. **Pedalling case reasonableness.** Without the author's code, set up the ISO-style pedalling fatigue test as you understand it (supports, pedal force, chain/torque reaction) and compute down tube torque and bending; compare.
6. **Design basis logic.** For each test, is the selected value really the most demanding public value among the listed candidates? Is anything more demanding missing (e.g. EN 17406 categories, other labs)?
7. **Recommendation review** (only after your own numbers): is "design basis = most demanding public value across ISO racing/MTB, ASTM C2/C3, TBIS, plus riding checks, sensitivity ×1.3" a sound and clearly-explained basis for an endurance gravel frame for a 75 kg rider? Note any over- or under-conservatism.

Tolerances from skill `independent-verification`; for tube loads from different models, a difference within 10 % with the same sign and governing tube is acceptable — explain larger ones. Commit scripts to `runs/V-003/scripts/`.

## Output
- `builds/gravel-01/verification/VER-003.md`
- Do not edit the given files.

## Escalate
- Any design-basis value lower than a public value you found.
- Any tube load where your value exceeds the claimed envelope by more than 10 %.
- Any source that cannot be confirmed.
