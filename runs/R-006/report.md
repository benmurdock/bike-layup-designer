# R-006 Raw report (verbatim, as returned by materials-researcher; rescoped per D-020)

## Report: R-006, materials-researcher (rescoped per D-020). Commit `50a6d44` on `run/R-006-materials-researcher`

### Escalations
1. **No resin that can be post-cured at ≤ 100 °C reaches the 60 °C riding design temperature.** This uses LB2's moisture assumptions. The best is Araldite LY 5052 / Aradur 5052 after 4 h at 100 °C. Its estimated wet Tg is 75.4 °C (design) / 87.3 °C (nominal), giving an operating limit (MOL, wet Tg − 28 °C) of 47.4 / 59.3 °C (`MAT-RESOPT-HEAT-LY5052-PC100-4H`). That is 12 °C better than LB2 and passes the 70 °C survival check, but the nominal MOL is still 0.7 °C short of 60 °C. The only systems that pass at 60 °C need 135 °C or more:
   - PRO-SET HTP-182/HTP-286: MOL 70.7 / 85.6 °C (`MAT-RESOPT-HEAT-HTP286-PC135`).
   - EL160: needs 160 °C, and is unsuitable anyway (item 3).
   - 135 °C exceeds the 121 °C polyiso box with 15 °C margin. A home oven with higher-rated insulation (e.g. mineral wool; not sourced here) could reach it.

   Under D-020 this is a scenario outcome, not a blocker. I am flagging it because it bears on rider safety.
2. **Moisture assumption.** None of the three manufacturers gives saturation moisture or wet Tg. All wet-Tg figures borrow LB2's 3.9 % / 2.6 %. A higher-crosslinked resin may absorb more or less water than that.
3. **EL160 (Easy Composites) should not be used for structural tubes.** Its TDS gives neat tensile strength 20–25 MPa and elongation 1–2 %. It is a tooling resin. It is recorded only so the tool can show why it is excluded.

### Summary
I recorded three alternative epoxies in the LB2 record shape (`systems:` list, each with product, manufacturer, documents, general_notes, records), with Tg per post-cure schedule:
- **LY 5052** is the ≤ 100 °C option. Its TDS has 15 Tg rows by schedule (DSC onset). At 4 h 100 °C the onset is 118–124 °C. After 4 months at RT + 4 h 130 °C it is 106–112 °C, lower than after the 100 °C schedule.
- **PRO-SET HTP-182/286** reaches DMA onset 152 °C, but only after 12 h at 135 °C, ramped at ≤ 12 °F/h. That is its only schedule with data.
- **EL160** is the third system (see escalation 3).

Wet Tg, MOL, retention at 60 °C and oven checks are computed with the R-004 Chamis code. The LB2 baseline reproduces the R-004 values exactly, and a test checks this. Ranking and recommendation were skipped per the rescope.

### Files written
- library/materials/resin-options-high-tg.yaml (records; `results:` block at the end is generated)
- library/materials/RESIN-OPTIONS.md (comparison table and notes)
- calcs/materials/generate_resin_options.py
- calcs/materials/tests/test_resin_options.py (`pytest calcs`: 90 passed)
- runs/R-006/scripts/conversions.py (°F, psi, ksi conversions)

### Key results (design / nominal moisture)

| Case | Dry Tg onset (°C) | Wet Tg (°C) | MOL (°C) | Oven (polyiso, 15 °C margin) |
|---|---|---|---|---|
| LB2, 4 h 80 °C | 100 | 63.0 / 73.4 | 35.0 / 45.4 | OK |
| LY 5052, 8 h 80 °C (or 4 h 90 °C) | 112 | 71.3 / 82.6 | 43.3 / 54.6 | OK |
| LY 5052, 4 h 100 °C | 118 | 75.4 / 87.3 | 47.4 / 59.3 | OK, 21 °C headroom |
| HTP-286, 135 °C | 152 | 98.7 / 114 | 70.7 / 85.6 | Fails, 14 °C over the rating |
| EL160, 160 °C | 170 (TMA max, orientation only) | 111 / 128 | 83.0 / 99.5 | Fails |

Record IDs: `MAT-LY5052-*`, `MAT-HTP286-*`, `MAT-EL160-*`, `MAT-RESOPT-HEAT-*`, `MAT-RESOPT-OVEN-POLYISO-RATING`, `MAT-RESOPT-OVEN-MARGIN`.

Handling:
- **Gel times** are all longer than LB2's, so shrink-tape compaction before gel is no harder: LY 5052 thin-film gel starts at 5–6.5 h; HTP-286 gels at 8–10 h; EL160 gels at 10–14 h.
- **Viscosity:** LY 5052 is 500–700 mPa·s; HTP-286 is about 3000 mPa·s.

Availability:
- **LY 5052:** $882 for a 1.75 kg kit, quote only, End User Statement required (Graco Roberts).
- **HTP-182:** on backorder or pre-order.
- **EL160:** listed on easycomposites.us.

### Assumptions
- DSC onset and DMA E′ onset are treated as equivalent. The HTP TDS supports this: 153 vs 152 °C for the same cure.
- TDS ranges: the low end is used (D-014).
- LY 5052 has no 100 °C mechanical column. The 8 h 80 °C values are proposed for the 80–100 °C schedules (flagged).
- The polyiso rating (121 °C) is taken from the brief and the 15 °C oven margin is my judgement. Both are `assumed`, low confidence.
- Post-cure temperatures for the LB2 and LY 5052 cases are given as numbers in `CASES` inside the generator, citing the schedule record. A numeric field on each Tg record would be cleaner.
- Writing everything to one file follows the brief's output path, rather than the role default of one file per product.

### Open questions
- Should the 28 °C MOL margin and LB2's moisture values apply to other resins in the tool, or should they be per-resin inputs?
- Do the lug and tack-bond resin need to match the tube resin's Tg? (Joints specialist.)
- Freestanding stepped post-cure of LY 5052: chaining the TDS single-step rows is an inference that needs a coupon check.
- None of the TDSs gives bond data to steel or compatibility with forged-carbon moulding.

### Confidence and what the verifier should check first
- **High** for the LY 5052 Tg table (EU TDS; °F US edition agrees).
- **Low** for the HTP-286 mechanical and handling rows (text extractor scrambled). Tensile and flexural strengths (104 vs 62 MPa) look swapped; 62 MPa used for tensile per D-014. **Check these against the PDF first.**
- Then check: HTP-286 mix ratio; EL160 strength values; that `MAT-RESOPT-HEAT-*` reproduce the R-004 LB2 values (they do, by test).
- No PDFs were saved, because the shell has no web access.

---
## CTO check (2026-12-03 ~12:20 ET)
`pytest calcs` on branch: 90 passed. Merge into main conflicts only on `decisions/DECISIONS.md` (seed copy); main's version will be kept. Sent to V-006 for datasheet verification. Per D-020 the "no ≤100 °C resin reaches 60 °C" finding is recorded as a scenario outcome. Open question on per-resin MOL margin and moisture → tool requirements.

---
## Rework-1 (commit 2c8c442) — summary of agent's report
HTP-286 mix ratio corrected to 100:21.3; "ROW MAPPING UNCONFIRMED - human to check TDS PDF" on seven HTP-286 records (viscosity, pot life, four thermal rows, tensile 62 MPa; flexural covered in note); `oven_headroom_c` renamed `oven_rating_minus_postcure_c_margin_not_subtracted`; EL160 note states TMA max used as onset (overstated, orientation only). Left in place: four HTP-286 thermal records still `confidence: high` despite the flag — tracked under G1 item 13. 90 tests passed on branch; 134 on main after merge.
