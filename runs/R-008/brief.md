# Brief R-008 — Tube evaluator: layup + diameter → properties and pass/fail against requirements

- **Role:** tube-analyst
- **Gate:** G2 (core tool engine)
- **Working copy:** `/home/claude/worktrees/R-008`, branch `run/R-008-tube-analyst` (based on R-007, so `calcs/sections/` and `builds/gravel-01/requirements/tube-requirements.yaml` are present)
- **Commit trailers:** `Agent-Role: tube-analyst`, `Run: R-008`, `Gate: G2`

## Why
This is the core of the owner's product: a tool to evaluate candidate **layup schedules and tube diameters** against **requirements and benchmarks**. Everything else so far (materials, loads, requirements) is input to it. A UI comes next and will call your engine.

## Build (frame-agnostic, in `calcs/`, with pytest tests)
1. **Laminate (CLT)** — `calcs/laminate/`: ply properties by library ID and scenario (RTD / default heat / conservative), Q, Q̄, A/B/D, effective Ex, Gxθ, ply thicknesses; woven fabric ply handling per skill `composite-tube-analysis`; coupling flags for unbalanced/unsymmetric layups.
2. **Tube** — `calcs/tube/`: given a mandrel OD (= tube ID) and a layup (ordered plies, inside → outside, each with material ID and angle), compute wall thickness, OD, EI (both planes for round tubes), GJ, EA, mass per metre and tube mass. Reuse `calcs/sections/`.
3. **Checks against requirements** — for each tube and load case in the build's requirements file: membrane strains at the critical circumferential points under combined N, M, T; ply strains vs the scenario's strain limits; Tsai-Wu secondary; local shell buckling (bending/axial with imperfection knockdown) and torsional buckling; minimum wall. Report margin, governing load case, location and ply for each check.
4. **Benchmark comparison** — ratio of the candidate's EI/GJ/EA and mass to the requirement targets and to the named steel benchmark tube.
5. **Everything the owner may want to vary is an input with a default**: scenario (heat/moisture), factors of safety, damage/fatigue knockdowns, strain cap, property case (low/nominal/high). Defaults come from the requirements file; nothing hard-coded.
6. **Design file format** — `builds/<build-id>/designs/<name>.yaml` describing a candidate (per tube: mandrel OD, ply list). Write a simple starting candidate for each gravel-01 tube (sensible ±45/0 layups on mandrels sized near the benchmark ODs) — **not** an optimised design, just an example.
7. **One entry point** — `calcs/tube/evaluate.py` with a function `evaluate(build_id, design_file, scenario=..., overrides=...)` returning a structured result (dict/JSON) plus a CLI that prints a readable per-tube table (properties, ratios to targets/benchmark, each check's margin, PASS/FAIL, governing case). The UI will call this; keep it fast (whole frame < 1 s).
8. **Validation tests:** at least two published textbook CLT examples; Rock West carbon tubes from `library/benchmarks/carbon-tubes.yaml` (compare EI/GJ/EA or maker CLT values and mass, noting their prepreg ply properties differ from ours — use typical prepreg properties for this check and say so); a hand-checkable isotropic-tube case (steel tube via the same path must reproduce `calcs/sections` EI/GJ).

## Out of scope
Optimisation/auto-sizing (later), UI, joints.

## Outputs
Code + tests under `calcs/laminate/`, `calcs/tube/`; example design `builds/gravel-01/designs/example-01.yaml`; `docs/tube-evaluator.md` (how to use, plain language first); evaluation printout of the example committed to `runs/R-008/scripts/output/`.

## Escalate
Requirements-file gaps that block an evaluation; any validation case off by more than 5 % without explanation.
