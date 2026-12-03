# Brief R-001 — Materials data and ply property estimates

- **Role:** materials-researcher
- **Gate:** G1
- **Build context:** gravel-01 (but outputs go in the reusable library)
- **Branch:** your isolated branch; commit with trailers `Agent-Role: materials-researcher`, `Run: R-001`, `Gate: G1`

## Objective
Establish the best-available properties for the owner's three products, and estimate cured ply properties for a hand wet-layup process, with honest uncertainty ranges.

## Products
1. Easy Composites **LB2 Epoxy Laminating Bio Resin** — https://www.easycomposites.us/LB2-epoxy-laminating-resin (find the TDS; note hardener options, cure and post-cure schedules, Tg, cured tensile/flexural properties, elongation, density, viscosity, pot life).
2. Easy Composites **200 g/m² 2x2 Twill 3k "Black Stuff" carbon fiber cloth** — https://www.easycomposites.us/200g-black-stuff-22-twill-3k-carbon-fiber-cloth (areal weight, weave, fiber type/brand/grade if stated, thread count, sizing, thickness).
3. TotalBoat **Unidirectional Weave Carbon Fiber Fabric, 9.4 oz** — https://www.totalboat.com/products/unidrectional-weave-carbon-fabric (areal weight, fiber type, how the UD is held together — weft threads, stitching, glass/poly tracer — and what fraction of fibers are not at 0°).

If a page cannot be fetched, search for the TDS elsewhere (manufacturer PDFs, distributor pages) and record where you found it.

## Process assumptions (owner has not confirmed — see builds/gravel-01/open-questions.md Q-06)
Hand wet layup, room-temperature cure with an optional post-cure per the resin TDS. Compaction is either (a) vacuum bag or (b) shrink tape / hand pressure only. Give fiber volume fraction ranges for both and state which you treat as nominal. Do not assume prepreg-level Vf.

## Required outputs
- `library/materials/lb2-resin.yaml`, `library/materials/ec-twill-200-3k.yaml`, `library/materials/totalboat-ud-9oz.yaml` — product data records.
- `library/materials/ply-estimates-wet-layup.yaml` — cured ply properties for (i) twill fabric ply and (ii) UD ply: E1, E2, G12, ν12, t_ply, density, and strengths Xt, Xc, Yt, Yc, S12 as low/nominal/high per compaction method, plus knockdowns used (crimp, voids, hot/wet at a stated temperature).
- `library/materials/forged-carbon-notes.yaml` — literature ranges for hand-molded chopped carbon/epoxy (modulus, tensile, compressive, shear strength, scatter), clearly marked `literature`. Brief only; the joints specialist will go deeper later.
- `library/materials/METHOD.md` — micromechanics equations used, sources, and why.
- `calcs/materials/` — Python code for the estimates, with pytest tests (including at least one published reference example).

Follow skill `provenance-and-units` exactly.

## Acceptance criteria
- Every value has id, units, status, confidence, source.
- Datasheet values are confirmed from the manufacturer's own document for that exact product.
- Estimates are reproducible by running the code; tests pass.
- Conservative choices are stated explicitly.

## Out of scope
Laminate/tube calculations (tube-analyst), joint design (joints-specialist).

## Escalate (note in report, do not resolve yourself)
- A product's fiber type cannot be identified.
- The resin's Tg is low enough that a black frame in summer sun could approach it.
- Anything suggesting a product is unsuitable for a structural application.
