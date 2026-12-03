# Brief V-006 — Verification of alternative resin records (R-006)

- **Role:** verifier
- **Gate:** G1 (tool library data)
- **Checks:** R-006, commit 50a6d44
- **Working copy:** `/home/claude/worktrees/V-006`, branch `run/V-006-verifier`
- **Commit trailers:** `Agent-Role: verifier`, `Run: V-006`, `Gate: G1`

## Given
`library/materials/resin-options-high-tg.yaml` (records and generated results). Not given: author's code, notes or report; do not open other branches, worktrees or `runs/R-006/`.

## Check (priority order; keep this run short and focused)
1. **PRO-SET HTP-182/HTP-286 datasheet:** find the TDS yourself and confirm mix ratio, viscosity, gel time, cure/post-cure schedule (12 h at 135 °C, ramp ≤ 12 °F/h), Tg (DMA/DSC), and neat tensile vs flexural strength (author suspects 104 / 62 MPa were swapped by a text extractor).
2. **Araldite LY 5052 / Aradur 5052 TDS:** confirm the Tg-by-schedule table (especially 4 h at 100 °C → 118–124 °C onset; 8 h at 80 °C), mechanical properties, gel time and viscosity.
3. **Easy Composites EL160 TDS:** confirm neat tensile 20–25 MPa and elongation 1–2 %, required post-cure, Tg.
4. **Wet Tg / MOL arithmetic:** with your own code (Chamis wet-Tg as used for LB2 in `library/materials/heat-effects.yaml`, which you may read), recompute the `MAT-RESOPT-HEAT-*` results.
5. Status labels and conservative choices.

## Output
`library/verification/VER-006.md`; scripts in `runs/V-006/scripts/`. Do not edit the given file.
