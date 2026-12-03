# V-006 Raw report (verbatim, as returned by verifier, model sonnet)

PASS WITH NOTES. Commit 3e262df on run/V-006-verifier.

**Summary**
I re-read the three datasheets through WebFetch and recomputed the wet-Tg results with my own code. Most items match. One item is a DISCREPANCY (the HTP-286 mix ratio) and one is unresolved (the HTP-286 tensile/flexural strength rows).

Limitation: WebFetch is a text extractor, like the author's. I did not view the PDF pages. It scrambled the HTP-286 TDS the same way, so the HTP row mappings still need a human to look at the PDF.

**Files written**
- library/verification/VER-006.md
- runs/V-006/scripts/chamis_check.py

**Key results**
- **HTP-182/HTP-286, mix ratio (DISCREPANCY):** the claimed 100:20.9 is not reproduced. The TDS weight ratio is 4.70:1, which is 100:21.3 (range 100:18.1 to 100:23.9). The HTP-284 TDS extraction shows 100:21.5.
- **HTP-182/HTP-286, strengths (UNRESOLVED):** both numbers are confirmed present, 15,070 psi (104 MPa) and 9,000 psi (62 MPa), but the extractor does not say which row each belongs to. Typical neat epoxy has tensile below flexural, so 62 tensile and 104 flexural is probable. Using 62 MPa for tensile is conservative whichever way the rows fall.
- **HTP-182/HTP-286, items that match:** working time 4–5 h and gel time 8–10 h; cure schedule 2 h at 60 °C, then 12 h at 135 °C, ramp ≤ 12 °F/h; Tg 152 / 153 / 165 °C and HDT 143 °C (306 / 307 / 329 / 289 °F); tensile modulus, elongation, flexural modulus, compressive yield and cured density; viscosity (3000 mPa·s) and pot life (100 min) present but row mapping inferred, so low confidence stays.
- **Tg labels:** the four Tg/HDT rows are listed in an "inferred" order in my extraction too. A PDF view should confirm which row is which.
- **LY 5052:** all 16 Tg onset and midpoint rows match, including 118–124 °C for 4 h at 100 °C and 112–116 °C for 8 h at 80 °C. Mix ratio, viscosity, pot life, tensile and flexural tables, Poisson's ratio and water absorption also match.
- **EL160:** every value matches (20–25 MPa tensile, 1–2 % elongation, 2.6–3.0 GPa flexural modulus, 62–67 MPa flexural strength, 1.10 g/cm³). Tg given only as TMA maximum 170 °C; values typical, not specifications.
- **Wet Tg / MOL:** own code (CMH-17 Chamis form in °F) reproduced the LB2 baseline (63.0 / 35.0 / 0.198) exactly and all design-case results within 0.01. Nominal HTP286 wet Tg 113.6 and EL160 127.5, shown as 114.0 and 128.0 (presentation rounding). All check flags reproduce.

**Assumptions**
Reference temperature 23 °C, margin 28 °C, survival 70 °C and moisture 3.9 % / 2.6 %, from heat-effects.yaml.

**Open questions / not checked**
LY5052 thin-layer gel time (5.0–6.5 h at 23 °C); the LY5052 "typical cure cycle" statement; the US-edition glass-laminate wet-flexural record.

**Confidence and notes**
- `oven_headroom_c` is rating minus post-cure temperature, with the 15 °C margin not subtracted; label should be clarified.
- EL160 results use the TMA 170 °C maximum as if it were an onset, so wet Tg is overstated (author flags as orientation only).
- Wet-Tg moisture is LB2's assumed 3.9 %, not resin-specific; acceptable as estimated / low confidence.

**Escalations**
- To the CTO: a human should view the HTP TDS PDF page to settle the mix ratio, the tensile vs flexural strength rows, and the handling rows, before HTP-286 values are relied on at G1.
- Safety: none of the open items is non-conservative. HTP-286 is not usable in the polyiso oven concept anyway (135 °C post-cure exceeds rating less margin).
