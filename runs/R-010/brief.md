# Brief R-010 — Python reference for the comparison method, data bundle and test vectors

- **Role:** tube-analyst · **Gate:** G2 · **Working copy:** `/home/claude/worktrees/R-010`, branch `run/R-010-tube-analyst` (based on your R-008 branch, so `calcs/laminate` is available)
- **Commit trailers:** `Agent-Role: tube-analyst`, `Run: R-010`, `Gate: G2`

## Context
Owner spec D-023 simplifies the product: compare carbon tube designs with steel road/MTB benchmark tubes. `docs/comparison-method.md` is the contract. A separate developer is writing the JavaScript engine from that same document (not from your code); your Python is the reference and your test vectors are how the two are checked against each other.

## Tasks
1. `calcs/compare/` — implement `docs/comparison-method.md` exactly (reuse `calcs/laminate` CLT where it matches the contract). Function `compare_design(design: dict, bundle: dict) -> dict` and `steel_benchmark(record) -> dict`. Pytest tests including hand-checkable cases (isotropic tube reproduces textbook EI/GJ and yield capacities; a [0]n tube's bending capacity equals ε1·EI/R; a [±45] tube's torque capacity sanity).
2. `calcs/compare/make_bundle.py` — generate `app/data/bundle.json` per the contract:
   - ply properties for TW and UD for each post-cure option (`PC40`, `PC60`, `PC80`; `RT-ONLY` listed as unavailable with reason) × condition (`RT`, `HOT` = 60 °C, nominal moisture via the R-004 heat model in `calcs/materials`) × case (low/nominal/high), with allowable strains; use the LB2 TDS column that matches each post-cure (this also resolves G1 item 11, PC60 vs PC80);
   - tube list with labels and typical lengths (from `builds/gravel-01/requirements/placeholder-geometry.yaml`, labelled as typical);
   - benchmark tubes from `library/benchmarks/steel-road-mtb.yaml` **if present on your branch** (a parallel run is producing it); otherwise from `library/benchmarks/metal-tubesets.yaml` with a `discipline` only where the record states it — leave the bundle generator able to re-run when the new file lands;
   - every benchmark's computed EI, GJ, EA, mass/m, My, Ty, Ny;
   - provenance: each value carries the library ID it came from.
   Keep the bundle small (< 200 KB).
3. `app/data/test-vectors.json` — at least 40 designs spanning tubes, angles, unbalanced layups, both materials, all post-cures, conditions and cases, design factors; with full expected outputs (all stiffnesses, mass, each capacity, governing ply/mode).
4. **Rock West validation (hidden from the tool):** run `compare` stiffness for the `BM-RWC-*` tubes with typical prepreg ply properties; write `runs/R-010/scripts/output/rockwest-validation.txt`. A parallel run is re-reading their layups; note that results may change when it lands.
5. Short doc `docs/compare-engine.md` (plain language first).

## Escalate
Anything in the contract that is ambiguous or wrong — write the issue and your proposed wording in your report rather than silently deviating.
