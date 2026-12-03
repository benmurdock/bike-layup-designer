# Brief R-006 — Higher-temperature resin options for a hand-laminated frame

- **Role:** materials-researcher
- **Gate:** G1
- **Working copy:** `/home/claude/worktrees/R-006`, branch `run/R-006-materials-researcher`
- **Commit trailers:** `Agent-Role: materials-researcher`, `Run: R-006`, `Gate: G1`

## Context
R-004 (`runs/R-004/report.md` on main is NOT available to you; key facts here) found that LB2, even after its best 80 °C post-cure, has an estimated wet Tg of 63–73 °C and an operating limit (wet Tg − 28 °C) of 35–45 °C, while a light-painted frame parked in summer sun reaches ~50–60 °C and a car interior ~70 °C. A resin with a substantially higher (wet) Tg is the cleanest fix. The owner does wet layup by hand on a mandrel with heat-shrink tape compaction, has no oven yet (one is being designed; a home-built insulated box with polyiso rated 121 °C is the current concept), and buys from hobby/prosumer suppliers (Easy Composites US, TotalBoat, etc.).

## Tasks
1. Identify 3–6 commercially available **laminating epoxy systems suitable for hand wet layup** (workable viscosity and pot life at room temperature) that reach a **dry Tg ≥ ~120 °C** after a post-cure, from suppliers a hobbyist in the US can buy from (e.g. Easy Composites high-temperature systems, PRO-SET, West System, Gurit, Sicomin, Kinetix/ACP, Fibreglast, Composite Envisions, Rock West). Include at least one option whose required post-cure is ≤ 100 °C if any exists.
2. For each: exact product name, datasheet link, mix ratio, viscosity, pot life/gel time, room-temperature cure, **required post-cure schedule (temperatures, times, ramps)**, Tg by schedule (and method: DMA/DSC, onset/peak), any published wet Tg or moisture uptake, tensile/flexural properties and elongation, price per kg, availability, and whether it is suitable for pre-cure at room temperature followed by a freestanding (out-of-mold) post-cure.
3. For each, compute with the existing code (`calcs/materials/`, see `library/materials/heat-effects.yaml` and `knockdowns.py`) the estimated wet Tg and operating limit using the same moisture assumptions as LB2 (design and nominal), and compare with a 60 °C riding design temperature and 70 °C unloaded survival temperature.
4. Note the **oven implications**: the maximum post-cure temperature each needs, and whether a polyiso box rated 121 °C would suffice (with margin), or what insulation would be needed instead.
5. Note shrink-tape interaction (does the resin's pre-cure window allow tape compaction before gel?) and compatibility with forged-carbon lugs and bonding to steel.
6. Recommend a ranked shortlist with plain-language reasons.

## Required outputs
- `library/materials/resin-options-high-tg.yaml` (records with provenance)
- `library/materials/RESIN-OPTIONS.md` (plain-language comparison table first, then detail)
- calculation scripts in `runs/R-006/scripts/` or extensions to `calcs/materials/` with tests (keep `pytest calcs` passing)

## Escalate
- If no hand-laminating epoxy reaches the needed Tg with a post-cure a home oven can achieve.
