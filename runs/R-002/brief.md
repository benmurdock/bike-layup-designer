# Brief R-002 — Benchmark tubes and frame stiffness data

- **Role:** benchmark-researcher
- **Gate:** G1
- **Build context:** gravel-01 (outputs are reusable library data)
- **Branch:** your isolated branch; commit with trailers `Agent-Role: benchmark-researcher`, `Run: R-002`, `Gate: G1`

## Objective
Collect sourced reference data that will anchor per-tube stiffness targets and validate our laminate calculations.

## Required content
1. **Metal tubesets for gravel / all-road frames** (at least 3 steel, 1–2 titanium, optionally 1 aluminium), from manufacturer catalogues where possible (e.g. Columbus, Reynolds, Dedacciai, Kaisei, Tange; titanium suppliers). For each tube type (TT, DT, ST, CS, SS, HT): OD, wall thicknesses at butts and centre, butt lengths, tube length, material grade. Prefer tubes specifically marketed for gravel, cyclocross, touring or all-road use; note the rider-weight guidance if the maker gives any.
2. **Material properties** for each metal grade: E, G (or ν), yield and ultimate strength, fatigue/endurance data if published, density.
3. **Commercial carbon bicycle tubes with published layups** (e.g. Rock West Composites bicycle tubes — their product pages show a layup orientation tab; others if found): OD, ID, wall, length, layup sequence, fiber grade, mass. These are our validation cases.
4. **Frame stiffness data** for gravel and road frames (steel, titanium, carbon): bottom bracket lateral stiffness, head tube / steering stiffness, vertical compliance at saddle, with the test method and loads for each source (methods differ between labs and magazines).

## Required outputs
- `library/benchmarks/metal-tubesets.yaml`
- `library/benchmarks/metal-grades.yaml`
- `library/benchmarks/carbon-tubes.yaml`
- `library/benchmarks/frame-stiffness.yaml`
- `library/benchmarks/README.md` — what's in each file, coverage gaps.

Follow skill `provenance-and-units`. Do **not** compute EI/GJ; record dimensions and properties only.

## Acceptance criteria
- Every entry cites a source with retrieval date; manufacturer sources preferred.
- Each test-method difference in frame stiffness data is recorded.
- Gaps are listed honestly.

## Out of scope
Choosing targets (chief-engineer), computing section properties (tube-analyst).

## Escalate
- Conflicting dimensions for the same tube from different sources.
- No usable gravel-specific tubeset data.
