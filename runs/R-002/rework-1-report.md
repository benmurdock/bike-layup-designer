# R-002 Rework-1 raw report (verbatim, as returned by benchmark-researcher)

## Escalations
None new.

## Summary
I fixed every VER-001 finding in the rework request (F3–F8, the frame-stiffness note and the scripts). The work is in commit **12cbc4b** on `run/R-002-benchmark-researcher` (parent b062026), with the same author and trailers (`Agent-Role: benchmark-researcher`, `Run: R-002`, `Gate: G1`). Nothing was pushed. I did not read `runs/R-002/rework-1.md` because it is on main, outside my working copy; I worked from the coordinator's message.

No numeric values changed apart from the F4 formatting. I checked this with a script comparing every number against the previous commit: there were no differences in the metal files or the carbon file beyond the four Ex values, and all 62 Rinard rows (size, front and rear deflection) are identical.

## Files changed
- `/home/claude/worktrees/R-002/library/benchmarks/metal-tubesets.yaml`
- `/home/claude/worktrees/R-002/library/benchmarks/metal-grades.yaml`
- `/home/claude/worktrees/R-002/library/benchmarks/carbon-tubes.yaml`
- `/home/claude/worktrees/R-002/library/benchmarks/frame-stiffness.yaml`
- New: `/home/claude/worktrees/R-002/runs/R-002/scripts/check_yaml_numeric.py`, `unit_conversions.py`, `rinard_rows.py`

## What changed, by finding
- **F3:**
  - The five tubesets known only from the retailer (`BM-SET-COL-XCR-GRAVEL`, `-LIFE-GRAVEL`, `-ZONA-GRAVEL-CX`, `-ZONA-650B-GRAVEL`, `-ZONA-ADVENTURE`) and `BM-TANGE-PRESTIGE-DT-381x650` are now `literature`. The file header explains the rule.
  - The Kaisei sets stay `datasheet`.
  - `MAT-REYNOLDS-STEEL-E` confidence is now low, with the reason in its notes.
  - `BM-VELOSPEC-PRO-TT-318x650` is still `datasheet`, because Velospec is Metal-Guru's own brand, so the retailer is the maker. Tell me if the CTO wants it changed too.
- **F4:**
  - Ex values are now plain numbers: 13330000, 13630000, 15770000 and 12070000.
  - `check_yaml_numeric.py` loads all four files. It checked 64 `clt_maker_psi` values and 69 value/low/nominal/high fields and passed (it allows null as a recorded gap).
  - Run against the previous commit, it flags the four string Ex values, so it does catch the original fault.
- **F5:** I re-fetched the Rinard page and recorded each cell character-for-character.
  - Every row now keeps the normalized brand/model/material labels and adds a `verbatim` field with the page's original text.
  - The note now says the labels were normalized and names the generating script.
  - Footnote links appear as "(n)". Row 14 keeps the page's own garbled quote marks ("ì56 cmî").
- **F6:** the "lightest, most flexible frame" quote is now attributed to the link text on the Oversize page (`SRC-RH-KAISEI-OS`).
- **F7:** the Zona Adventure "adds stability" text is now marked as our paraphrase, with no quotation marks.
- **F8:**
  - `BM-RWC-45203`: added a note that its page says Rock West "cannot supply theoretical values" yet shows CLT values, so those values are doubtful.
  - `BM-RWC-45231-DL`: added a note that its layup table lists only 0° and ±30° plies, while the page text describes ±45° and 90° plies. Confirm with Rock West before using it as a validation case.
- **Frame stiffness:** `BM-FS-TOUR-AGG-BY-MATERIAL` now warns that its test protocol is not named. It must not be used for targets or compared with TOUR 2024 lateral values or any other dataset.
- **Scripts:** the /tmp conversion scripts still existed, so I moved them to `runs/R-002/scripts/` with docstrings. The carbon file header now points to `unit_conversions.py` instead of calling it a throwaway script. The Rinard generator now produces the `verbatim` fields.

## Confidence and what the verifier should check first
High confidence that no numbers changed, based on the script comparison. The verifier should check first:
1. The new Rinard `verbatim` text against the page. I re-fetched it through the same summarising fetch tool, so spot-check rows 14, 18, 29, 37 and 62.
2. Whether Velospec should stay `datasheet`.

---
## CTO check (2026-12-02 22:20 ET)
Independent script comparison of b062026 vs 12cbc4b: metal-tubesets, metal-grades and carbon-tubes contain the identical set of numbers; frame-stiffness Rinard rows were restructured from lists to named fields, and all 62 rows match on n, size, front and rear deflection (mm), with inch values matching the original comments. `check_yaml_numeric.py` passes. Velospec stays `datasheet` (maker = seller). Rinard verbatim wording not re-verified (text only, not used in any calculation).
