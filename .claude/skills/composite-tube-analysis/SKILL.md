---
name: composite-tube-analysis
description: Step-by-step procedure for turning ply properties and a layup into tube stiffness (EI, GJ, EA), strength margins and buckling checks, with sanity limits. Use for any laminate or tube calculation in bike-layup-designer.
---

# Composite Tube Analysis (v0, draft)

All steps are implemented in `calcs/` with unit tests. Never do them by hand in prose.

## 1. Ply properties
Inputs by ID: E1, E2, G12, ν12, t_ply, Xt, Xc, Yt, Yc, S12. Run every check at the **low** end of strength and stiffness ranges (and report nominal for comparison).
- Woven fabric (twill): model as one fabric ply with its own E1 ≈ E2 properties when fabric data exist; otherwise as a 0/90 pair of UD sub-plies each half the fabric thickness, with a documented crimp knockdown on fiber-direction stiffness and compressive strength.

## 2. Laminate (CLT)
- Build Q for each ply, rotate to Q̄ at its angle, assemble A, B, D by thickness.
- Thin-wall assumption: treat the tube wall as a flat laminate when mean radius / wall thickness ≥ 10. Below that, flag and use a thick-tube correction.
- If B ≠ 0 (unsymmetric) or A16, A26 ≠ 0 (unbalanced), report the coupling; do not ignore it silently.

## 3. Effective wall moduli
With a = A⁻¹ and total thickness t: Ex = 1 / (t·a11), Gxθ = 1 / (t·a66).

## 4. Tube section properties
Do, Di = outer and inner diameter.
- I = π(Do⁴ − Di⁴)/64, J = π(Do⁴ − Di⁴)/32, Area = π(Do² − Di²)/4
- EI = Ex·I, GJ = Gxθ·J, EA = Ex·Area
- Oval or shaped sections: compute I and J numerically from the section; state the method.

## 5. Strength
- From tube loads (N, My, Mz, T), compute wall membrane strains at the critical points around the circumference, rotate to each ply, and check:
  - **Primary:** ply strains against the design strain limit (D-003).
  - **Secondary:** Tsai-Wu failure index per ply.
- Report the governing load case, location and ply for every check.

## 6. Stability and local effects
- Local shell buckling under bending and axial compression, with an imperfection knockdown (e.g. NASA SP-8007 style); torsional buckling.
- Ovalization/crush from clamps and point loads; Brazier effect for thin walls in bending.

## 7. Sanity limits (fail the run if violated)
- E2 ≤ Ex ≤ E1; Gxθ is maximised by ±45 plies.
- A layup of only 0° plies has Gxθ ≈ G12.
- Quasi-isotropic carbon/epoxy Ex roughly 0.3–0.4 × E1.
- Mass = density × Area × length must match the layup areal weights within 5 %.

## 8. Reference cases (tests)
Unit tests must include at least one published CLT textbook example and one commercial tube with a published layup and stated stiffness or weight.
