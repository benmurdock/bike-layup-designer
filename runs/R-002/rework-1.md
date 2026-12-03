# R-002 Rework request 1 — 2026-12-02 ~22:05 ET (sent to the benchmark-researcher, resumed with context)

Source: verification VER-001 (PASS WITH NOTES). Fix on branch `run/R-002-benchmark-researcher`:
- **F3** Retailer-derived `BM-SET-*` and Tange records: `datasheet` → `literature` (Kaisei may stay). `MAT-REYNOLDS-STEEL-E` confidence → low.
- **F4** `carbon-tubes.yaml` Ex values in `1.333e7` form load as strings; write as plain numbers. Add `runs/R-002/scripts/check_yaml_numeric.py` and run it.
- **F5** Rinard material wording: restore original or declare normalization and keep original in a separate field.
- **F6/F7** Fix the Superlight quote attribution; mark the Zona Adventure paraphrase as a paraphrase.
- **F8** Note the Rock West 45203 and 45231-DL page inconsistencies.
- Note on `BM-FS-TOUR-AGG-BY-MATERIAL`: protocol unnamed; not for targets; not comparable to TOUR 2024 lateral values.
- Commit the conversion script to `runs/R-002/scripts/` if still available.
- No numeric changes other than F4 formatting.
