# R-010 Raw report (as returned by tube-analyst; condensed only where lists were reformatted — all findings, numbers and IDs kept)

Commit `ed1f0bb` on `run/R-010-tube-analyst`. Python reference engine, bundle, 46 test vectors, Rock West validation and doc done. `pytest calcs`: 232 passed, 7 xfailed.

## Escalations
- **E1 (safety): default condition RT may hide the main strength loss.** At 60 °C nominal moisture, fibre compressive strain allowable ≈ 0.42 of RT after PC80, 0.29 after PC60 (`bundle-summary.txt` §1). Example DT layup PC80 low: Mcap 169 N·m HOT vs 422 N·m RT (§5). D-020 default implies 60 °C riding. Proposed: default HOT; UI always shows RT alongside.
- **E2 (safety): "low" is not conservative for local buckling** (thickest plies, Vf 0.30). Proposed: buckling = min over low/nominal/high; strength uses selected case.
- **E3: no damage or fatigue knock-down on carbon side** (allowables = strength/modulus; design factor 1.5 only margin vs steel at yield, no factor). D-003 calls for KDAM/KFAT. Proposed: allowables = KDAM × strength/modulus, KDAM shown in UI; or state in UI that none is applied.
- **E4: smeared thick-wall stiffness can overstate EI/GJ** (Rm/t < 10, e.g. 3.9 for V07). Contract Ex·I and Gxθ·J differ from ply-by-ply by up to 16 % (V26); EI higher in 23 of 46 vectors, e.g. +6 % V33 (`thickwall-check.txt`). Proposed ply-by-ply definitions; engine follows contract and emits warning.
- **E5: contract gaps fixed in `docs/compare-engine.md`:** bundle and test-vector schemas; rotation sign convention; 1-based ply numbering from inside; `mode`/`failureMode` vocabulary; tie rule (within 1e-9 relative: lowest ply, then + side, then ε1, ε2, γ12; strength wins tie with buckling); dimensionless strains; zero strain → index 0; steel section rules (tapered, external-bulge main OD, oval round OD; thinnest wall = min(wall)).
- **E6: benchmark data limits** (bundle from `metal-tubesets.yaml`; `steel-road-mtb.yaml` not on branch): only Velospec TT (MTB) has a stated discipline; others `discipline: null` with maker's use statement in `useStated`; road/MTB band cannot be drawn until new file lands; adapter guesses its schema and errors if wrong. Excluded: stainless XCr (D-016), titanium (D-023), tapered tubes. No yield capacities for Kaisei, Tange, Velospec. D-016 moduli cited as `D-016` (no record; propose adding). Density contract 7.85e-3 vs `MAT-STEEL-4130-DENSITY-LIT` 7.8e-3 (mass only). Zona yield 760 MPa is typical, not minimum.

## Summary
`compare_design()` and `steel_benchmark()` follow the contract, reusing `calcs/laminate` CLT. Bundle 94 KB: TW and UD × PC40/60/80 × RT/HOT × low/nominal/high; PC40 HOT unavailable (wet Tg 49.4 °C < 60 °C); RT-ONLY unavailable (no datasheet Tg); six tubes with typical lengths; 39 steel benchmarks with EI, GJ, EA, g/m, My, Ty, Ny and library IDs. 46 test vectors with full outputs; none with fragile tie; V45, V46 buckling-governed.

**VER-007 F1 cause and fix:** resin column, not retention — `ply_model.matrix_props()` hard-wires HWR to LB2 PC80 (Em 3050 MPa) while RTD uses PC60 (3230 MPa); PC80 RT low G12 1544.7 MPa reproduces verifier's 1545. Fix: RT via RTD path, HOT via HW path, each on its own post-cure column (aliasing record IDs, `ply_model.py` unchanged). Tests: PC60 RT reproduces `MAT-PLY-{TW,UD}-ST-RTD-*` (11 properties × 3 cases); HOT equals R-008 scenario path to 1e-12.

**G1 item 11:** at RT, PC80 vs PC60: G12 0.95, UD E2 0.96, E1 ≈ 1.00, ε1t/ε1c ≈ 1.00, γ12 allowable 1.07; capacities ±1 %. Post-cure matters at HOT, not RT.

## Files written
`calcs/compare/{__init__,engine,plyprops,make_bundle,make_vectors}.py`; `calcs/compare/tests/{__init__,conftest,test_compare}.py` (23 tests); `app/data/bundle.json`, `app/data/test-vectors.json`; `docs/compare-engine.md`; `runs/R-010/scripts/{make_app_data,rockwest_validation,thickwall_check}.py`; outputs `bundle-summary.txt`, `rockwest-validation.txt`, `thickwall-check.txt`.

## Key results
PC80 RT low: TW E1 32466 MPa, ε1t 5049 µε, ε1c 2542 µε; UD E1 57692 MPa, ε1c 2776 µε, t 0.597 mm. PC80 HOT low: retention 0.42; UD ε1c 1168 µε. Steel: BM-COL-TL380D670C177 EI 1965 N·m², My 453 N·m; BM-COL-TZ440D670C161 EI 3395 N·m², My 558 N·m. Rock West (AS4/3501-6): engine matches R-008 Ex, Ey, Gxy to 1e-9; 45234 within 5 % on all three; 45203 within 5 % on Ex, Gxy; ±45-heavy tubes Ex ratio 1.38–1.48 (points at recorded layups).

## Assumptions
Shrink tape (D-009); HOT = 60 °C + nominal moisture; typical lengths centre-to-centre from gravel-01 working geometry via `calcs/frame/geometry.py` (CS to hub flange), labelled typical; tubeset rows without IDs → `BM-SET-…#<type>`; duplicate sections skipped.

## Open questions
E1–E4 decisions; D-016 moduli library record; `steel-road-mtb.yaml` schema.

## Verifier first
Tie rule and labels in V07, V23, V27/V28; column aliasing in `plyprops.py`; benchmark section rules; PC40 HOT unavailable.

---
## CTO decisions (2026-12-03 ~22:55 ET) — D-024
E1: keep RT default (owner's D-020/D-023 direction) but UI always shows HOT alongside. E2, E4: adopted into contract v1.1. E3: visible damageKnockdown input, default 1.0, with note. E5: contract references compare-engine.md. E6: add D-016 moduli record; density 7.8e-3. Rework-1 requested.

---
## Rework-1 report (commit 0996d66) — summary
All seven v1.1 items in; 239 passed, 7 xfailed; bundle (95 KB) and 54 vectors regenerated. New file `library/benchmarks/target-moduli.yaml` (MAT-STEEL-TARGET-E/G 210000/81000; MAT-TI-TARGET-E/G 115000/45000; assumed). Buckling = min over low/nominal/high, each with its own geometry/stiffness; ties low→nominal→high. damageKnockdown multiplies allowable strains only (not buckling). Ply-by-ply EI/GJ/EA drive strains and buckling; smeared kept as `stiffnessSmeared`. Every vector has `otherCondition` (full output or `{available:false, reason}`; four PC40 vectors). Tolerant steel-road-mtb adapter. Number changes (v1.1/v1): EI 0.943–1.187, GJ 0.888–1.130, EA 0.981–1.064, Mcap 0.688–1.187, Tcap 0.888–1.130, NcapC 0.670–1.064, NcapT 0.981–1.064; symmetric everyday layups < 0.6 %; unsymmetric/angle-heavy 5–19 %; largest drops from buckling envelope (V45). Steel mass/m ×0.9936 (density). Contract updated by CTO for density and damageKnockdown wording.

---
## Rework-2 (1b667cd) and rework-3 (0d1211a) — summary
Rework-2: v1.2 implemented — wall D matrix, long-cylinder torsional buckling (kT 0.67, worst case; tested vs Timoshenko isotropic and D22 = Et³/12(1−ν²)); steel benchmarks from steel-road-mtb.yaml (new `calcs/compare/benchmarks.py`), yield record else 0.95×UTS flagged else no strength; bands per type and metric (current only, medians, mean of medians; both-tagged count in both); bundle schema 1.2; 59 vectors (V55–V57 torsional buckling, V58 CS no band, V59 HT). Kaisei: 6 tubes (not 8) → gravel via generator override. Only Tcap changed v1.1→v1.2 (×0.106–1.000; 12 vectors switched to torsional buckling). Rock West 45245 rerun: Ex 1.09, Ey 1.37, Gxy 1.19, mass 1.05 (loose sanity check, D-025). Usage-limit interruption mid-run; resumed.
Rework-3: oval stays via `calcs/sections/tube.py::elliptical_tube` (stood vertically; EI/My about larger axis; EIlateral stored; Bredt–Batho GJ; true area; Am = πab − (t/2)·P + π(t/2)²; oval torsion yield Ty = (σy/√3)·2·Am·t, within 3 % of round in limit, tested). Six oval chainstays included; only tapered HT skipped. Overrides: CM4716-1000 → MTB only; `availabilityUnconfirmed` on 14 BFD/Ceeway current rows; `yieldLowConfidence` on 17 rows from generic 4130 yield. Carbon outputs identical across all 59 vectors vs 1b667cd. 247 passed, 7 xfailed. 63 benchmarks used; 11 estimated yield; 18 no strength. Coverage current road/MTB (w/ strength): TT 2/3, DT 3/5, ST 3/2, HT 2/1, CS 3/2(1), SS 3/4(3). Bands middle: CS EI 1071 (1247/896) N·m², GJ 454, My 228, mass 436 g/m; TT EI 1351, GJ 1043, My 318, 402 g/m; DT 2350, 1813, 604, 565; ST 1191, 919, 261, 423; HT 8146, 6284, 919, 1363; SS 269, 208, 102, 277. Escalations: CS strength band MTB side = 1 tube; HT MTB side = 1 tube; Columbus CS flagged availabilityUnconfirmed via Ceeway source (accepted by CTO); oval Bredt torsion formula (added to contract by CTO).
## CTO check (2026-12-04 ~16:00 ET)
Independent polygon integration of BM-SRM-COL-SLF114OV410 (30×17×0.5 oval): EI, EA, My match bundle to < 1e-6. Merged.

---
## Rework-4 (68d7574, D-027) — summary
`links [{label, url, retrieved?}]` on every benchmark (0 of 63 without links; 0 sources lacking https URL); 29 with 1 link, 32 with 2, 2 with 3 (same-page roles merged into one combined label); 12 distinct URLs; roles: specs 63/63, discipline 63/63, yield/UTS 45/45. `bundle.linksSummary` added; provenance unchanged; bundle 186 KB; 249 tests pass; vectors unchanged. Notes: Kaisei links go to the family page (per-tube product pages not mapped); generic 4130 yield links to McMaster-Carr, labelled "(generic)".
