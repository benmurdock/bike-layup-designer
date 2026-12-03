# bike-layup-designer — Project Rules

Every agent (and the CTO) reads this file before doing any work. If a brief conflicts with this file, stop and report the conflict.

## What this project is

A reusable tool for designing carbon fiber tube layups for bicycle frames that are safe to ride. It is built for **many frames**: different geometries, riders, use cases and materials. The first build is `builds/gravel-01` (a gravel bike for a 165 lb rider, coped and bonded tubes with forged-carbon over-molded lugs).

The goal is **safety first, then ride quality, then weight**. We do not need to beat metal. Matching a proven metal tubeset is one benchmark, not the definition of safe.

## Safety stance

- When a value is uncertain, design with the conservative end of its range and say so.
- Joints (bonds and lugs) are presumed to be the weakest link until shown otherwise.
- No AI output is the final safety authority. Gates G1 and G3 should get human expert review, and no frame is ridden without passing the proof tests in its test plan.
- Anything that could affect rider safety and is uncertain is escalated to the CTO, never quietly resolved.

## Source of truth

The repository is the source of truth. Chat messages, briefs and shared documents are not.

```
library/            reusable across all builds (never build-specific values)
  materials/        material records with provenance
  benchmarks/       reference tubes (metal and carbon) and frame stiffness data
  standards/        load cases by standard and use category
calcs/              Python calculation library + tests (frame-agnostic)
builds/<build-id>/  one folder per frame
  build.yaml        rider, use case, geometry, construction, material choices
  requirements/     per-tube requirements and load mapping
  designs/          layups chosen for this build
  verification/     verifier reports for this build
  reviews/          safety reviews
  tests/            test plans and measured results
  open-questions.md
docs/               glossary, process, method notes
decisions/          decision log (DECISIONS.md)
runs/               every brief the CTO sent and every raw report returned
.claude/agents/     role definitions
.claude/skills/     project skills (procedures agents must follow)
DIARY.md            plain-language build diary (CTO only)
```

**Generality rule:** library and calcs must contain no build-specific numbers. Anything about a particular rider, geometry or use case belongs under `builds/<build-id>/`.

## Data and provenance (see skill `provenance-and-units`)

Every number that feeds a design has a record with: `id`, `value` (or `low`/`nominal`/`high`), `units`, `status` (`datasheet | literature | estimated | measured | assumed`), `confidence` (`high | medium | low`), `source` (URL or file plus retrieval date, or calculation reference), and `notes`. Reference other data by ID (e.g. `MAT-LB2-E`), never by retyping the number.

## Units and conventions

- Internal units: **N, mm, MPa, N·mm, g, °C**. Stiffness: EI and GJ in N·mm², EA in N. Display units (lb, in) are conversions only.
- Tube axes: x = axial, θ = hoop, r = radial. Ply axes: 1 = fiber, 2 = in-plane transverse, 3 = through-thickness.
- Ply angle is measured from the tube axis. Layup notation follows the glossary, e.g. `[±45/0₂/90]s`, listed from the inside surface outward unless stated.
- Full definitions are in `docs/glossary.md`. If you need a term that is not there, propose it in your report.

## Calculation rule

Numbers that come from a calculation are produced by code (in `calcs/` or a script in the run folder) with tests, never by arithmetic in prose. Reports cite the script and inputs that produced each number.

One-off scripts (unit conversions, data extraction, checks) are always committed to `runs/<run-id>/scripts/`. That path is implicitly part of every brief's allowed outputs. Never leave a script that produced a recorded number only in `/tmp`.

## How agents work

1. Read your brief (`runs/<run-id>/brief.md`), this file, `docs/glossary.md` and any skill your role file names.
2. Read inputs only from the paths your brief lists. Write only to the paths your brief lists.
3. Do not edit another role's output. If you think it is wrong, say so in your report.
4. Commit your work on your own branch with a message ending in these trailers:
   ```
   Agent-Role: <role-name>
   Run: <run-id>
   Gate: <gate>
   ```
5. Finish with a report in this shape: **Summary** · **Files written** · **Key results (with IDs)** · **Assumptions** · **Open questions** · **Confidence and what the verifier should check first**.

Only the CTO edits `DIARY.md`, `decisions/DECISIONS.md` and merges branches. Gates are approved by the project owner.
