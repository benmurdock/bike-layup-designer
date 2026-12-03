# R-004 Raw report (verbatim, as returned by materials-researcher)

## R-004 report — Design temperatures and heat effects for LB2 frames (materials-researcher, Gate G1)

Commit **eefc1b5** on `run/R-004-materials-researcher`, worktree `/home/claude/worktrees/R-004`. Not pushed or merged. `python3 -m pytest calcs` passes: 83 tests, up from 50.

### Escalations
Both escalation triggers in the brief are met.

1. **The recommended riding design temperature is above the operating limit after the 80 °C post-cure.**
   - Recommended riding design temperature (`MAT-HEAT-RIDE-DESIGN-TEMP-REC`): **60 °C**. It only holds with a light opaque finish and ambient ≤ 40 °C.
   - Operating limit (MOL) at the D-014 design moisture: **35.0 °C** (`MAT-HEAT-LB2-MOL-PC80-DESIGN`).
   - MOL at the nominal moisture: 45.4 °C. MOL at the old 1.5 %: 55.7 °C.
   - Matrix retention at 60 °C is 0.198 at design moisture (`MAT-HEAT-LB2-RETENTION-RIDE-PC80-DESIGN`). With that, the new hot/wet riding ply case (HWR) gives very low allowables. For example, ST low case: twill Xc 15.5 MPa, S12 2.43 MPa.
   - With a black or clear-over-carbon finish the same rule gives 95 °C (`MAT-HEAT-RIDE-DESIGN-TEMP-BLACK`). That is above the wet Tg and close to the dry Tg, so it is not feasible.
   - **As things stand, an LB2 frame designed under D-014 is not shown to be adequate in summer sun.**
2. **Unloaded storage at car temperatures can plausibly cause permanent damage.**
   - Dark surfaces in sun behind car glass reach 90–102 °C (`MAT-HEAT-CAR-SURFACE-IN-SUN`). That is at the PC80 dry Tg onset and above the 80 °C post-cure.
   - Even a shaded frame at the recommended 70 °C survival temperature is **7.0 °C above the estimated wet Tg** at design moisture (`MAT-HEAT-SURVIVAL-MARGIN-WET-TG-DESIGN` = −6.98 °C).
   - Heating a moisture-laden laminate past its wet Tg ("thermal spike") causes permanent damage (McKague 1978; Adamson, NASA TM-84299).
   - Unloaded exposure 7 °C below Tg already caused permanent loss of shear strength in a very similar wet-layup carbon/epoxy (Hong & Karbhari 2022).
3. **Smaller items:**
   - The existing RTD and HW ply records use the PC60 resin column. D-017 makes PC80 mandatory, and PC80 has slightly lower room-temperature modulus and strength, so those records are slightly unconservative. I did not change them, because the brief allows additions only.
   - The bonded steel BB shell needs a joints-specialist check for heat and wet cycling. Heshmati 2017 reports 11 % / 47 % (distilled / salt water) strength loss in CFRP/steel bonds after wet-dry cycling.

### Summary
- **Reversibility.** Heat softening below Tg is reversible for a dry, unloaded laminate. It is not reversible in four cases: under sustained load (creep), near Tg or above the part's post-cure temperature, when a moist laminate goes past its wet Tg, or at bonded metal inserts under cycling.
- **Frame temperature model.** I built a tested model of a thin-walled tube heated by the sun. It reproduces the ASTM E1980 reference black and white temperatures exactly (355.61 K / 317.76 K). It agrees with the ASTM D4803 50 °C rise and comes within 6 K of the Davis & Sakata (NASA CR-159296) value.
- **Hottest-point temperatures at 40 °C ambient** (worst tube geometry):

| Finish | Parked in sun | Riding, 1 m/s air | Riding, 5 m/s air |
|---|---|---|---|
| Black / clear over carbon | 90.7 °C | 75.2 °C | 60.4 °C |
| Light opaque (absorptance 0.35) | 59.6 °C | 52.0 °C | 46.7 °C |

- **Why parked governs riding.** A café stop in sun lasts longer than the 250 s heating time constant, so riding starts at the parked temperature.
- **Colour.** A clear UV coat over carbon gives no reduction; only light opaque paint helps.
- **Moisture.** Similar amine epoxies absorb 2.7–4.5 % water at saturation. Under D-014 the design value is 3.9 % (nominal 2.6 %). The Chamis wet-Tg formula predicts 62.1 °C for the closest measured analogue, which measured 61.5–66.7 °C, so the R-001 model is kept.

### Recommendation table
| Item | Value | ID |
|---|---|---|
| Riding design temperature | 60 °C (light opaque finish, absorptance ≤ 0.35, ambient ≤ 40 °C) | `MAT-HEAT-RIDE-DESIGN-TEMP-REC` |
| Survival temperature (unloaded) | 70 °C, frame shaded inside the car | `MAT-HEAT-SURVIVAL-TEMP-REC` |
| Required margins for survival | ≥ 20 °C below dry Tg (actual 30 °C), below the 80 °C post-cure, and below wet Tg (**not met**) | `MAT-HEAT-SURVIVAL-MARGIN-DRY-TG`, `-ACTUAL`, `-WET-TG-*` |
| Wet Tg, design / nominal moisture | 63.0 / 73.4 °C | `MAT-HEAT-LB2-TG-WET-PC80-DESIGN/-NOMINAL` |
| Retention at 60 °C, design / nominal / 1.5 % | 0.198 / 0.417 / 0.554 | `MAT-HEAT-LB2-RETENTION-RIDE-PC80-*` |

Owner rules these values depend on:
- Light opaque finish: no black, no clear coat over bare carbon, no medium grey or silver.
- In a car, never in direct sun. Nothing on top of the frame, and no straps or clamps under load.
- Never ridden hot from a car.
- Design ambient ≤ 40 °C. The `by_ambient` tables cover 25–45 °C.
- Optional rule "after a sunny stop, ride gently for 3 time constants" (3 × `MAT-HEAT-TAU-RIDE-TYPICAL`). I do not recommend relying on it.

### Files written
- `library/materials/heat-effects.yaml` (new: sources, input records, 28 generated results)
- `library/materials/HEAT.md` (new: plain-language summary first, then detail)
- `calcs/materials/solar_heating.py` (new)
- `calcs/materials/generate_heat_effects.py` (new)
- `calcs/materials/knockdowns.py` (added `moisture_at_rh`, `tg_wet_linear_c`, `temperature_for_retention_c`)
- `calcs/materials/ply_model.py` and `generate_ply_estimates.py` (new condition `HWR`; also loads heat-effects records)
- `calcs/materials/tests/test_solar_heating.py`, `test_heat_effects.py` (new)
- `library/materials/ply-estimates-wet-layup.yaml`: 52 `MAT-PLY-*-HWR-*` records added; the 122 existing records are unchanged
- `runs/R-004/scripts/check_ply_records_unchanged.py` and its `_output.txt`

### Key results (with IDs)
- Crown temperatures: `MAT-HEAT-TUBE-CROWN-{BLACK,LIGHT}-{PARKED,RIDE,RIDE-TYPICAL}` (values in the table above).
- Time constants: `MAT-HEAT-TAU-PARKED` 250 s, `MAT-HEAT-TAU-RIDE-TYPICAL` 69 s.
- Moisture at 85 % RH: `MAT-HEAT-M85-GIBHARDT` 2.55 %, `-LEGUEN` 2.29 %, `-HASSANPOUR` 3.82 %.
- Moisture exponent fitted to Le Guen's humidity data: `MAT-HEAT-RH-EXPONENT-LEGUEN` 1.31.
- Chamis check against measured wet Tg: `MAT-HEAT-CHECK-CHAMIS-GIBHARDT` 62.1 °C.
- Temperature at which retention falls to 0.5: `MAT-HEAT-LB2-T-RET50-PC80-DESIGN/-NOMINAL` 43.8 / 54.1 °C.
- HWR ply case, ST low: TW Xc 15.5, UD Xc 31.4, S12 2.43 MPa.

### Assumptions
All are `assumed` records, set at the conservative end: clear-coated carbon absorbs like reference black (0.95); light paint absorptance 0.35; design ambient 40 °C (owner input); irradiance 1000 W/m², diffuse 100 W/m², albedo 0.2; minimum relative air while riding 1 m/s; hoop conductivity low end 0.5 W/m·K; Henry's law exponent 1 at 85 % RH; post-cure assumed not to reduce water uptake; survival margin 20 °C below dry Tg; survival temperature = cabin air (frame shaded); Chamis retention used above the MOL (extrapolation).

### Open questions
- Owner: design ambient for this rider's climate; whether a light opaque finish is acceptable.
- CTO: path for escalation 1 — measure LB2 moisture uptake and wet DMA Tg on coupons; hot/wet testing at temperature; or a higher-Tg resin.
- Joints specialist: bond-line stress cycling at the steel BB shell from heat and wet cycling.
- CTO: whether to regenerate the RTD/HW records on the PC80 basis.
- `library/materials/METHOD.md` needs a pointer to HEAT.md (outside my output paths).
- Glossary proposals: riding design temperature, survival temperature, wet Tg, thermal spike, solar absorptance.

### Confidence and what the verifier should check first
Medium on the temperature model; low on moisture (no LB2 data); low on reversibility thresholds.
1. Re-read Hassanpour Table 2 (4.496 % at 37.8 °C) — sets design moisture.
2. Re-read Gibhardt's wet Tg range and Tg definition.
3. Check the Hong & Karbhari 66 °C findings (size of shear decrease).
4. Check air properties and correlations in `solar_heating.py` against Incropera (entered from memory).
5. Check the Q-Lab 102 °C instrument-panel set point and BIKE Magazin figures.
6. Check whether the D-014 stacking for moisture is the intended reading of the owner's rule.

---
## CTO check (2026-12-03 ~11:20 ET)
`pytest calcs`: 83 passed; existing ply records confirmed unchanged by the author's script. CTO sensitivity read of `by_ambient`: light finish parked in sun reaches 46.7 / 51.0 / ~55 / 59.6 °C at 25 / 30 / 35 / 40 °C ambient; operating limit is 45.4 °C even at nominal moisture, so the escalation does not hinge on the stacked moisture assumption. Sent to V-005 for blind verification; resin alternatives commissioned as R-006.
