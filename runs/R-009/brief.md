# Brief R-009 — Steel road and mountain-bike benchmark tubes; Rock West layup re-read

- **Role:** benchmark-researcher · **Gate:** G2 · **Working copy:** `/home/claude/worktrees/R-009`, branch `run/R-009-benchmark-researcher`
- **Commit trailers:** `Agent-Role: benchmark-researcher`, `Run: R-009`, `Gate: G2`

## Context
The owner's tool compares a carbon tube design with **steel tubes sold to framebuilders**, showing **road** tubes and **mountain-bike** tubes so he can aim between them (D-023). See `docs/comparison-method.md`.

## Task 1 — benchmark set (main deliverable)
For each tube type **TT, DT, ST, HT, CS, SS**, record at least **3 road** and **3 MTB** steel tubes (more if readily available; gravel/CX tubes may be added, tagged `gravel`), from framebuilder supply sources: Columbus (Spirit, Life, Zona, XCr, etc.), Reynolds (725/853/520), Dedacciai, Kaisei, Tange, framebuilder supply shops (Nova Cycles Supply, Framebuilder Supply, Ceeway, Bike Fabrications, etc.). Reuse rows already in `library/benchmarks/metal-tubesets.yaml` where they apply.
- Fields per tube: `id`, `tube_type`, `discipline` (road | mtb | gravel), maker, series, part number, OD (and oval dims for stays if oval — note; v1 compares round only, so also give the round-equivalent or the major/minor dims), wall at centre and at butts, butt lengths, length, steel grade, yield and ultimate strength (from the maker where stated; else `literature` with source), source URL + retrieval date, status, confidence.
- How the discipline is known: maker's label (catalogue section / tubeset name / "road", "MTB", "all-mountain") — record the evidence. Do not guess a discipline.
- Output: `library/benchmarks/steel-road-mtb.yaml` and a short coverage table in `library/benchmarks/README.md` (append a section).

## Task 2 — Rock West layup re-read (validation data, not shown in the tool)
`library/benchmarks/carbon-tubes.yaml` layups were read through a summarising fetch and do not reproduce the maker's stiffness values. For each `BM-RWC-*` tube, re-read the product page's layup/orientation tab as directly as you can (try several fetch prompts asking for the table verbatim; check related spec PDFs). Record corrected layups, ply counts, ply thicknesses or fibre grades if shown, with a note of what changed. Only change values you can confirm.

## Rules
Follow `provenance-and-units`. Internal units. Commit any conversion scripts to `runs/R-009/scripts/`.

## Escalate
A tube type with fewer than 2 road or 2 MTB tubes findable; conflicting dimensions between sources.
