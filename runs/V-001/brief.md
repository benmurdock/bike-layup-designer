# Brief V-001 — Blind verification of benchmark data (R-002)

- **Role:** verifier
- **Gate:** G1
- **Checks:** run R-002 (benchmark-researcher), commit b062026
- **Working copy:** `/home/claude/worktrees/V-001`, branch `run/V-001-verifier`
- **Commit trailers:** `Agent-Role: verifier`, `Run: V-001`, `Gate: G1`

## What you are given
Only these four files, copied into your working copy from the author's branch:
- `library/benchmarks/metal-tubesets.yaml`
- `library/benchmarks/metal-grades.yaml`
- `library/benchmarks/carbon-tubes.yaml`
- `library/benchmarks/frame-stiffness.yaml`

You are **not** given the author's README, report or reasoning. Do not open other branches, other worktrees, or `runs/R-002/`.

## What to check
1. **Columbus tube rows** (`BM-COL-*`): every row belonging to a gravel tubeset (`BM-SET-COL-*`) plus a random sample of at least 12 other rows (state your sampling method). Check OD, walls, butt/taper lengths and tube length against the manufacturer's tube specification page. Confirm each set-to-row match is justified.
2. **Gravel and all-road tubesets** (`BM-SET-*`): confirm every value against its cited source; confirm the qualitative rider guidance is quoted fairly and not overstated.
3. **Material grades** (`MAT-*` in metal-grades.yaml): confirm values and status labels against sources. Independently research the Young's and shear modulus of the steel grades and of Ti-3Al-2.5V cold-worked tube from authoritative sources (alloy producers, handbooks), and give your own recommendation for which value to use (a) to describe real tubes and (b) for setting conservative stiffness targets, with reasoning.
4. **Rock West carbon tubes** (`BM-RWC-*`): re-read each product page's layup/orientation information directly. Confirm layups, dimensions, masses and the units assumed for any stiffness/CLT numbers. Flag any page inconsistencies.
5. **Frame stiffness** (`BM-FS-*`, `METHOD-*`): confirm values against sources (prefer the primary source over second-hand reports where reachable), and confirm each value is tied to the correct test method.
6. **Status labels:** anything labelled `datasheet` that is really `literature` or an inference; any `assumed` value that is not conservative.

Use tolerances from skill `independent-verification`. Source data must match exactly after unit conversion. Commit any scripts to `runs/V-001/scripts/`.

## Output
- `library/verification/VER-001.md` — table per the skill, then overall result, discrepancies, and what you could not check.
- Do not edit the four data files. Record corrections as findings.

## Escalate
- Any value that would make a stiffness target less conservative if wrong.
- Any source that cannot be confirmed to exist.
