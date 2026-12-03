# V-005 Raw report (verbatim, as returned by verifier, model sonnet)

**Overall result: PASS WITH NOTES (2 escalations).** Commit 3e823f3 on run/V-005-verifier.

**Summary**
- All source values I could reach match the originals.
- Moisture, wet Tg, MOL and retention reproduce exactly with my own code.
- Tube crown temperatures reproduce within 2.3 K, but only under an inner-wall heat-exchange assumption (h_in about 8 W/m2K) that the yaml does not state. With weaker inner coupling the claimed parked temperatures come out more than 3 K too low.

**Files written**
- library/verification/VER-005.md
- runs/V-005/scripts/: ver_tube_heat.py, ver_sweep.py, ver_sens.py, ver_moisture.py, and their *_output.txt files

**Key results**
- **Sources:**
  - Hassanpour Table 2 (4.338 / 4.496 / 4.546 %), Gibhardt (3.0 %; Tg 89.4 dry, 61.5-66.7 wet; E' onset definition), Le Guen Table 1 (2.7 / 1.7 / 1.0 %), Hong & Karbhari 66 C values, Adamson thermal spike, Q-Lab 102 / 93 C, BIKE Magazin, ASU, ASTM D4803 and E1980, Akbari and CSIRO all match.
  - Davis-Sakata 379 K at 318 K ambient matches the source.
  - Hong & Karbhari's 66 C shear loss is genuinely not quantified in the text (figure only).
  - Hassanpour's 92 C dry Tg is quoted from another study.
  - BIKE Magazin itself says carbon frames are "unaffected".
- **Solar model (own 2-D hoop finite-difference model, Churchill-Chu / Churchill-Bernstein):**
  - E1980 black 355.607 K and white 317.757 K reproduce.
  - With h_in = 8, all six crown tables across 25-45 C agree within +2.3 K (black parked 92.7 vs 90.7 C, light parked 59.9 vs 59.6 C, riding cases within 0.5 K).
  - With h_in = 3: black parked 98.6, light parked 62.6 C.
  - With an adiabatic inner wall: black parked 103.8, light parked 65.4 C.
  - Light parked with 1100 W/m2, ground +20 K, albedo 0.3 is 64.3 C (65.0 at h_in 5).
  - The Davis-Sakata flat-plate check is 6 K below the source at hc 5.
- **Moisture and Tg:** M85 3.82 / 2.55 / 2.29 %, wet Tg 63.0 / 73.4 C, MOL 35.0 / 45.4 C, retention at 60 C 0.198 / 0.417 / 0.554, and the full retention tables, survival margins and T(ret 0.5) all reproduce.
- **Recommendation review:**
  - The 60 C riding design temperature for a light finish is the model's own value (59.6 C) with 0.4 K margin. It is not conservative against reasonable parameter changes (+2 to +5 K). I recommend 65 C.
  - 70 C unloaded survival is reasonable for a shaded car interior, and conservative against dry Tg. It is not conservative against thermal spike at design moisture (wet Tg 63 C), which the author already escalates.
  - "LB2 not shown adequate in summer sun" is robust and does not rest on stacked worst cases. A 28 K margin at 60 C needs resin moisture of 1.1 % or less. The R-001 figure of 1.5 % already fails, and the nominal 2.6 % gives retention 0.42. It softens only at 30 C ambient or below with moisture about 2 % or less.
  - Black or clear-over-carbon finish is infeasible for any moisture of 1.1 % or more.
  - The 3.9 % design moisture is itself a stacked case (Le Guen's power law gives 2.0 % at 85 % RH). It affects how severe the strength loss is, not the conclusion.

**Assumptions**
- Sun at zenith, perpendicular to the tube axis.
- Ground at ambient plus the stated sensitivities.
- Air properties from Incropera A.4 values I entered myself.
- Chamis polynomial evaluated on degF, as the claim states.

**Open questions**
- Which inner-surface treatment does the author's model use?
- What are the HWR ply records at the retained values? I did not recompute them; they depend on retention values I did verify and on the ply model checked in VER-002.
- Not checked: Gibhardt 9.7 slope, Hong figures, Moussa, Coppola, Ornaghi, Bard, T300 TDS, KITPLANE, Incropera as printed.

**Escalations**
1. The claimed parked crown temperatures rest on an unrecorded inner-wall coupling assumption. Under plausible alternatives (h_in 3 to adiabatic) the light parked crown is 62-65 C, above the 60 C recommendation, and black parked is 96-104 C. The author should record h_in and its basis. I suggest the CTO and owner consider 65 C as the light-finish design temperature.
2. Design ambient and moisture are owner inputs. At ambient 35 C or above and moisture 1.1 % or more, LB2 fails the 28 K operating-limit rule at 60 C. An LB2 coupon test (moisture uptake plus wet DMA Tg) is the highest-value next step.

**Independence note**
I read HEAT.md from the R-004 branch after recording my numbers; it does not describe the inner-surface treatment. A follow-up command that also tried to grep the author's solar_heating.py was blocked by the permission system. I did not retry it and saw no author code. I did not modify the staged files.

**Confidence**
High on source transcription, moisture and Tg arithmetic. Medium on absolute tube temperatures: they are sensitive to the inner-wall assumption, irradiance, ground temperature and sky depression.

---
## CTO note (2026-12-03 ~11:55 ET)
Per D-020 heat is a scenario input. Handling: R-004 rework-1 records the inner-wall coupling as an explicit, user-settable input with basis, and makes the riding design temperature a scenario value (60 °C model value; 65 °C offered as the conservative scenario). No change to project direction.
