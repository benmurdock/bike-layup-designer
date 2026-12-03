# Heat effects on LB2 / carbon frames (run R-004)

Materials researcher, run R-004, 2026-12-03. Frame-agnostic. All numbers below come from `library/materials/heat-effects.yaml` (records and generated results) and `library/materials/ply-estimates-wet-layup.yaml` (`-HWR-` records). The record ID is given next to each number. To regenerate:

```
python3 calcs/materials/generate_heat_effects.py
python3 calcs/materials/generate_ply_estimates.py
python3 -m pytest calcs
```

## Plain-language summary

1. **Is heat damage permanent?** Usually not, but sometimes it is. A dry, unloaded epoxy laminate that gets warm and then cools gets its stiffness and strength back. That holds even after going a little past Tg. The damage becomes **permanent** in four cases: (a) the part carries a load while hot, so it creeps; (b) it gets within about 10 °C of Tg or above its own post-cure temperature, as seen in a wet-layup carbon/epoxy very like ours; (c) it **holds absorbed moisture and is heated past its *wet* Tg** ("thermal spike"); (d) a bonded steel insert, such as a BB shell, is cycled hot/cold and wet/dry, especially with salt.
2. **How hot does a frame get?** This is for a 40 °C day in full sun. A **black or clear-over-carbon** tube that stands still reaches about **91 °C** on its sun-facing top surface. Riding slowly into a following wind it is about 75 °C, and riding at a relaxed pace about 60 °C. A **white/light opaque** finish cuts these to about **60 / 52 / 47 °C**. Clear UV lacquer over bare carbon does **not** help, because the carbon underneath is black.
3. **Cars.** Air inside a parked car in sun reaches about 70 °C. Dark surfaces in direct sun through the glass reach 90–102 °C, which is LB2's dry Tg after the 80 °C post-cure.
4. **Moisture.** No LB2 data exist. Similar amine epoxies absorb 2.7–4.5 % water when saturated. Under owner rule D-014 the design value becomes **3.9 %** (was 1.5 %). That drops LB2's estimated wet Tg (80 °C post-cure) to **63 °C**, with an operating limit of **35 °C**.
5. **Scenario outputs.** Heat is an analysis input (owner decision D-020). The designer tool lets the user choose post-cure, resin, finish, ambient and moisture, and reports the margins. The values here are the library's default scenarios. Riding design temperature is **60 °C** (model) or **65 °C** (conservative), both for a light opaque finish at 40 °C ambient. Unloaded survival temperature is **70 °C**, with the frame shaded inside a car. For LB2 PC80 at the D-014 design moisture, both riding scenarios sit above the operating limit, and the survival scenario sits above the estimated wet Tg. Retention at 60 °C is 0.20, and the HWR ply strengths are correspondingly low. At the nominal moisture the margins are larger (see the table). Measuring moisture uptake and wet DMA Tg on cured LB2 coupons would narrow the spread between these scenarios more than anything else.

## Recommendation table

| Item | Recommendation | Record | Status |
|---|---|---|---|
| Riding design temperature, model scenario | **60 °C**, light opaque finish (solar absorptance ≤ 0.35), ambient ≤ 40 °C | `MAT-HEAT-RIDE-DESIGN-TEMP-REC` (covers `MAT-HEAT-TUBE-CROWN-LIGHT-PARKED` = 59.6 °C) | assumed, low; above MOL in all moisture cases |
| Riding design temperature, conservative scenario | **65 °C**, same conditions, inner-wall exchange reduced to 3 W/m²K | `MAT-HEAT-RIDE-DESIGN-TEMP-CONSERVATIVE` (covers `MAT-HEAT-TUBE-CROWN-LIGHT-PARKED-HIN3` = 62.1 °C) | assumed, low; retention 0 / 0.329 (design / nominal moisture), `MAT-HEAT-LB2-RETENTION-RIDECONS-PC80-*` |
| Same rule, black or clear-over-carbon finish | 95 °C scenario; above LB2 wet Tg in all moisture cases | `MAT-HEAT-RIDE-DESIGN-TEMP-BLACK` (covers `MAT-HEAT-TUBE-CROWN-BLACK-PARKED` = 90.7 °C) | assumed |
| Unloaded survival temperature | **70 °C** frame temperature (car interior, frame shaded) | `MAT-HEAT-SURVIVAL-TEMP-REC` | assumed, low; above wet Tg at design moisture, below it at nominal |
| Required margin of survival temp below dry Tg onset | ≥ 20 °C, **and** below the 80 °C post-cure, **and** below the wet Tg | `MAT-HEAT-SURVIVAL-MARGIN-DRY-TG`; actual 30 °C `MAT-HEAT-SURVIVAL-MARGIN-DRY-TG-ACTUAL` | assumed |
| Design resin moisture | 3.9 % (nominal 2.6 %) | `MAT-HEAT-RESIN-MOISTURE-DESIGN`, `-NOMINAL` | assumed, low |
| Wet Tg onset, PC80 | 63.0 °C design / 73.4 °C nominal | `MAT-HEAT-LB2-TG-WET-PC80-DESIGN`, `-NOMINAL` | estimated |
| Material operating limit, PC80 | 35.0 °C design / 45.4 °C nominal (55.7 °C at the old 1.5 %, `MAT-LB2-MOL-PC80`) | `MAT-HEAT-LB2-MOL-PC80-DESIGN`, `-NOMINAL` | estimated |
| Matrix retention at 60 °C | 0.198 design / 0.417 nominal / 0.554 at 1.5 % | `MAT-HEAT-LB2-RETENTION-RIDE-PC80-DESIGN`, `-NOMINAL`, `-M15` | estimated |
| Ply properties at the riding temperature | new `HWR` case, e.g. TW-ST low Xc 15.5, S12 2.43 MPa; UD-ST low Xc 31.4 MPa | `MAT-PLY-<TW/UD>-<ST/VB>-HWR-*` | estimated, low |

**Owner rules these numbers depend on.** Rules 1–4 are needed for the values above to be valid at all:

1. **Light-coloured opaque finish** over the whole frame: white or off-white, solar absorptance ≤ 0.35 (`MAT-HEAT-ABSORPTANCE-LIGHT`). No black, no clear coat over bare carbon, no medium grey or metallic silver. Keep it clean, since dirt raises absorptance.
2. **In a parked car: never in direct sun.** Lay the frame below window level or cover it with a light-coloured cloth. Never put anything on top of it, and never clamp or strap it under load (creep, `MAT-HEAT-REV-CREEP`).
3. **Never ridden hot from a car** (owner already agreed). Also, never ride an LB2 frame after it has been in direct sun inside a car until it has been checked (section 3).
4. **Design ambient ≤ 40 °C** (`MAT-HEAT-AMBIENT-DESIGN-DEFAULT`). For a hotter climate, read the `by_ambient` tables.
5. Optional, not recommended as a primary safeguard: "after a stop in full sun, ride gently for 3 × `MAT-HEAT-TAU-RIDE-TYPICAL`". It would allow the lower steady riding value (`MAT-HEAT-TUBE-CROWN-LIGHT-RIDE`, 52.0 °C). That is still above the MOL.

## 1. Reversibility (task 1)

| Situation | Reversible? | Evidence |
|---|---|---|
| Dry, unloaded, below Tg, then cooled | **Yes**, stiffness and strength come back | `MAT-HEAT-REV-GLASSY-REVERSIBLE`: Coppola (SPE): "reversible upon cooling of the composite below Tg", but "permanent deformation of the component may occur". Moussa et al. 2012: a cold-cure epoxy heated *above* Tg and cooled recovered fully, and 8 cycles caused no loss |
| Within ~10 °C of Tg, or above the part's post-cure temperature | **Partly no.** Fibre-dominated tension rose (extra cure), but ±45 shear strength and flexural modulus fell permanently | `MAT-HEAT-REV-WET-LAYUP-NEAR-TG`: Hong & Karbhari 2022, wet-layup carbon/epoxy, Tg 73 °C, unloaded 66 °C exposure; attributed to microcracking and fibre–matrix bond loss |
| Moist laminate heated past its **wet** Tg (thermal spike) | **No.** Raised later moisture uptake; about half of it remained after drying; strength loss | `MAT-HEAT-REV-THERMAL-SPIKE`: McKague 1978; Adamson 1982 (NASA TM-84299) |
| Moisture plasticisation and physical ageing on their own | **Yes, after drying**. Physical ageing raises yield stress and lowers ductility until the part is heated above Tg again | `MAT-HEAT-REV-MOISTURE-PLASTICISATION`: Le Guen-Geffroy 2019; Gibhardt 2022 |
| Sustained load while hot | **No**: the viscous creep strain does not recover. Creep grows steeply approaching Tg | `MAT-HEAT-REV-CREEP`: Ornaghi 2020 (qualitative; no recovery % found) |
| Bonded steel insert (BB shell), heat + wet cycling | **No.** CFRP/steel bonds lost 11 % (distilled water) and 47 % (salt water) strength per wet-dry cycle series | `MAT-HEAT-REV-METAL-INSERT`: Heshmati 2017. The steel/carbon expansion mismatch (`MAT-HEAT-T300-CTE`) cycles the bond-line stress with every heat cycle. Heating near Tg also lets residual stress relax and then re-form differently on cooling. **Joints specialist to quantify.** |

**Quantified threshold:** no source gives a validated safe margin below the wet Tg. The 20 °C margin below dry Tg (`MAT-HEAT-SURVIVAL-MARGIN-DRY-TG`) is a judgement: about 3× the 7 °C gap at which Hong & Karbhari saw permanent loss.

## 2. Frame temperatures in sun (tasks 2, 5)

### Model

`calcs/materials/solar_heating.py`. This is a steady heat balance around the circumference of a long thin-walled tube, with the sun perpendicular to its axis. It includes the absorbed beam, sky diffuse and ground-reflected sun; outside convection (Churchill–Bernstein forced, Churchill–Chu natural, blended with exponent 4, which is the lower-h choice per D-014); radiation to sky (Ta − 10 °C, per ASTM E1980) and to ground (at Ta); heat conducted around the wall (`MAT-HEAT-K-HOOP` low, from Bard et al. 2019); and radiation across the bore. The bore air is treated as still. The **hottest point (crown)** is reported, worst case over OD 25–65 mm and wall 0.8–2.5 mm (`MAT-HEAT-TUBE-OD-SWEEP`, `-WALL-SWEEP`). The worst case is the 65 mm / 0.8 mm tube.

**Checks (tests in `calcs/materials/tests/test_solar_heating.py`):**
- ASTM E1980 reference black and white at standard conditions are reproduced exactly: `MAT-HEAT-CHECK-E1980-BLACK` 355.61 K, `-WHITE` 317.76 K (published 355.61 / 317.76 K, `MAT-HEAT-E1980-REF-*`).
- Davis & Sakata (NASA CR-159296) dark-painted composite crown: model 372.8 K vs their 379 K (`MAT-HEAT-CHECK-DAVIS-SAKATA`). The model is 6 K cooler; their irradiance and sky were not visible in the text read.
- ASTM D4803 maximum rise for an insulated black panel in still air is 50 °C (`MAT-HEAT-D4803-BLACK-RISE-HORIZONTAL`). The model's black parked crown is 50.7 °C above ambient at the worst geometry, consistent.
- Air properties are cross-checked against Sutherland's law. The correlations are cross-checked against the Hilpert and Morgan forms. Energy balance closes to < 1e-6.

### Results at 40 °C ambient, 1000 W/m² (crown, worst geometry; `by_ambient` in each record gives 25–45 °C)

| Finish | Parked in sun | Riding, 1 m/s relative air | Riding, 5 m/s |
|---|---|---|---|
| Black / clear over carbon (α 0.95) | 90.7 °C `MAT-HEAT-TUBE-CROWN-BLACK-PARKED` | 75.2 °C `-BLACK-RIDE` | 60.4 °C `-BLACK-RIDE-TYPICAL` |
| Light opaque, dirty/aged (α 0.35) | 59.6 °C `-LIGHT-PARKED` | 52.0 °C `-LIGHT-RIDE` | 46.7 °C `-LIGHT-RIDE-TYPICAL` |

- **Why "parked" governs riding:** a café stop in sun lasts longer than the heating time constant (250 s for the thickest wall, `MAT-HEAT-TAU-PARKED`; thinner walls respond faster). So the rider sets off on a frame at the parked temperature, and it takes about 3 × 69 s (`MAT-HEAT-TAU-RIDE-TYPICAL`) to cool. A slow climb with a following wind can also leave very little relative airflow for several minutes.
- **Colour (task 5):** going from black (0.95) to a light opaque paint (0.35) removes most of the rise above ambient (compare the rows of the table above). Published flat-surface figures agree. Akbari et al.: "as high as 50 °C" rise for dark surfaces versus "only about 10 °C" for white. CSIRO absorptance: white 0.20, off-white 0.32, medium grey 0.47, charcoal 0.73, black 0.95. **A clear UV-protective coat over bare carbon gives no reduction.** It is transparent to sunlight, and the carbon beneath absorbs like reference black (`MAT-HEAT-ABSORPTANCE-BLACK`, assumed; no measured value for clear-coated carbon was found). Informal IR readings on painted aircraft fins rank jet black hottest and white coolest, with light silver and light grey not much cooler than mid blues (`SRC-KITPLANE-IR`).
- **Inner-wall treatment (`MAT-HEAT-H-INNER`, assumed):** heat is exchanged across the bore by linearised grey-body radiation, h_in = 4·ε·σ·Tm³. The value used is printed in each crown record's notes (5.2–8.3 W/m²K). Bore-air convection is ignored. This is a parameter of `solar_heating.tube_temperature` (`h_in`). Sensitivity, parked at 40 °C ambient (`MAT-HEAT-H-INNER-SENSITIVITY`):

| Finish | Base (radiative) | h_in = 3 W/m²K | Adiabatic bore |
|---|---|---|---|
| Light | 59.6 °C | 62.1 °C `MAT-HEAT-TUBE-CROWN-LIGHT-PARKED-HIN3` | 65.4 °C `-LIGHT-PARKED-HINADIABATIC` |
| Black | 90.7 °C | 97.5 °C `-BLACK-PARKED-HIN3` | 103.8 °C `-BLACK-PARKED-HINADIABATIC` |

  The adiabatic bore is a bound, not a physical case: a hollow tube always radiates across its bore. The 65 °C conservative riding scenario covers h_in = 3 W/m²K.
- **Limits of the model:** sun exactly perpendicular to the tube; no rider shading (conservative); ground at air temperature (hot asphalt would warm the underside); irradiance 1000 W/m² (higher at altitude, so raise `MAT-HEAT-IRRADIANCE` for mountain builds).

## 3. Car interiors and survival temperature (task 3)

- Cabin air: 47 °C (1 h average, Arizona, Vanos et al. 2018) to about 70 °C (BIKE Magazin), `MAT-HEAT-CAR-CABIN-AIR`.
- Dark surfaces in sun through glass: 69 °C dashboard average (Vanos), "often exceed 90 degrees" (BIKE), 102 °C test set point for instrument-panel tops (Q-Lab AIM box), `MAT-HEAT-CAR-SURFACE-IN-SUN`. A black frame lying in sun under a car window belongs to this group. **That is at LB2's dry Tg onset (`MAT-LB2-TG-ONSET-PC80`) and above its 80 °C post-cure. Permanent change is likely.**
- Recommended survival temperature 70 °C (`MAT-HEAT-SURVIVAL-TEMP-REC`), for a frame inside a car but out of direct sun. It is below the post-cure temperature, with 30 °C margin to dry Tg. **But it is 7.0 °C above the estimated wet Tg at the design moisture** (`MAT-HEAT-SURVIVAL-MARGIN-WET-TG-DESIGN` = −6.98 °C; nominal +3.4 °C). In that scenario a moisture-saturated frame could suffer thermal-spike damage. The margin is reported as a scenario output.

## 4. Moisture (task 4)

| Analogue resin | Water saturation | 85 % RH (Henry) | Record |
|---|---|---|---|
| Hexion RIMR135/137 (DGEBA/IPDA-POPA), 80 °C post-cure, dry Tg onset 89.4 °C | 3.0 % | 2.55 % | `MAT-HEAT-MSAT-GIBHARDT`, `MAT-HEAT-M85-GIBHARDT` |
| Sicomin SR8100/SD4772 (DGEBF/DGEBA amine) | 2.7 % (measured 1.7 % at 75 % RH, 1.0 % at 50 % RH) | 2.29 % | `MAT-HEAT-MSAT-LEGUEN`, `MAT-HEAT-M85-LEGUEN` |
| Ambient-cure wet-layup DGEBA/aliphatic amine, Tg 92 °C | 4.5 % (37.8 °C immersion) | 3.82 % | `MAT-HEAT-MSAT-HASSANPOUR`, `MAT-HEAT-M85-HASSANPOUR` |

- Henry's law (exponent 1) over-predicts: Le Guen's RH data give an exponent of 1.31 (`MAT-HEAT-RH-EXPONENT-LEGUEN`). Using exponent 1 is therefore the conservative choice.
- **D-014:** design moisture is the highest 85 % RH value, rounded up: **3.9 %** (`MAT-HEAT-RESIN-MOISTURE-DESIGN`). The nominal comparison value is 2.6 % (`-NOMINAL`).
- **Chamis wet-Tg check against measurement:** Chamis predicts 62.1 °C for the Gibhardt resin at 3.0 % (`MAT-HEAT-CHECK-CHAMIS-GIBHARDT`). Gibhardt measured 61.5–66.7 °C (`MAT-HEAT-TG-WET-GIBHARDT`), with the same Tg definition (DMA onset) as LB2's TDS. The existing R-001 model is therefore kept. The measured-slope cross-check (`MAT-HEAT-TG-SLOPE-LIT`, 4.4–20 °C per %) brackets it.
- Results for LB2 PC80: wet Tg 63.0 / 73.4 °C, MOL 35.0 / 45.4 °C, retention at 60 °C 0.198 / 0.417 (design / nominal). The temperature at which retention falls to 0.5 is 43.8 / 54.1 °C (`MAT-HEAT-LB2-T-RET50-PC80-*`). The 40–70 °C retention tables are in the retention records.
- **Time to saturate:** a 1–2 mm wall exposed inside and out takes months to approach equilibrium (diffusion coefficients for these epoxies were not tabulated in this run). So a frame should be assumed to reach equilibrium with its long-term average humidity within its first season or two.

## 5. New hot/wet riding ply case (HWR)

`calcs/materials/ply_model.py` condition `HWR`: LB2 **PC80** resin column (the post-cure D-017 makes mandatory), Tg `MAT-LB2-TG-ONSET-PC80`, moisture `MAT-HEAT-RESIN-MOISTURE-DESIGN`, temperature `MAT-HEAT-RIDE-DESIGN-TEMP-REC`. 52 records `MAT-PLY-<TW|UD>-<ST|VB>-HWR-<prop>` were **added**. All 122 existing records are unchanged (checked by `runs/R-004/scripts/check_ply_records_unchanged.py` and by `test_existing_records_unchanged_by_hwr`).

| ST low case | RTD | HW (60 °C, 1.5 %, PC60) | HWR (60 °C, 3.9 %, PC80) |
|---|---|---|---|
| Twill Xc (MPa) | 82.0 | 37.6 | 15.5 |
| UD Xc (MPa) | 158 | 74.6 | 31.4 |
| S12 (MPa) | 12.3 | 5.74 (UD) | 2.43 |

The riding temperature lies above the MOL, so these numbers rely on extrapolating the Chamis formula. They should be read as "the matrix has largely softened", not as allowables.

**Note for the CTO:** the existing RTD/HW records use the PC60 resin column (`MAT-WL-RESIN-BASIS`). D-017 makes PC80 mandatory, and PC80 has slightly lower room-temperature modulus and strengths (`MAT-LB2-*-PC80`). So the existing RTD records are slightly unconservative for a PC80 frame. They were not changed, because the brief allows additions only.

## 6. Options the evidence points to (for the CTO; not decided here)

1. **Measure LB2.** Water uptake of post-cured LB2 coupons at 85 % RH and in water, plus DMA Tg onset dry and wet. If LB2 behaves like the closest post-cured analogue, wet Tg is about 73 °C rather than 63 °C (nominal column). This is the cheapest and largest uncertainty reduction.
2. **Test at temperature.** CompositesWorld (`SRC-CW-ENV`) allows a smaller margin than 28 °C below wet Tg when elevated-temperature test data exist. Hot/wet coupon or tube tests at the riding design temperature would replace the Chamis extrapolation.
3. **Higher-Tg resin** (D-017 option a).
4. **Owner rules** (light finish, shaded car storage, ambient limit). These are needed in every option, but they do not close the gap on their own.

## References (retrieved 2026-12-03)

See `documents:` in `heat-effects.yaml` for full titles and URLs: SRC-ASTM-D4803-24, SRC-ASTM-E1980-11, SRC-AKBARI-SRI, SRC-CSIRO-COOL, SRC-DAVIS-SAKATA, SRC-KITPLANE-IR, SRC-VANOS-2018, SRC-BIKE-MAG, SRC-QLAB-AIM, SRC-GIBHARDT-2022, SRC-LEGUEN-2019, SRC-HASSANPOUR-2023, SRC-HONG-KARBHARI-2022, SRC-MOUSSA-2012, SRC-COPPOLA, SRC-MCKAGUE-1978, SRC-ADAMSON-1982, SRC-ORNAGHI-2020, SRC-HESHMATI-2017, SRC-CW-ENV, SRC-BARD-2019, SRC-T300-TDS, SRC-INCROPERA (textbook, not retrieved).
