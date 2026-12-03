---
name: deadweight-test-protocol
description: How to design safe, low-cost tests with weight plates and simple fixtures — tube bending and torsion stiffness, proof loads, coupons and frame stiffness — with predictions and pass/fail limits. Use for any test plan in bike-layup-designer.
---

# Dead-Weight Test Protocol (v0, draft)

## Safety (always first in every procedure)
- Plates hang from a strap or rod with a catch strap or blocks set 25–50 mm below them, so nothing falls if a part fails.
- Never stand or put hands under a loaded specimen. Eye protection for anything that could break.
- Add load in steps; stop at the first unexpected sound or movement.

## Measurement
- Preferred: dial indicator (0.01 mm) on a magnetic base, reading at the load point. Alternative: a long pointer or a laser on a distant wall to amplify deflection; record the geometry.
- Weigh every plate and hanger; do not trust stamped weights.
- Measure specimen dimensions (OD, wall at both ends, span) with calipers before testing.

## Standard tests
1. **Cantilever bending stiffness (tube):** clamp one end rigidly (wooden V-blocks, not metal on bare carbon), hang load at a known span, measure tip deflection. EI = P·L³ / (3·δ). Correct for clamp compliance with a reference steel tube of known EI.
2. **Three-point bend (tube or coupon):** EI = P·L³ / (48·δ). Use saddles at the supports to avoid crushing.
3. **Torsion (tube):** clamp one end; lever arm on the other; hang load; measure rotation from deflection at a known radius. GJ = T·L / θ.
4. **Proof load:** load to the defined proof level, hold, unload; check return to zero and listen for cracking. Proof levels are set by the test engineer and approved at G4.
5. **Coupons from flat panels:** three-point flexure on strips to estimate flexural modulus and confirm the laminate is behaving as modelled.

## Every test record includes
Specimen ID · dimensions · mass · setup sketch · load steps · readings (load and unload) · computed result · predicted result with range · pass/fail · notes and photos.

## Limits
- Stiffness tests stay below 30 % of the predicted conservative failure load unless the procedure says otherwise.
- Linear load-deflection and return to zero (within 2 % of max deflection) are required for a valid stiffness result.
