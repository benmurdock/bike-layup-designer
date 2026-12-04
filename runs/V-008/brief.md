# Brief V-008 — Verify steel road/MTB benchmark data (R-009)

- **Role:** verifier · **Gate:** G2 · **Checks:** R-009 @ 0050780
- **Working copy:** `/home/claude/worktrees/V-008`, branch `run/V-008-verifier`
- **Commit trailers:** `Agent-Role: verifier`, `Run: V-008`, `Gate: G2`

## Given
`library/benchmarks/steel-road-mtb.yaml` and the R-009 additions to `library/benchmarks/carbon-tubes.yaml` (staged). Not the author's report or scripts.

## Check (focused; sample where stated)
1. **Discipline evidence:** for every tube, confirm the quoted road/MTB/gravel label exists at the cited source and supports the tag. This drives the tool's band — highest priority.
2. **Dimensions and grades:** all current-era tubes (OD, walls, butt lengths, length, grade, yield/UTS) against sources; historical tubes by sample (≥ 8).
3. Bicycle Frame Depot 2018–19 catalogue sections (Mountain p.4–5, Road p.7–9, stays p.27) and Ceeway rows (Tange NOS, Life/Thron MTB) re-read directly.
4. `era` labels (current vs historical): is each tube actually on sale now?
5. `BM-RWC-45245` layup (Rev B).
6. Status/confidence labels.

## Output
`library/verification/VER-008.md`; scripts in `runs/V-008/scripts/`. Do not edit the data.

## Escalate
A wrong discipline tag; a current tube that is not on sale; any yield/UTS mismatch.
