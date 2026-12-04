# R-007 Raw report (verbatim, as returned by chief-engineer)

## Escalations (to the CTO)

1. **No defensible final strain-limit values without test data (brief trigger 2).** I can propose the factors of safety and the formula for the strain limit. The numbers that go into the formula cannot be defended yet:
   - The low-case wet-layup failure strains are stacked assumptions with low confidence.
   - The hot values are Chamis extrapolations above the material operating limit.
   - There are no compression-after-impact or fatigue data for this material.

   The proposed limits are provisional. The trial tube and panel (Q-13) needs to measure fibre content, voids, and compression strength plain and after a small impact, at room temperature and warm/wet. That is the critical path.

2. **Feasibility: strength, not stiffness, sizes every tube, by a very large factor.** Table G4 in TUBE-REQUIREMENTS.md, from `runs/R-007/scripts/output/feasibility.txt`, gives the multiple of the steel benchmark's stiffness (same OD) that a carbon tube would need to keep its twill fibre-compression strain within the limit:
   - SC-RT (room temperature): 2.6–11×
   - SC-DEFAULT (60 °C, nominal moisture): 6–27×
   - SC-CONS-60 (60 °C, design moisture): 13–56×
   - The DT is the worst case, governed by `DB-IMPACT-ENERGY`; the ST and SS are governed by `DB-PEDAL-OVERLOAD`.

   At the default heat scenario the design is probably not practical with today's numbers. I have not relaxed anything.

3. **The load basis is harsher than the steel benchmark itself.** The chosen steel tubes would exceed yield at a factor of safety of 1.0 (table G5, `output/steel_calibration.txt`):
   - `DB-PEDAL-OVERLOAD` (EFBe gravity-MTB overload): DT 2.18×, ST 1.45×, TT 1.28×, SS 1.13× yield
   - Impact screen: up to 3.21× yield (DT)
   - `R-FORK-CURB`: TT and DT 1.11× yield

   This is D-014 working as designed, but you and the owner should see it. It is also why I propose a factor of 1.0 on the impact screen; the alternative is 1.5.

4. **Conservative heat scenario is defined three different ways (C-01), and it changes the requirement by more than 10 %.**
   - D-020 says "design moisture, 40 °C ambient", which is 60 °C riding; I called this SC-CONS-60. It reproduces the library HWR records and gives finite but very low limits (TW compression 256 µε ultimate).
   - The brief says "design moisture, 65 °C" (SC-CONS-65). The matrix retention there is 0, so **there is no allowable at all**: LB2 PC80 cannot meet it.
   - HEAT.md uses 65 °C as the conservative riding temperature.

   The owner needs to pick one (proposed Q-19).

5. **Loads change by more than 10 % when the frame is rerun with benchmark-stiffness sections (C-10).** 54 load components rose by more than 10 %. Examples:
   - Chainstay bending in the impact screen: 2.61×
   - Chainstay torque in pedalling: 1.64×
   - SS tension in the overload: 2.65×
   - DT bending in the impact screen: 1.50×

   This goes beyond the single-tube ×0.5/×2 envelope. The requirements use the larger value (D-014). The G2 rerun with real sections will move them again.

6. **Seatstays as modelled cannot clear the tyre.** Straight stays meeting at the seat-tube centreline give a negative allowed stay width at the tyre (−10.3 mm for a 45 mm tyre, −5.3 mm for 40 mm, with 6 mm clearance). The stays must be bent or spread at the seat tube, which also changes the seat-tube and stay loads (C-08).

## Summary
I wrote per-tube requirements (TT, DT, ST, HT, CS, SS) as 182 `REQ-G01-*` records, plus a plain-language owner summary and per-tube detail, and added a frame-agnostic section-property module.
- **Stiffness targets:** Columbus Life Gravel kit, upgraded tube by tube under D-014 to the stiffer Zona Gravel/Adventure tube. Moduli from D-016.
- **Butting:** each butted tube is turned into a single "compliance-equivalent" stiffness, taking the most demanding bending-moment shape, plus a minimum-section floor.
- **Loads:** Appendix A was reproduced exactly (difference 0 in every cell), then enveloped with the benchmark-section rerun.
- **Proposals for owner approval:** factors of safety, design strain limits for each heat scenario, buckling, wall and ply rules, geometry and clearance limits, and joint/BB interfaces.

All tests pass: `python3 -m pytest calcs` (142) and `python3 -m pytest runs/R-007/scripts` (9).

**Commit:** `a37abd0` on `run/R-007-chief-engineer`.

## Files written
- `builds/gravel-01/requirements/tube-requirements.yaml` (fully generated)
- `builds/gravel-01/requirements/TUBE-REQUIREMENTS.md` (owner summary first; tables between GENERATED markers written by script)
- `calcs/sections/tube.py` and `calcs/sections/tests/test_tube.py` (15 tests)
- `runs/R-007/scripts/make_requirements.py` and `test_make_requirements.py`
- `runs/R-007/scripts/output/` (`candidates.txt`, `feasibility.txt`, `steel_calibration.txt`, `loads_reproduction.txt`, `scenario_plies.txt`, `geometry-benchmark-sections.yaml`)
- `docs/glossary.md`: 17 additions, including a "Heat and environment" section

## Key results (with IDs)

**Stiffness targets** (`REQ-G01-<tube>-EI/-GJ/-EA`):

| Tube | Benchmark | EI in-plane (N·mm²) | EI lateral (N·mm²) | GJ (N·mm²) | EA (N) |
|---|---|---|---|---|---|
| TT | Zona 31.7 | 1.57e9 | same | 1.09e9 | 1.16e7 |
| DT | Zona 42 | 3.64e9 | same | 2.50e9 | 1.51e7 |
| ST | Zona 28.6/29.8 | 1.58e9 | same | 1.06e9 | 1.40e7 |
| HT | Life 46×1.1 | 8.22e9 | same | 6.34e9 | 3.26e7 |
| CS | Life 30×17 oval | 1.25e9 | 5.06e8 | 5.43e8 | 1.37e7 |
| SS | 16×0.7 coned | 2.03e8 | same | 1.30e8 | 6.65e6 |

**Factor-of-safety proposals:** Static `REQ-G01-FOS-STATIC` = 1.5; impact screen `-FOS-IMPACT-SCREEN` = 1.0 (alt. 1.5); fatigue `-FOS-FATIGUE` = 1.0; buckling `-FOS-BUCKLING` = 1.5.

**Strain-limit factors:** `REQ-G01-KDAM` = 0.5; `REQ-G01-KFAT` = 0.5; `REQ-G01-STRAIN-CAP` = 3000 µε.

**Strain limits**, twill compression, ultimate / fatigue: SC-RT 1270 / 635 µε; SC-DEFAULT 535 / 268; SC-CONS-60 256 / 128; SC-CONS-65 none.

**Geometry:** centre-to-centre TT 561.7, DT 632.4, ST 540, HT 125, CS 436.6, SS 523.1 mm; angles in `REQ-G01-GEO-ANGLES`; head-tube footprint of benchmark TT+DT 79.8 mm vs 105 available; 45 mm tyre: ST OD near tyre ≤ 62.1 mm, CS width at tyre crown ≤ 25.5 mm (40 mm tyre: 30.5 mm).

**Minimum cured wall** (`REQ-G01-<tube>-WALL`): main tubes 1.397 mm (`BM-RWC-46679`), stays 1.219 mm (floors, not targets).

## Assumptions
CS oval long axis vertical; SS cone at dropout end, constant wall; Life TT butt lengths borrowed from `BM-COL-TL317T650C120` (not governing); Zona set-to-row links are library inferences; 0.5 damage/fatigue knockdowns, 3000 µε cap and SP-8007 torsion knockdown 0.67 are proposals from composites practice written from memory (no web access), marked "not retrieved", need human expert confirmation at G1; interface values (6 mm tyre clearance, 40/45 mm tyre, 27.2 mm seatpost, EC34/ZS44/IS42 headsets, 10 mm joint-edge allowance) assumed and flagged; strain limits use PC80 properties computed in this run (library RTD records use PC60; at PC80 G12 is 5.1 % lower and strengths 0.2–1.4 % higher — C-02).

## Open questions (proposed for `open-questions.md`)
Q-15 seatpost diameter; Q-16 headset standard for straight 1-1/8" steerer; Q-17 T47 shell part number or drawing; Q-18 approve FoS and KDAM/KFAT; Q-19 which conservative heat scenario. Consistency findings C-01–C-11 in TUBE-REQUIREMENTS.md §6 (D-016 moduli lack `MAT-` record; load-mapping names lack prefix — propose `LC-MAP-`; ply density g/cm³ vs glossary g/mm³; oval dimension order inconsistent; kg inputs in build and geometry files).

## Confidence and what the verifier should check first
Stiffness targets: medium-high (arithmetic), medium (tubeset choice). Loads: high (Appendix A reproduced). Strain limits and feasibility: low by construction.
1. Equivalent EI/GJ/EA for DT (42, walls 0.7/0.5/0.7, butts 60/40/410/40/120) and CS oval (constant-wall offset vs reduced inner ellipse, ~2 %).
2. SC-DEFAULT ply recomputation (60 °C, 2.6 % moisture, PC80) vs independent Chamis retention.
3. Benchmark-section load rerun and steel calibration (G5).
4. Seatstay clearance result.
