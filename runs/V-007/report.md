# V-007 Raw report (verbatim, as returned by verifier, model sonnet)

**Overall result: PASS WITH NOTES.** Commit 3066871 on run/V-007-verifier. The one out-of-tolerance item is on the safe side. I found no non-conservative engine result.

**Scope.** Narrowed per the CTO message to items 1, 2, 4, 5, 7 and the `property_case` override. NOT checked: item 3 (load-case strain checks) and item 6 (the other overrides). Because item 3 was dropped, the corner/sign logic and the true worst point around the circumference are unverified.

**Summary**
- Own implementation from textbook equations, committed before opening the author's code or docs; compared against `calcs.laminate` and `calcs.tube` at SC-RT.
- CLT matches to rounding error ([0]₈, [±45]₂s, [0/±45/90]s; A, D, Ex, Ey, Gxy, νxy, Q̄, Q16 sign).
- DT section (round) and CS section (oval ellipse, Bredt GJ) agree within 2 % for smeared EI/GJ/EA and mass, all three property cases.
- Shell axial Ncr within 1 % (axisymmetric Donnell + SP-8007 vs author's (m,n) minimisation, same governing mode). Brazier within 0.7 %, Euler within 0.9 %.
- Envelope logic genuine: lowest margin per check across low/nominal/high; high case really governs buckling and Brazier (thinner wall lowers D). `property_case` override correct.
- Kaw Q and Q̄(60) confirmed against a published worked example online; other reference values recomputed only.

**Files written**
- `builds/gravel-01/verification/VER-007.md`
- `runs/V-007/scripts/`: `vref.py`, `run_ref.py`, `vref_results.json`, `compare.py`, `compare_out.json`, `refcases.py`

**Key results**
| Item | Verifier | Engine | Diff | Result |
|---|---|---|---|---|
| DT smeared EI, low case | 3.308e9 N·mm² | 3.296e9 | -0.4 % | PASS |
| DT smeared GJ, low case | 7.635e8 | 7.509e8 | -1.7 % | PASS, see F1 |
| Shell Mcr (bending), DT/TT/SS low | 7.27e6 / 3.85e6 / 1.13e6 N·mm | 6.68e6 / 3.51e6 / 9.9e5 | -6 % to -13 % | DISCREPANCY, safe side, see F3 |
- Reference cases: Kaw Q and Q̄(60) and Tsai-Hahn U1/U4/U5/E_QI (69676) agree within 0.05 %.

**Findings**
- **F1 (conservative).** At SC-RT low case engine ply G12 = 1545 MPa and UD E2 = 4134 MPa vs library RTD 1628 and 4321 (~-5 %). SC-RT goes through the HWR path with retention 1.0, which does not reproduce the RTD records; causes ~-1.6 % GJ differences. Materials role should explain.
- **F2.** Engine "ply-by-ply" stiffness is the compatible definition (sums exactly to smeared); between verifier's two cruder variants (±3.8 %). Smeared and ply-by-ply within 0.3 %; engine uses lower. Accepted.
- **F3.** Engine Mcr lower because it uses outer-surface bending strain (verifier used mid-wall). Safer reading; largest gap at thickest-walled, lowest R/t tube (SS, -12.7 %).
- **F4.** Brazier defensible: M = (2√2/9)πR√(12·(1/a11)·D22) = K·r·√(Ex·t·D22), K = 3.42; literature uses 3.42, π or 4.22 with A11 → author's form lowest, conservative. Torsion defensible but not independently verified: isotropic limit reproduces Timoshenko & Gere 0.716·E·(t/D)^1.5 at ν = 0.3; orthotropic form D22^¾·(1/a11)^¼ reasonable, no published orthotropic source found.
- **F5.** Example tubes R/t 3–9 (< 10): thin-wall CLT and Donnell outside usual validity; classical loads large (Ncr ~3–7e5 N), so not decisive; treat shell results as screening values.

**Assumptions:** ply data from `MAT-PLY-*-ST-RTD-*`; oval CS as ellipse with wall offset outward (same as engine); Euler pinned-pinned (K = 1).

**Open questions:** cause of F1; acceptability of orthotropic torsion generalisation as lower-bound screen.

**Confidence:** high for CLT, section stiffness, mass, Donnell/Brazier/Euler, envelope. Tsai-Hahn values recomputed only; `REF-PREPREG-AS4-3501-6`, `REF-EGLASS-WOVEN-SCRIM` not source-checked. Oval CS Mcr and torsion not checked. Check F1 first.

**Escalations:** none blocking. Flag F1 and unsourced orthotropic torsion (F4) for expert review. Item 3 dropped → strength-check logic unverified if ever used for gate decisions.

---
## CTO note (2026-12-03 ~22:40 ET)
Scope narrowed after D-023 (load-case checks no longer part of the tool). F1 passed to R-010 for the bundle's RT condition (with a test against RTD records). The comparison method's strength capacity (docs/comparison-method.md) will be verified separately through the Python/JS test-vector cross-check plus a review run.
