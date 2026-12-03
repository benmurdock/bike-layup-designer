# Materials method note: wet-layup ply property estimates

Run R-001 (materials-researcher), with CTO addenda 1 (process = shrink tape) and 2 (owner rule D-014). Retrieved 2026-12-02.

This note explains how `library/materials/ply-estimates-wet-layup.yaml` is produced. Every number in that file comes from `calcs/materials/generate_ply_estimates.py`, which reads input records by ID from the four YAML files in this folder. To change a result, change an input record and rerun:

```
python3 calcs/materials/generate_ply_estimates.py     # from repository root
python3 -m pytest calcs/materials                     # 50 tests, incl. published examples
```

`test_stored_results_match_code` fails if the YAML results and the code ever disagree.

## 1. What is estimated and how it is organised

- **Plies:** (TW) Easy Composites 200 g/m² 2x2 twill 3k, modelled as one balanced fabric ply; (UD) TotalBoat 9.4 oz UD.
- **Processes:** **ST = wet layup on a mandrel with heat-shrink tape, the owner's confirmed process and the nominal one.** VB = vacuum-bagged wet layup, kept only as a *secondary comparison*.
- **Conditions:** RTD = room temperature, dry. HW = hot/wet at `MAT-WL-HOTWET-TEMP` (60 °C) with `MAT-WL-HOTWET-MOISTURE` (1.5 % moisture in the resin).
- **Cases:** `low / nominal / high` are *property cases*. The low case stacks every unfavourable input at once (lowest Vf, most voids, worst efficiencies, largest misalignment, most weft, lowest fibre factor). This is deliberately conservative. Thickness, density and ν12 run the other way, so those records carry a `by_case` map. **Use a whole case set together.**
- **Design use (CLAUDE.md, D-002, D-014):** design checks use the **low** case of **ST**, and **HW** for strengths. Nominal and high are kept for comparison.
- **IDs:** `MAT-PLY-<TW|UD>-<ST|VB>-<RTD|HW>-<E1|E2|G12|NU12|T-PLY|DENSITY|XT|XC|YT|YC|S12|EPS1T|EPS1C>`.
- **Resin basis:** LB2 TDS column "+8 h at 60 °C" (`MAT-WL-RESIN-BASIS`). **No result applies to a part cured at room temperature only.** That cure has no published Tg.

## 2. Inputs and where they come from

| Input | Record(s) | Status |
|---|---|---|
| LB2 modulus, strengths, Tg (3 post-cures) | `MAT-LB2-*-PC40/60/80` | datasheet (TDS v1.0, 29/05/2025, p.2) |
| LB2 Poisson's ratio, cured density | `MAT-LB2-POISSON`, `MAT-LB2-DENSITY-CURED` | assumed |
| Twill areal weight, weave, ends/picks, fibre E and strength | `MAT-ECTW200-*` | datasheet (product page; no TDS exists) |
| Twill fibre density, Ef2, Gf12, νf12 | `MAT-ECTW200-FIBER-*` | literature (Toray T300 TDS; Autodesk Helius generic standard-modulus fibre) |
| UD areal weight | `MAT-TBUD94-AREAL-WEIGHT` | datasheet (9.4 oz; oz/yd² from reseller mirror) |
| UD fibre properties | `MAT-TBUD94-FIBER-*` | literature stand-in (Toray T300), fibre unidentified |
| Vf, voids, efficiencies, crimp, misalignment, weft fraction, model factor | `MAT-WL-*` | assumed, anchored on literature |
| Anchors | `MAT-LIT-*` | literature |

## 3. Equations

kf = Vf, km = 1 − Vf − Vv (Vv = void fraction). Matrix properties are first multiplied by the hot/wet retention R (section 5) for HW.

### 3.1 Stiffness (UD ply, or one direction of the twill)

- **E1, rule of mixtures:** E1 = η_E · [Vf (1 − w) Ef1 + km Em]. Here w = weft/binder fraction (UD only, `MAT-WL-UD-OFFAXIS-FRACTION`) and η_E = misalignment efficiency (UD only, `MAT-WL-E1-EFFICIENCY-UD`). Basis: Kaw, *Mechanics of Composite Materials* 2nd ed., eq. for E1 (Example 3.3). Cross-check: Toray T300/#2500 measured E1 is 1.01 × fibre-only ROM (`MAT-WL-E1-ROM-CHECK-PREPREG`).
- **E2 and G12:** two published semi-empirical models are computed:
  - Chamis (NASA TM-83320, 1983): E22 = Em / [1 − √kf (1 − Em/Ef22)], G12 = Gm / [1 − √kf (1 − Gm/Gf12)].
  - Halpin-Tsai with the Hewitt–de Malherbe reinforcing factor, ξ = 2 + 40Vf¹⁰ for E2 and 1 + 40Vf¹⁰ for G12 (Kaw Example 3.8; Tufts EMEC-0656 notes).
  - **D-014:** the *lower* of the two is used. At these Vf the two agree within a few percent.
  - Voids then multiply E2 and G12 by (1 − 2Vv) (`MAT-WL-VOID-MODULUS-COEFF`, assumed).
- **ν12:** rule of mixtures.
- Gm = Em / 2(1+νm).

### 3.2 Strength (UD ply, or the UD-equivalent sub-ply of the twill)

- **Xt:** Xt = k_t · Vf (1 − w) · Xf · f_JW,fibre. k_t = translation efficiency (`MAT-WL-XT-EFFICIENCY`, 0.50/0.70/0.85), bracketed by two anchors computed in code: Toray T300/#2500 prepreg = 0.859 (`MAT-WL-XT-EFFICIENCY-ANCHOR-PREPREG`) and wet-layup vacuum-bag T300 UD (Abdurohman et al. 2026) = 0.513 (`...-ANCHOR-WETLAYUP`). Xf includes a fibre lot/handling factor (`MAT-WL-FIBER-STRENGTH-FACTOR-TW/UD`).
- **Yt, Yc, S12, Chamis (TM-83320):** S = [1 − (√kf − kf)(1 − Pm/Pf)] · Sm · m · f_JW. Pm/Pf = Em/Ef22 for Yt and Yc, Gm/Gf12 for S12. Sm = LB2 tensile, compressive and "shear" strength. m = model factor 0.6/0.8/1.0 (`MAT-WL-MATRIX-STRENGTH-MODEL-FACTOR`). It covers the fact that Chamis assumes a well-made ply, while measured wet-layup transverse and shear strengths are much lower.
- **Xc, fibre kinking (Budiansky 1983; Budiansky & Fleck 1993):** Xc = τy / (γy + φ0), with τy = S12 and γy = S12/G12. φ0 = initial misalignment (`MAT-WL-MISALIGNMENT-UD/TW`). With φ0 = 0 this reduces to Rosen's Xc = G12 (tested). **D-014:** Xc is also capped at Xt. Kinking was chosen because it links compressive strength to the matrix shear properties. That makes it respond correctly to voids and to heat, the two biggest risks here.
- **Voids, Judd & Wright (1978):** f_JW = 1 − 0.07 × (void %) up to 4 %, then half that rate (`MAT-WL-VOID-STRENGTH-RATE`; the half rate is assumed, the source says only that the rate "diminishes"). Fibre-dominated Xt gets half the rate (`MAT-WL-VOID-FIBER-STRENGTH-RATE-FACTOR`).

### 3.3 Twill fabric ply

The balanced 2x2 twill (ends = picks = 5/cm) is modelled as a symmetric 0/90 cross-ply of two UD sub-plies at the fabric's Vf, using in-plane CLT (A-matrix / t). The cross-ply E, ν and G are checked against an independent numpy CLT inversion in the tests. Crimp knockdowns are then applied:

- E1 = E2 = E_crossply · k_E (`MAT-WL-CRIMP-MODULUS-TW` 0.90/0.94/0.98); G12 is not reduced.
- Xt = Yt = E_crossply · (Xt_UD / E1_UD) · k_T (`MAT-WL-CRIMP-TENSION-TW` 0.85/0.90/0.95). This is first-fibre failure at the UD failure strain.
- Xc = Yc = E_crossply · (Xc_UD / E1_UD) · k_C (`MAT-WL-CRIMP-COMPRESSION-TW` 0.75/0.85/0.95; the low value follows Adams 1995, where removing axial crimp in braids gave ~30 % more compressive strength).
- S12 = sub-ply S12 (matrix-dominated; no credit taken for the weave).

The crimp factors are **assumed**. No quantitative source for twill crimp was retrievable in this run.

### 3.4 Thickness and density

t_ply = areal weight / (ρf · Vf). ρ = Vf ρf + (1 − Vf − Vv) ρm. Inverse check: `vf_from_thickness`. The twill's listed 0.28 mm "consolidated thickness" implies Vf ≈ 0.40 (`MAT-ECTW200-VF-IMPLIED-BY-THICKNESS`). The UD thickness uses the full 9.4 oz areal weight, including any weft.

## 4. Fibre volume fraction and voids for shrink tape (addendum 1, item 2)

**No published Vf or void data were found for wet layup consolidated with shrink tape.** Published shrink-tape work is on prepreg or thermoplastic tape (e.g. von Heusinger et al., ECCM21 2024, DLR; Fetecau, TU Delft/DLR MSc 2025). Those studies show that higher tape tension and more layers give less porosity, but never a pore-free laminate. Easy Composites' tube tutorial uses prepreg. In its comments, EC suggests wet layup plus shrink tape as a non-prepreg alternative, without data.

The estimate therefore rests on:

1. **Pressure.** Hoop tension in wound tape gives p = n·F_w/R (`knockdowns.shrink_tape_pressure`). With a polyester Hi-Shrink tape's maximum shrink force of 1.5 N/mm (`MAT-LIT-HISHRINK-FORCE`) and 2 layers (50 % overlap), p ≈ 0.30 / 0.20 / 0.15 / 0.12 MPa at R = 10 / 15 / 20 / 25 mm (`MAT-WL-SHRINK-PRESSURE-R*`). That is about 1.2–3 atmospheres, so comparable to or above a vacuum bag on small tubes. These are upper bounds: they need full shrink temperature, and pressure falls as 1/R on large tubes.
2. **No air removal and no bleeder.** Unlike a vacuum bag, trapped air is not pulled out, and excess resin can leave only at the tape edges.
3. **Anchors:** Gurit Guide p.5 (hand lay-up FVF ~30–40 %); Abdurohman et al. 2026 (T300 12K UD wet layup: hand Vf 0.269 / voids 9.1 %; vacuum bag Vf 0.379 / voids 8.0 %).

Result: **Vf 0.30 / 0.38 / 0.45 and voids 10 / 6 / 3 %** (`MAT-WL-VF-SHRINK`, `MAT-WL-VOID-SHRINK`; the low property case uses Vf 0.30 and 10 % voids, per D-014). Confidence is low.

How mandrel and tape practice moves these numbers (qualitative, from the same sources):
- More tape tension, more overlap, more layers → higher Vf and fewer voids.
- Larger tube radius → less pressure.
- Excess resin applied → lower Vf.
- Wrinkles under tape on tapered or shaped sections → local resin pools and fibre waviness (hurts Xc most).
- A rigid mandrel gives inside-out compaction only from the tape. The resin that is squeezed out must have a path out.

**Recommendation:** replace both records with measured values. Make a test tube or flat panel by the real process. Measure cured thickness per ply (`vf_from_thickness`) or do a burn-off, and section it to see the voids. This single measurement removes the largest uncertainty in every ply property.

## 5. Hot/wet model and Tg (escalation)

- Wet Tg (Chamis): Tgw = (0.005 M² − 0.10 M + 1) · Tgd, with temperatures in °F as in Chamis's worked examples. Tested against Chamis & Smith NASA TM-82882 appendix: 430 °F, 0.7 % gives ≈ 402 °F. **D-014:** the 0.005 coefficient (TM-83320 as usually quoted) gives a lower Tgw than the 0.01 reading of TM-82882's scan, so it is used.
- Matrix retention: R = √[(Tgw − T)/(Tgd − T0)], applied to Em, Gm and all resin strengths before micromechanics. R = 0 at or above Tgw.
- Material operating limit (MOL) = wet Tg − 28 °C (CompositesWorld "Environmental testing of composites").

Results (`MAT-LB2-TG-WET-*`, `MAT-LB2-MOL-*`, `MAT-LB2-HW-RETENTION-*`, with a 40–80 °C table in each retention record):

| LB2 post-cure | Dry Tg onset | Est. wet Tg | MOL | Retention at 60 °C |
|---|---|---|---|---|
| +24 h 40 °C | `MAT-LB2-TG-ONSET-PC40` | `MAT-LB2-TG-WET-PC40` | `MAT-LB2-MOL-PC40` | `MAT-LB2-HW-RETENTION-PC40` (0, above wet Tg) |
| +8 h 60 °C (basis) | `-PC60` | `-PC60` | `-PC60` | `-PC60` |
| +4 h 80 °C | `-PC80` | `-PC80` | `-PC80` | `-PC80` |

For context on frame temperatures: ASTM D4803-24 gives up to a 50 °C rise above ambient for a black horizontal surface in still air (41 °C vertical). A car interior can reach ~70 °C, and black surfaces inside it >90 °C (BIKE magazine, 2026). **Even the best LB2 post-cure gives a MOL below the 60 °C hot/wet design temperature used here.** The frame can get hotter than 60 °C. This is reported as an escalation, not resolved here.

## 6. Shrink-tape heat vs LB2 (addendum 1, item 3)

| Tape (examples) | Shrink temperature | Source |
|---|---|---|
| Easy Composites CST, polypropylene 38 µm | rated shrink (up to 5 %) at 130 °C; 130 °C max | `MAT-LIT-EC-SHRINK-TAPE` |
| R&G / Dunstone-type Hi-Shrink, polyester 50 µm, PTFE-coated | onset 65 °C, max use 165 °C, max force 1.5 N/mm | `MAT-LIT-HISHRINK-FORCE` |

LB2 facts: pot life 20–23 min and gel 4.5–5.1 h at 20 °C (page vs TDS; D-014 values in `MAT-LB2-POT-LIFE`, `MAT-LB2-GEL-TIME`). Highest temperature in any LB2 document: 80 °C (cure cycle #2), and only after 16 h at room temperature. **The TDS gives no data for heating uncured LB2.**

Assessment:
1. **Compaction only works while the resin is liquid.** If the tape is shrunk during the post-cure, after the room-temperature gel, it consolidates nothing. It only holds the shape. So any shrinking must happen in the first hours, before gel.
2. **Heating uncured LB2 to 65–130 °C is outside the TDS.** Expected effects (general epoxy behaviour, not LB2 data):
   - Viscosity falls sharply, so resin thins, drains to the low side of a static mandrel and runs out at tape edges. This lowers Vf locally and can leave dry, resin-starved areas.
   - Gel time shortens greatly, so there is less time to finish wrapping.
   - Exotherm: there is a risk in thick sections or where resin pools. It is low in a thin wall on a metal mandrel, but **never heat mixed resin in a cup**.
   - Heating fast to 130 °C (the PP tape's rated shrink) also exceeds the 80 °C maximum of the TDS cure cycle while the resin is ungelled. That may give a different (possibly lower or more porous) cured state than the TDS properties assume.
   - Air trapped under the tape expands with heat and can grow voids before gel.
3. **Lower-risk practice options for the owner and the test engineer to evaluate. These are not validated.**
   - (a) Get compaction mainly from high, even hand tension with large overlap, and do not heat before gel.
   - (b) Use a low-onset polyester tape and only warm gently (≤ 60 °C, briefly) right after wrapping, while rotating the mandrel. Then gel at room temperature and post-cure to cycle #2 with the tape still on.
   - (c) Trial on a short sample first and measure Vf and voids (section 4).
4. **Verdict:** not shown to be incompatible, but **unproven, and outside the resin maker's data**. Escalated for a process trial before G2. All ST ply estimates assume the trial will give at least the low-case Vf and void values.

## 7. Where owner rule D-014 was applied (addendum 2)

- Design values = low case of ST (lowest Vf, highest voids, every efficiency at its low end, stacked).
- Vf and voids for shrink tape set at or below vacuum-bag values when data were missing; the low case uses Vf 0.30 and 10 % voids.
- E2 and G12: lower of Chamis and Halpin-Tsai.
- Xc capped at Xt.
- Wet Tg coefficient 0.005, not 0.01 (lower wet Tg).
- Hot/wet retention applied to every matrix-dominated property, including Xc through kinking.
- LB2 working times: product page and TDS differ. The harder-to-pass value is recorded: shorter pot life and gel time from the product page, longer demould from the product page (`MAT-LB2-POT-LIFE`, `-GEL-TIME`, `-DEMOULD-TIME`). Both values are kept in each record.
- Resin cured density: the heavier value is used in the low case (conservative mass).
- TotalBoat fibre: unknown, so a larger strength knockdown (0.75 low) and a 5 % weft fraction in the low case.
- Forged carbon design ranges: low ends set well below industrial HexMC data.

## 8. Known limitations (verifier, please check)

- Many inputs are `assumed` with low confidence: Vf/voids for shrink tape, efficiencies, crimp factors, model factor, misalignment and hot/wet moisture. The stacked low case may be very conservative. Taken alone it could look implausibly low: twill ST RTD low Xc ≈ 82 MPa and S12 ≈ 12 MPa. That is intentional under D-014, but coupon data should replace it.
- Chamis strength equations and the Chamis hygrothermal formula were taken from secondary descriptions. The NTRS scan of TM-83320 could not be read. The wet-Tg formula was checked against one worked example in TM-82882.
- LB2 TDS values were read through a web text extractor; the working-time row was run together. Re-read against the PDF.
- Abdurohman et al. (2026) report wet-layup E1 at only ~0.38 of the rule of mixtures. That is not used (it looks like a test artefact), but it is a warning that hand-made UD can perform far below theory.
- Through-thickness properties (E3, ILSS) are not estimated. The tube analyst should not need them for membrane checks. Bonded and lugged joints will, so they are left to the joints specialist.
- Fatigue and creep near Tg are not modelled. Creep at a sustained 60 °C under bolt or clamp loads could matter.

## 9. References (all retrieved 2026-12-02 unless noted)

1. Easy Composites, LB2 TDS v1.0 (29/05/2025): https://media.easycomposites.us/datasheets/EC-TDS-LB2-Epoxy-Laminating-Bio-Resin.pdf ; product page https://www.easycomposites.us/LB2-epoxy-laminating-resin
2. Easy Composites 200 g Black Stuff twill: https://www.easycomposites.us/200g-black-stuff-22-twill-3k-carbon-fiber-cloth ; https://www.easycomposites.co.uk/200g-black-stuff-22-twill-3k-carbon-fibre-cloth
3. TotalBoat UD: https://www.totalboat.com/products/unidrectional-weave-carbon-fabric ; mirror https://reach.dog/shop/totalboat/products/unidrectional-weave-carbon-fabric
4. Toray T300 TDS: https://www.toraycma.com/wp-content/uploads/T300-Technical-Data-Sheet-1.pdf
5. Autodesk Helius PFA default constituent properties: https://help.autodesk.com/cloudhelp/2019/ENU/ACMPAN/files/GUID-A2495083-07A8-44B4-9F19-F80E0BFC96F4.htm
6. Kaw A.K., *Mechanics of Composite Materials*, 2nd ed., CRC/Taylor & Francis 2006, Ch. 3, Examples 3.3–3.8 (copy read at https://structures.dhu.edu.cn/_upload/article/files/e1/14/edc3035b487bb31641b4cc33e84d/476bb6fd-bcf2-49fd-b0a9-fd9d24d3c317.pdf)
7. Tufts EMEC-0656 Composite Materials notes W8: https://gennonotes.github.io/EMEC-0656/CompMat-W8.pdf
8. Chamis C.C., "Simplified composite micromechanics equations for hygral, thermal and mechanical properties", NASA TM-83320, 1983: https://ntrs.nasa.gov/citations/19830011546
9. Chamis C.C. & Smith G.T., "Environmental and high-strain rate effects on composites for engine applications", NASA TM-82882, 1982: https://ntrs.nasa.gov/api/citations/19820023573/downloads/19820023573.pdf
10. Budiansky B., "Micromechanics", Computers & Structures 16:3–12, 1983; Budiansky B. & Fleck N.A., "Compressive failure of fibre composites", J. Mech. Phys. Solids 41(1):183–211, 1993 (not retrieved in this run; standard references).
11. Judd N.C.W. & Wright W.W., SAMPE Journal 14(1):10–14, 1978, as quoted at https://ecm-academics.plymouth.ac.uk/jsummerscales/MATS347/MATS347A3%20IfaceMeso.htm
12. Gurit, *Guide to Composites*: https://www.gurit.com/wp-content/uploads/2022/12/guide-to-composites-1.pdf
13. Abdurohman K. et al., Automotive Experiences 9(2):365–393, 2026: https://journal.unimma.ac.id/AutomotiveExperiences/article/download/16310/7014/68966
14. Adams D., "Effects of yarn crimping on braided composite design allowables", NASA-ODU ASEE 1995: https://ntrs.nasa.gov/citations/19960020756
15. CompositesWorld, "Environmental testing of composites": https://compositesworld.com/articles/environmental-testing-of-composites ; "Glass transition temperature testing of composites": https://compositesworld.com/articles/glass-transition-temperature-testing-of-composites
16. ASTM D4803-24 (preview): https://cdn.standards.iteh.ai/samples/117373/b0a4aa3b550c46e69cb1695a39b3ed3b/ASTM-D4803-24.pdf
17. Fuchs M., BIKE magazine, 2026-08-05: https://www.bike-magazin.de/en/magazine/backgrounds/storing-mountain-bikes-in-a-hot-car-these-parts-will-be-damaged-but-these-won-t/
18. Easy Composites shrink tape: https://www.easycomposites.co.uk/composites-shrink-tape ; roll-wrapped tube tutorial https://www.easycomposites.co.uk/learning/how-to-make-a-roll-wrapped-carbon-fibre-tube
19. R&G Hi-Shrink tape 390450: https://www.r-g.de/en/art/390450-D
20. von Heusinger J. et al., ECCM21 2024: https://elib.dlr.de/205850/1/Heusinger2024%20-%20METHODS%20FOR%20THE%20POST-CONSOLIDATION%20OF%20HIGH-SPEED-WOUND%20THERMOPLASTIC%20CFRP%20TUBES.pdf ; Fetecau M., MSc thesis 2025: https://elib.dlr.de/220883/1/IB_2025_208_MA_Fetecau_komprimiert.pdf
21. Forged carbon and joint-adjacent sources: see `forged-carbon-notes.yaml`.

---
**CTO note (2026-12-03):** Heat and moisture effects are extended in `library/materials/HEAT.md` and `heat-effects.yaml` (R-004, verified V-005). The 1.5 % moisture used above is superseded there by scenario values (nominal 2.6 %, design 3.9 %); per D-020 these are scenario inputs. The test count above is historical; run `python3 -m pytest calcs` for the current count. Existing RTD/HW ply records use the LB2 PC60 resin column; the mandatory PC80 basis has slightly lower room-temperature properties — tracked as G1 open item 11.
