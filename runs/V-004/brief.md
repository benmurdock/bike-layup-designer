# Brief V-004 — Blind verification of the new load cases (R-003 rework-1)

- **Role:** verifier
- **Gate:** G1
- **Checks:** R-003 rework-1, commit fb7e6e1
- **Working copy:** `/home/claude/worktrees/V-004`, branch `run/V-004-verifier`
- **Commit trailers:** `Agent-Role: verifier`, `Run: V-004`, `Gate: G1`

## What you are given
- `library/standards/load-cases.yaml` (updated) and `builds/gravel-01/requirements/placeholder-geometry.yaml`
- `runs/V-004/claimed-results.md` — the author's regenerated output (verbatim extract)
- `runs/V-003/scripts/` — the **previous verifier's** independent frame model (`vframe.py`, `run_cases.py` etc.). You may reuse and extend it; it was written without the author's code.
- `builds/gravel-01/verification/VER-003.md` — the previous verification.

You are **not** given the author's code, method note or rework report. Do not open other branches, worktrees or `runs/R-003/`.

## What to check
1. **New records vs sources:** `LC-TBIS-MTB-FORK-FAT-S2` (±700 N), `LC-TBIS-MTB-FMASS-S2-E` (92.3 J), TBIS Annex H (3700 N, 100 000 cycles; boundary conditions per the Annex text), EFBe 2500 N static pedal overload and its 26° angle, the De Lorenzo & Hull corrections (load ranges vs peaks; pages). Check status labels.
2. **Independent tube loads** for the new cases using your model: DB-REAR-TRI (rear axle pinned, free to rotate; front axle on roller; 3700 N down at BB), DB-PEDAL-OVERLOAD (2500 N; 26° and 45° crank; both rear-axle readings), DB-PEDAL fatigue with the pinned rear axle, DB-FORK-REACTION, DB-IMPACT-ENERGY (quasi-static energy method). Compare with the claimed governing values and fatigue ranges. Tolerance: within 10 %, same sign and governing tube; explain larger differences.
3. **Annex H applicability:** research whether TBIS/ISO intend the rear-triangle fatigue test for rigid composite frames or only suspension frames. Report what you find; do not change the decision (D-018 adopted it under the owner's harder-target rule).
4. **Fatigue-range pairing:** confirm ranges are only formed within one physical cycle (alternating pedals under the same fixture), not across alternative fixtures.

## Output
`builds/gravel-01/verification/VER-004.md`. Commit scripts to `runs/V-004/scripts/`. Do not edit the given files.

## Escalate
Any new-case tube load where your value exceeds the claimed governing value by more than 10 %; any source value that does not match.
