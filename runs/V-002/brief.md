# Brief V-002 — Blind verification of material data and ply estimates (R-001)

- **Role:** verifier
- **Gate:** G1
- **Checks:** run R-001 (materials-researcher), commit 4fc36b9
- **Working copy:** `/home/claude/worktrees/V-002`, branch `run/V-002-verifier`
- **Commit trailers:** `Agent-Role: verifier`, `Run: V-002`, `Gate: G1`

## What you are given
Only these data files, copied from the author's branch:
- `library/materials/lb2-resin.yaml`
- `library/materials/ec-twill-200-3k.yaml`
- `library/materials/totalboat-ud-9oz.yaml`
- `library/materials/ply-estimates-wet-layup.yaml` (inputs and claimed results)
- `library/materials/forged-carbon-notes.yaml`

You are **not** given the author's method note (METHOD.md), code (`calcs/materials/`) or report. Do not open other branches, worktrees, or `runs/R-001/`. After you have recorded your own numbers in VER-002.md you may read `library/materials/METHOD.md` from branch `run/R-001-materials-researcher` (via `git show run/R-001-materials-researcher:library/materials/METHOD.md`) only to diagnose discrepancies; say in your report that you did so and which findings it affected.

## What to check (priority order)
1. **LB2 datasheet transcription.** Find the LB2 TDS yourself and confirm every `datasheet` value in `lb2-resin.yaml`, especially Tg by post-cure schedule, cure/post-cure schedules, working times (pot life, gel, demould), tensile/flexural properties, elongation, density.
2. **Fabric product data.** Confirm the twill and UD records against the product pages: areal weight, weave, tow size, fibre class/properties, thickness; status labels.
3. **Hot/wet temperature model.** Independently research how wet Tg and hot/wet property retention are estimated for epoxy composites (e.g. Chamis model, NASA reports, CMH-17 guidance on material operating limit = wet Tg − 28 °C / 50 °F). Recompute the wet Tg, operating limits and retention factors for the three post-cure cases with your own code. Also independently research realistic peak temperatures of a black bicycle frame/component in sun and in a parked car, and state what design temperature you would recommend.
4. **Ply estimates.** Write your own micromechanics code from scratch (rule of mixtures for E1; a published model such as Halpin-Tsai or Chamis for E2 and G12; your own choice of strength models). Using the input values stated in `ply-estimates-wet-layup.yaml` (Vf, voids, fibre and resin properties), recompute the claimed results for the twill and UD plies at low/nominal/high, room-temperature dry and hot/wet. Where your model differs from theirs by design, say so and judge whether the difference is within the spread of accepted methods.
5. **Plausibility.** Compare the claimed ply properties with independent published data for wet-layup / hand-laminated carbon-epoxy (twill and UD) at similar fibre volume fractions. Are the low cases implausibly low, nominal plausible, highs plausibly attainable with shrink-tape compaction? Is the assumed fibre volume fraction and void content range for wet layup + shrink tape supported by any published or practitioner data you can find?
6. **Shrink-tape process.** Independently research heating shrink tape over uncured room-temperature epoxy (practitioner guides, tape manufacturer instructions), and whether the concerns (resin thinning/drainage, accelerated gel, exotherm, consolidation timing) are real.
7. **Status labels and conservatism** per skill `independent-verification`.

Tolerances from the skill. Commit scripts to `runs/V-002/scripts/`.

## Output
- `library/verification/VER-002.md`
- Do not edit the data files.

## Escalate
- Any datasheet value that does not match the TDS.
- Any claimed property higher than your independent estimate by more than the tolerance (non-conservative).
- A recommended design temperature above what the resin can support with its best post-cure.
