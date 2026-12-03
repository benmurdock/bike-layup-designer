# Alternative laminating epoxies (run R-006, rescoped by D-020)

Materials researcher, 2026-12-03. Frame-agnostic. LB2 stays the default resin. These records let the designer tool offer resin and post-cure as scenario inputs. Data: `library/materials/resin-options-high-tg.yaml` (`systems:`). Calculations: `calcs/materials/generate_resin_options.py` (`results:`, IDs `MAT-RESOPT-HEAT-*`). Tests: `calcs/materials/tests/test_resin_options.py`.

## Comparison

Wet Tg and MOL use the same models and LB2 moisture assumptions as R-004: design 3.9 %, nominal 2.6 % (`MAT-HEAT-RESIN-MOISTURE-*`). MOL is the material operating limit, wet Tg − 28 °C. Dry Tg is the low end of the TDS onset range. The riding design temperature is 60 °C (`MAT-HEAT-RIDE-DESIGN-TEMP-REC`), the survival temperature 70 °C (`MAT-HEAT-SURVIVAL-TEMP-REC`), and the oven check is post-cure + 15 °C ≤ 121 °C (`MAT-RESOPT-OVEN-*`).

| System / schedule | Max post-cure | Dry Tg onset | Wet Tg design / nominal | MOL design / nominal | MOL ≥ 60 °C? | 70 °C < wet Tg (design)? | Polyiso oven OK? | Neat tensile / elongation |
|---|---|---|---|---|---|---|---|---|
| LB2, 4 h 80 °C (baseline) | 80 °C | 100 (DMA) | 63.0 / 73.4 | 35.0 / 45.4 | no / no | no | yes | `MAT-LB2-*-PC80` |
| Araldite LY 5052 / Aradur 5052, 8 h 80 °C | 80 °C | 112 (DSC) | 71.3 / 82.6 | 43.3 / 54.6 | no / no | yes (+1.3) | yes | 84 MPa / 7.0 % |
| LY 5052, 4 h 100 °C | 100 °C | 118 (DSC) | 75.4 / 87.3 | 47.4 / 59.3 | no / no (0.7 short) | yes (+5.4) | yes (rating − post-cure = 21 °C, before the 15 °C margin) | no 100 °C column (use PC80) |
| PRO-SET HTP-182 / HTP-286, 2 h 60 + 12 h 135 °C | 135 °C | 152 (DMA) | 98.7 / 114 | 70.7 / 85.6 | **yes / yes** | yes (+28.7) | **no** (14 °C over the rating) | 62 MPa (low conf.) / 3.8 % |
| Easy Composites EL160, stepped to 160 °C | 160 °C | 170 (TMA max, not onset) | 111 / 128 | 83.0 / 99.5 | yes / yes | yes | **no** | **20 MPa / 1.0 %, brittle tooling resin** |

Source records: `MAT-RESOPT-HEAT-LB2-PC80`, `-LY5052-PC80-8H`, `-LY5052-PC100-4H`, `-HTP286-PC135` and `-EL160-PC160`. The LB2 row reproduces R-004 exactly, and a test checks this. LY 5052 at 4 h 90 °C gives the same Tg onset as at 8 h 80 °C. The 15 h 60 °C schedule is also recorded and is worse than LB2 PC80.

## Notes

1. **Only the 135 °C+ systems meet the 60 °C riding temperature under the LB2 moisture assumptions.** The best ≤ 100 °C option is LY 5052 after 4 h at 100 °C. Its nominal MOL is 59.3 °C and its design MOL is 47.4 °C. That clearly improves on LB2 (+12 °C), and it clears the 70 °C survival check, but it does not close the riding gap. The Chamis model removes more °C from a higher dry Tg at the same moisture, so gains in dry Tg shrink after wetting.
2. **Moisture is the dominant unknown.** No manufacturer gives saturation uptake. LY 5052's ISO 62 data (`MAT-LY5052-WATER-ABS-10D`, ≤ 0.8 % after 10 days) are short-term, not equilibrium. Coupon measurements (saturation uptake and wet DMA onset) would replace the borrowed 3.9 % / 2.6 %.
3. **Tg definitions.** DSC onset (LY 5052) and DMA E′ onset (LB2, HTP) are treated as equivalent. The HTP TDS gives 153 °C and 152 °C for the same cure, which supports this. EL160's TMA maximum is not comparable.
4. **Post-cure schedules for the tool.** LY 5052 has a full Tg-versus-schedule table: 15 rows, from 2 days at room temperature to 4 h at 130 °C. Note that 130 °C gives a lower onset than 100 °C. HTP-286 has data for one schedule only, so no partial post-cure may be offered. Its ramp is ≤ 12 °F/h (6.7 °C/h), so the climb from 60 to 135 °C alone takes about 11 h. EL160 has one stepped schedule.
5. **Freestanding post-cure.** None of the TDSs addresses demoulded, unsupported parts. EL160 says to post-cure in the mould. Common practice is to keep the oven below the part's current Tg at each step. LY 5052's table lets each step be checked, e.g. 1 day RT → 40 °C → 60 °C → 80 °C → 100 °C, where each Tg reached exceeds the next step. But each TDS row is a single step after 1 day at RT, so chaining them is an inference that needs a coupon check. Tubes can post-cure on their mandrel. For lugs, the SLA mold heat-deflection temperature must exceed the post-cure temperature, or the lugs must be demoulded first (D-019).
6. **Shrink tape.** Every option has a longer gel time than LB2 (`MAT-LB2-GEL-TIME`): LY 5052 thin-film gel starts at 5–6.5 h, HTP-286 gels at 8–10 h, EL160 at 10–14 h. So tape compaction before gel is not harder than with LB2. HTP-286 is about twice as viscous as LB2. LY 5052 and EL160 are about a third of LB2's viscosity.
7. **Lugs and steel.** No TDS gives bond data to steel or compatibility data with forged-carbon moulding. If tubes use a high-Tg resin, the lug and tack-bond resin also needs an equal or higher Tg, or the joint becomes the hot-weak link. Not assessed here; for the joints specialist.
8. **Availability.** LY 5052 is an aerospace-distributor product: $882 for a 1.75 kg kit, quote only, End User Statement required (Graco Roberts). HTP-182 is on backorder or pre-order at Rock West and Composite Envisions. EL160 is on the Easy Composites US site.
9. **EL160 is not suitable for structural tubes.** It is a tooling resin with about a quarter of LB2's tensile strength and 1–2 % elongation. It is recorded only so the tool can show why it is excluded.
