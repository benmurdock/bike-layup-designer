# R-009 Raw report (as returned by benchmark-researcher; lists reformatted, all findings kept)

Commit `0050780` on `run/R-009-benchmark-researcher`.

## Escalations
- **E1:** Over half of MTB HTs and some other MTB types are 1990s tubes. All eras: every type ≥ 3 road and ≥ 4 MTB. Current only: MTB HT 1 (`BM-SRM-BFD-CM4716-1000`, listed under both MTB and road); MTB ST and MTB CS 2 each. Rest of MTB set is 1990s 26" XC tubing (Tange spec sheet, Reynolds 531 Magnum 1990, Tange Prestige NOS) — lighter than modern MTB, band may sit low. Decision: show or filter historical.
- **E2 (safety):** steel yield missing for 30 of 64 tubes (Velospec, Tange Prestige, Kaisei, Reynolds 531, Dedacciai, Columbus Thron; some UTS only). Columbus yield/UTS 0.71 (OMNICROM, XCr) to 0.95 (Zona). Low yield lowers benchmark = non-conservative for carbon. Options: leave out of strength scales, or estimate as fraction of UTS at high end; Columbus 25CrMo4 records as proxy for Thron. `MAT-STEEL-4130-TUBE-YIELD-LIT` 483 MPa is generic supplier value, low confidence; heat treatment unknown.
- **E3:** dimension disagreements recorded as printed: `BM-SRM-COL-SLFG12670GX` 44 mm 0.6/0.4/0.6 vs Columbus 44×670 0.6/0.45/0.6 ("GX" may mean shaped); `BM-SRM-COL-CRYK18200` 36×1.0 vs Zona 36×1.1 (codes CRYK vs CYRK); `BM-SRM-BFD-CMCS3018-0906NB` 0.9/0.9 vs part number 0.9/0.6; Reynolds 1990 psi vs N/mm² mismatch (used N/mm²).
- **E4:** road and MTB overlap on seat stays (same Columbus Zona 16×0.7 and 19×0.6 with Road, MTB, Gravel bends).

## Summary
Task 1: 64 steel tubes — 54 tagged road or MTB from quoted maker/seller labels, 5 gravel-only, 5 MTB+gravel. Sources: Columbus maker page (bend labels), Metal-Guru Columbus road kits, Velospec "Mtn", Bicycle Frame Depot 2018–19 catalogue, Ceeway (Columbus Life/Thron MTB, Dedacciai Gravel/MTB 29", Tange NOS MTB and 700C), Tange MTB spec sheet, Reynolds 1990 "All Terrain" brochure, Rene Herse Kaisei. Rows reusing `metal-tubesets.yaml` use `ref:`.
Task 2: all 10 Rock West layups confirmed; `BM-RWC-45245` layup found. Rock West values change with stacking order (45242 vs 45265, same plies: Ex 0.985, Ey 0.976, Gxy 0.950) — not pure membrane values; ply properties unpublished; no ply thickness/areal weight found; diagram images errored.

## Coverage
All eras / current: TT road 5/4, MTB 7/3; DT 6/5, 8/5; ST 3/3, 5/2; HT 4/4, 4/1; CS 5/5, 5/2 (+2 gravel); SS 3/3, 8/4 (+3 gravel).

## Files
`library/benchmarks/steel-road-mtb.yaml` (new); `library/benchmarks/README.md` (R-009 section); `library/benchmarks/carbon-tubes.yaml` (45245 layup, 45246 note, `r009_reread`); `runs/R-009/scripts/{unit_conversions,check_steel_benchmarks,rwc_order_check}.py` (checker: 0 errors).

## Key results
Road SS: `BM-SRM-COL-TZ160V560S119`, `-TZ190V560S122`, `-TL170V560S128`. MTB stays/ST: `-TZ160V560S121`, `-TZ190V560S123`, ST `-TZ286S550S102`. Modern MTB main: `BM-SRM-VELOSPEC-ELITE-*`, `BM-SRM-BFD-CM31120912-650`/`-CM34120912-710`. New material records: `MAT-STEEL-4130-TUBE-YIELD-LIT` 483, `-UTS-LIT` 655, `MAT-REYNOLDS-531-UTS-1990` 802, `MAT-REYNOLDS-753-UTS-1990` 1315 MPa; unknown-grade records for Tange Prestige, Dedacciai Zero Uno, Columbus Thron. `BM-RWC-45245` = [0, 45, −45, 45, −45, 0×6], Rev B, medium confidence.

## Assumptions
BFD tube types assigned by size/length (`tube_type_basis`); Tange "700C" = road, Columbus "29er/32er bend" = MTB (medium); Kaisei "allroad and randonneur" = road; two-number walls read butt/centre; bulge at thick wall; Tange non-Prestige Cr-Mo → generic 4130; Zona road ST `ZON113640` → `BM-COL-TZ286S640C096` (low).

## Open questions
BFD butt length columns undefined (raw, unused); unreadable: Tange 1997 PDFs (permission timed out), Nova Cycles Supply, Kaisei butt drawings; Reynolds 1990 non-ATB sets not tagged road; glossary: `era`, MTO/MTS.

## Verifier first
BFD PDF sections (Mountain p.4–5, Road p.7–9, stays p.27); Ceeway Tange NOS and Life/Thron MTB rows; Rock West 45245 Rev B; discipline evidence quotes. WebFetch rendering caveat.

---
## CTO (2026-12-04 ~00:15 ET)
Checker re-run: 0 errors; coverage confirmed; 30 tubes without yield_ref. Decisions D-025. Verification V-008 launched; bundle regeneration (R-010 rework-2) in parallel.
