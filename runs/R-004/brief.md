# Brief R-004 — Design temperatures and heat effects for LB2 frames

- **Role:** materials-researcher
- **Gate:** G1
- **Working copy:** `/home/claude/worktrees/R-004`, branch `run/R-004-materials-researcher`
- **Commit trailers:** `Agent-Role: materials-researcher`, `Run: R-004`, `Gate: G1`

## Context
- Owner decisions (D-017 in progress): keep LB2; the 80 °C / 4 h post-cure is mandatory (owner will build an oven); the bike is **never ridden while hot from a car** and **never carried on a roof or hitch rack**. It may be stored unloaded in a parked car.
- R-001 (merged) gave wet Tg ≈ 84 °C and operating limit ≈ 56 °C after the 80 °C post-cure, using 1.5 % resin moisture. VER-002 (merged, `library/verification/VER-002.md`) recommended 70 °C for frames parked in sun/cars and flagged that 2–3 % moisture is common for amine epoxies.
- Proposal to test: split the heat requirement into (1) a **riding design temperature** (structure must meet all strength requirements with margin) and (2) an **unloaded survival temperature** (no permanent damage; full strength need not be available at that temperature).

## Tasks
1. **Reversibility.** With sources, establish whether stiffness and strength lost to heat below Tg are recovered on cooling for epoxy/carbon laminates, and under what conditions they are not (sustained load while hot → creep; approaching Tg; thermal cycling; moisture; residual stresses at bonded metal inserts such as a steel BB shell). Quantify where possible.
2. **Riding temperature.** Research measured or modelled temperatures of dark (black) composite or painted tubes/frames/components in direct summer sun while riding (moving air) and while briefly parked outdoors (e.g. café stop). Sources: solar-heating of black surfaces (ASTM D4803 and similar), bicycle/motorcycle/automotive exterior component data, wind-cooling. Recommend a riding design temperature with reasoning.
3. **Unloaded survival temperature.** Confirm car-interior and in-car surface temperatures; recommend a survival temperature and the margin needed below dry Tg onset (100 °C for 80 °C post-cure) to avoid permanent effects in an unloaded frame.
4. **Moisture.** Research LB2-type amine epoxies' equilibrium moisture uptake; apply owner rule D-014 (choose the more demanding defensible value); recompute wet Tg, operating limit and retention at the recommended riding temperature using the existing `calcs/materials/` code (extend it; keep tests passing).
5. **Paint/colour.** Briefly: how much a light-coloured or clear UV-protective finish reduces peak temperature versus black, with sources.
6. **Output a recommendation table:** riding design temperature; survival temperature; resulting design property retention; any owner rules (e.g. storage) needed.

## Required outputs
- `library/materials/heat-effects.yaml` (records with provenance)
- `library/materials/HEAT.md` (plain-language summary first, then detail)
- updates to `calcs/materials/` and its tests if you extend the hot/wet calculation; regenerate any affected records in `library/materials/ply-estimates-wet-layup.yaml` **only** as an additional hot/wet case at the recommended riding temperature (do not overwrite existing records).

## Escalate
- If the recommended riding design temperature exceeds the operating limit after the 80 °C post-cure.
- If evidence suggests unloaded storage at car temperatures could cause permanent damage to this construction.
