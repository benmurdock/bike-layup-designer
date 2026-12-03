# V-001 Raw report (verbatim, as returned by verifier, model sonnet)

**Overall result: PASS WITH NOTES.** Commit `5860b41` on branch `run/V-001-verifier`, not pushed. Report: `/home/claude/worktrees/V-001/library/verification/VER-001.md`. Scripts are in `/home/claude/worktrees/V-001/runs/V-001/scripts/`: `v001_columbus_check.py`, `v001_columbus_rows.py`, `v001_rockwest_check.py`, `v001_rinard_check.py`. I did not edit the four data files.

**Caveat on method:** every source was read through WebFetch, which returns a small model's rendering of the page, not raw HTML or PDF. "Exact match" means exact against that rendering. I cross-checked with internal consistency (butt lengths sum to tube length, unit conversions in code, repeated queries). I did not open the author's branch, run folder or notes.

## Escalations (for the CTO and owner)
1. **Steel modulus (E1).** `MAT-STEEL-4130-E-LIT` (190 GPa) and `MAT-STEEL-4130-G-LIT` (73 GPa) match their source, but that source is a low outlier. Total Materia gives 190-210 GPa; Quickparts gives E 205 and G 80. Using 190/73 for a steel stiffness target would understate E by about 7% and G by about 9%. My recommendation:
   - To describe real tubes: E 205 GPa, G 80 GPa.
   - For conservative targets: E 210 GPa, G 81 GPa.
   - Reynolds' 207 GPa is inside that range but is a single marketing-table figure applied to all grades, including stainless. I would lower its confidence to low.
   - I could not reach MMPDS or the ASM Handbook, so these come from supplier and database sheets.
   - Stainless grades (XCr, 921, 953, 931) were not researched.
2. **Titanium modulus (E2).** `MAT-TI3AL25V-E-REYNOLDS` (115 GPa) is unsupported. TIMET, Alleima, Smith/AMS 4944 and Finetubes give 95-107 GPa. My recommendation:
   - To describe real tubes: E 100 GPa, G 44 GPa.
   - For conservative targets: E 105-107 GPa, G 45 GPa.
   - E and G must be carried separately. E=100 with nu=0.30 would imply an isotropic G of 38.5 GPa, but producers quote 43-45 GPa (tube texture).
   - Using the 95 or 100 GPa end for a target would be less conservative.
3. **Frame-stiffness data.** `BM-FS-TOUR-AGG-BY-MATERIAL` gives about 100 N/mm steering stiffness. TOUR's 2024 lateral test gives 5-11 N/mm. The CyclingAbout article does not name the protocol, so the two cannot be reconciled. It must not be used for stiffness targets. There is only one steel gravel frame in the data (VSF GX-500).
4. **Source existence.** Every cited source I tried was reachable and confirmed. Two items I could not check: the Seven Cycles chart and TOUR's titanium table, both images. The author lists both as gaps and does not use them.

## Summary
- All 62 `BM-COL-*` rows match the Columbus tube-specification page (OD, length, walls, butt or cone data). I checked all of them rather than sampling.
- The six set-to-row matches in the Columbus gravel sets (`matches` and `matches_section_of`) are justified, except `XCRS13650` (see unresolved items).
- All `MAT-*` values match their sources.
- All 11 Rock West tubes match on dimensions, mass, layup and unit conversions; psi as the stiffness unit is well supported.
- All 62 Rinard rows and the TOUR and CyclingAbout tables match; the Rinard material wording differs from the page (finding F5).

## Findings (full table with both values is in VER-001.md)
- **F3, status labels.** Retailer-derived `BM-SET-*` records and the Tange record are labelled `datasheet`. They should be `literature`. The Kaisei sets are defensible as `datasheet`.
- **F4, data defect.** In `carbon-tubes.yaml`, Ex for 45245, 46679, 45234 and 45246 is written as `1.333e7` and similar. PyYAML loads those as strings. Fix by writing `1.333e+7` or `13330000`.
- **F5, Rinard materials.** 14 of 62 Rinard material cells were edited, though the file says "as written by Rinard". For example, "steel" was added to "Genius fillet brazed" and "True Temper" was dropped on row 18. All numbers match.
- **F6 and F7, quotation slips.** The Superlight "most flexible frame" quote comes from the Oversize page's link text. The "larger down tube adds stability" quote in `BM-SET-COL-ZONA-ADVENTURE` is a paraphrase placed in quotation marks. Rider guidance is not overstated.
- **F8, Rock West 45203 page.** It says "we cannot supply theoretical values" yet shows CLT values. The 45231-DL layup has no ±45 or 90 plies, though its text describes them. Neither was flagged by the author.

## Files written
- `/home/claude/worktrees/V-001/library/verification/VER-001.md`
- The four scripts above, plus `columbus_rows.md` in the same folder.

## Key results
`BM-COL-*` (62/62) PASS. `BM-RWC-*` (11) PASS. `BM-FS-RINARD-1995` numbers (62/62) PASS. The status, quotation and YAML items are F3-F8 above, and the modulus items are escalations 1-2.

## Assumptions
- My ply properties in the CLT sanity check (E1=135 GPa and similar) are typical standard-modulus prepreg values I assumed, not Rock West's. The check supports the psi reading but is not a validation of the maker's numbers.

## Open questions (could not resolve; same as the author's flags)
- **`XCRS13650`.** The retailer lists 31.7 x 635 with walls 0.7/0.5. Columbus has only 650 for those walls, and 635 tubes exist only with other walls (TZ317S635C108 0.8/0.6; TL317S635C110 0.8/0.5).
- **Columbus 2024 titanium catalogue.** The stay-length and wall conflicts stay unresolved because my PDF rendering was also garbled.
- **Not checked:**
  - production status (MTS/MTO) of TX350T600S104;
  - the Tange wishbone-stay listing error;
  - the Reynolds About-page claim of "over 1800 MPa" for 953;
  - whether the Rene Herse blog author rides the Superlight tubeset;
  - the Cube Nuroad test year (2020) in the old-protocol table.

## Confidence and what the next reader should check first
- **Confidence:** high on numeric source data, with the fetch-rendering caveat. Medium on the modulus recommendations, because they rest on supplier and database sources rather than a handbook.
- **Check first:** have an expert confirm E and G for CrMo steel and Ti-3Al-2.5V CWSR from MMPDS or ASM before any stiffness target is set. Then decide the target direction (escalations 1 and 2).
