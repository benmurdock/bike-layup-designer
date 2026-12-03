# gravel-01 — Per-tube requirements (G1 proposal)

Run R-007 (chief-engineer), gate G1, 2026-12-03. Records: [`tube-requirements.yaml`](tube-requirements.yaml) (`REQ-G01-*`).
Every number in the generated tables comes from `runs/R-007/scripts/make_requirements.py` (section properties from the frame-agnostic `calcs/sections/tube.py`, 15 tests). The tables in the "Generated tables" section are written by that script; do not edit them by hand. Rerun with `python3 runs/R-007/scripts/make_requirements.py`.

---

## 1. Summary for the owner (one page)

**What each tube must do.**

| Tube | Main job | What decides its size |
|---|---|---|
| Down tube (DT) | Carries pedalling twist and the hits from the front wheel into the bottom bracket | Strength: the falling-mass impact screen and the 2500 N pedal overload |
| Top tube (TT) | Ties the head tube to the seat tube; resists twisting when you rock the bike | Strength: impact screen and the pedal overload |
| Seat tube (ST) | Holds the saddle and joins the stays; carries pedal side-loads | Strength: pedal overload; seat-clamp crush |
| Head tube (HT) | Holds the headset bearings and the fork | Bearing seats (joint item) and impact screen |
| Chainstays (CS) | Carry chain pull and rear-wheel loads to the BB | Strength (impact screen, sprint), tyre clearance, rock strikes |
| Seatstays (SS) | Brace the rear wheel to the seat tube | Pedal overload; tyre clearance (they must be bent or spread) |

**Stiffness.** Each tube must be at least as stiff as a steel gravel tube sold to framebuilders by Columbus (the Life Gravel kit, upgraded tube-by-tube to the stiffer Zona Gravel/Adventure tube where one exists, per your rule D-014). Table G1.

**Strength is what will size the tubes, not stiffness.** Two calculations show it (tables G4 and G5):
- The loads we adopted (the harshest public test values, including a downhill-MTB pedal overload and an energy-based impact screen) would **bend the steel benchmark tubes past yield** in several cases. So the load set is harsher than what those steel tubes were designed for. That is your D-014 choice working as intended, but it means "match the steel tube" is far from enough.
- With today's estimated wet-layup properties (the stacked worst case), and the frame warm (60 °C riding scenario), a carbon tube of the same diameter would need **many times** the steel tube's stiffness to stay within the strain limits. At room temperature it is still several times. In the conservative heat scenario (65 °C with wet resin) the resin model gives **no strength at all**.

**Proposed safety factors (for your approval).**
- **1.5** on all static loads (riding loads and the static pedal overload). This is the factor aircraft composites use between the worst expected load and the design load.
- **1.0** on the impact *screen*, because that screen is deliberately pessimistic (the steel benchmark fails it too). The real falling-mass and falling-frame tests (G4) decide impacts. If you prefer, use 1.5 here too.
- **1.0** on the fatigue test loads, with the strain allowed in fatigue set to **half** the static limit, to cover a lifetime of riding rather than 100 000 test cycles.
- **1.5** against tube-wall buckling.

**Proposed strain limits.** The strain a ply may reach = its estimated failure strain (worst case, at the scenario temperature) × **0.5** for hidden impact damage, never above **3000 µε**. Fatigue: half of that. Numbers per heat scenario are in table G3.

**What we ask of you.**
1. Approve, change or reject the factors of safety and the two 0.5 knock-downs (Q-18).
2. Pick the conservative heat scenario: D-020's wording (wet resin at 60 °C) or the brief's (wet resin at 65 °C, which LB2 cannot meet at all) (Q-19).
3. The single best next step is the **trial tube and flat panel (Q-13)**: measuring fibre content, voids, and compression strength (plain and after a small impact) at room temperature and warm/wet would replace the stacked worst-case numbers that make the design look impossible. A higher-Tg resin (R-006) addresses the heat problem.
4. Confirm seatpost size (27.2 mm assumed, Q-15), headset type (Q-16), BB shell part (Q-17), and the largest tyre you want (45 mm assumed for clearance).
5. G1 should get a human composites expert to look at the safety factors and knock-downs.

---

## 2. Conventions

- Units: N, mm, MPa, N·mm, g, °C; EI, GJ in N·mm²; EA in N; strain in µε (docs/glossary.md).
- "In-plane" bending = frame X–Z plane (the plane of the frame); "lateral" = frame X–Y plane. Ply axes 1/2/3. Tube loads (N, T, M) are the member-end envelopes of `calcs/frame/run_build.py`; M is the resultant of the two bending planes.
- Load cases are named by the loads-method mapping IDs (`DB-*`, `R-*`). Each REQ record lists the underlying `LC-`/`GEO-` record IDs.
- Heat scenarios (D-020), defined in the YAML header:
  - `SC-DEFAULT`: LB2, 80 °C post-cure, light opaque finish, nominal moisture (`MAT-HEAT-RESIN-MOISTURE-NOMINAL`), 60 °C (`MAT-HEAT-RIDE-DESIGN-TEMP-REC`).
  - `SC-CONS-60`: design moisture (`MAT-HEAT-RESIN-MOISTURE-DESIGN`), 60 °C. This is the "conservative" scenario as worded in D-020, and it reproduces the library `MAT-PLY-*-ST-HWR-*` records.
  - `SC-CONS-65`: design moisture, 65 °C (`MAT-HEAT-RIDE-DESIGN-TEMP-CONSERVATIVE`). This is the conservative scenario as worded in the R-007 brief.
  - `SC-RT`: room temperature, dry, PC80. This is the test-lab condition, not a riding scenario.
  - `SC-65-NOMINAL`: information only.

## 3. Method

### 3.1 Stiffness targets (task 1)

- **Tubeset choice.** Primary: Columbus **Life Gravel kit** (`BM-SET-COL-LIFE-GRAVEL`). It is the only complete gravel set in the library with walls for every tube, it is a CrMo-type steel (so D-016's E 210 / G 81 GPa apply), and Columbus states that the family covers gravel. The XCr gravel set is stainless, and D-016 bars stainless until it is characterised. Per D-014 each tube was compared with the corresponding tube of the Zona Gravel/CX and Zona Adventure sets (`BM-SET-COL-ZONA-GRAVEL-CX`, `BM-SET-COL-ZONA-ADVENTURE`), and the stiffer one is the target. Result: Zona TT, Zona Adventure 42 mm DT, Zona ST, Life HT, Life oval CS and the 16 × 0.7 SS. The Zona links rest on the library's labelled inferences (only one matching Columbus row exists in each case). Rider fit: Rene Herse recommends much smaller tubes (28.6/31.8 mm DT) for riders of this size and up to "tall, heavy" riders (`BM-SET-KAISEI-RH-*`), so the chosen set is on the stiff side for a 75 kg, 173 cm rider. That is intended (D-014).
- **Butting.** Butted tubes are converted to the uniform stiffness that gives the same strain energy over the tube's full butt/taper profile. EI uses the most demanding of four bending-moment shapes: uniform; linear from either end; double curvature. The double-curvature shape weights both thick butts and usually governs. GJ and EA use a uniform torque or force. Rejected alternatives:
  - The thin centre section alone is the *least* demanding choice (it is kept as a floor).
  - The butt section alone overstates the whole tube.
- **Carbon tube requirement.** Length-equivalent stiffness ≥ target (`REQ-G01-<tube>-EI/-GJ/-EA`), **and** no section anywhere below the benchmark's thinnest section (`-STIFFNESS-FLOOR`). The scenario's low-case laminate stiffness is used.
- **Ovals and cones.** The Life chainstay is a 30 × 17 oval. The long axis is assumed vertical, and it is modelled with a constant wall. The seatstay cone is assumed at the dropout end.

### 3.2 Design loads (task 2)

- Appendix A of `loads-method.md` was reproduced exactly (difference 0 in every printed cell).
- The frame was rerun with the benchmark-stiffness sections in place of the assumed model sections. Several load components rose by more than 10 %, and by up to 2.6× on chainstay bending in the impact screen (table at the end of G6). **The requirement uses the larger of the two (D-014).** The G2 rerun with real sections may move these again. Requirements may only go up without a CTO decision.
- Fatigue records carry the peak envelope, the ranges (including the unloaded state) and the cycle count ID. The ×1.3 sensitivity case is reported, not pass/fail.

### 3.3 Factors of safety and strain limits (task 3) — PROPOSALS

| ID | Value | Basis |
|---|---|---|
| `REQ-G01-FOS-STATIC` | 1.5 | Aerospace ultimate factor (14 CFR 25.303); our stacked low-case allowables stand in for B-basis |
| `REQ-G01-FOS-IMPACT-SCREEN` | 1.0 (alt. 1.5) | Screen is deliberately high; steel benchmark fails it (G5); physical tests decide |
| `REQ-G01-FOS-FATIGUE` | 1.0 | Loads already combine the highest force with the highest cycle count; margin is in `REQ-G01-KFAT` |
| `REQ-G01-FOS-BUCKLING` | 1.5 | Buckling is sudden; also applied to fatigue peaks |
| `REQ-G01-KDAM` | 0.5 | Barely visible impact damage roughly halves compression strength of untoughened epoxies (CMH-17 Vol. 3 practice; not retrieved) |
| `REQ-G01-KFAT` | 0.5 | Covers 1e5 test cycles extended to ~1e8 service cycles (TUHH ×1000, README §3) |
| `REQ-G01-STRAIN-CAP` | 3000 µε | Aerospace damage-tolerant design strain, lower end (not retrieved) |

**Limit formula (per scenario, per ply type):**
- ε_ult = min(cap, KDAM × low-case failure strain), with tension and compression separate.
- γ12,ult = KDAM × S12/G12.
- UD transverse limits = KDAM × Yt/E2 and Yc/E2.
- ε_fat = KFAT × ε_ult.

**Strength check (`REQ-G01-<tube>-STRENGTH`):**
- Ply strains at FoS × load must not exceed the limits, at every critical point, at both the butt and the centre sections.
- Tsai-Wu FI ≤ 1 as the secondary check.

Several citations above were written from memory: there was no web access in this run, and they are marked "not retrieved". A human expert should confirm them at G1.

### 3.4 Stability and local requirements (task 4)

- **Buckling (`REQ-G01-<tube>-BUCKLING`).** Interaction N/Ncr + M/Mcr + (T/Tcr)² ≤ 1 at FoS × load, using NASA SP-8007 knockdowns (`REQ-G01-BUCKLING-KNOCKDOWN`). The Brazier ovalisation moment uses the same knockdown.
- **Wall rules (`REQ-G01-<tube>-WALL`).**
  - Minimum cured wall = the thinnest commercial carbon bicycle tube of the same class in `carbon-tubes.yaml`. That is a prepreg floor; it is not a target.
  - One fabric ply outermost and one innermost.
  - The 10 % rule in 0/±45/90, with hoop fibre ≥ 10 % everywhere.
  - R/t ≥ 10, or use a thick-tube correction.
- **Local reinforcement.**
  - Extra outer ply or a guard on the DT underside and the CS (rock strikes).
  - Seat-clamp zone reinforcement on the ST.
  - Bearing-seat roundness at the HT (G3).
- **Operating rule.** Never clamp the frame by a tube in a workstand.

### 3.5 Geometry (task 5)

- Centre-to-centre lengths and the angles between tube axes come from the working geometry (`REQ-G01-<tube>-LENGTH`, `REQ-G01-GEO-ANGLES`).
- **Head tube.** The benchmark TT + DT footprints fit the head-tube length with two edge allowances (`REQ-G01-GEO-HT-FOOTPRINT`). The bore must suit a straight 1-1/8" steerer, using EC34, ZS44 or IS42 (`REQ-G01-HEADSET-BORES`, Q-16).
- **Tyre clearance** (`REQ-G01-GEO-CLEARANCE`), computed for a 45 mm tyre and 6 mm clearance (both assumed and flagged; you said these specifics aren't needed, so typical values are used):
  - Seat-tube OD near the tyre.
  - Chainstay width where it passes the tyre.
  - **Seatstays:** straight stays meeting at the seat-tube centreline, as the frame model has them, do **not** clear the tyre (negative allowed width). The stays must be bent, or must attach to the sides of the seat tube with a spread. This also slightly changes the seat-tube loads, so the G2 rerun should model it.
- **Not computed:** chainring-to-chainstay clearance and fork-crown/DT clearance (drivetrain unspecified).
- **BB:** T47, shell length `GEO-G01-BB-WIDTH` (assumed 68 mm). The shell OD comes from the purchased part (Q-17).

### 3.6 Heat scenarios (task 6)

The strain limits (G3) and the feasibility (G4) are given per scenario.
- **SC-CONS-65 has no allowable.** At 65 °C the design moisture puts the resin above its estimated wet Tg (`MAT-HEAT-LB2-TG-WET-PC80-DESIGN`), so the matrix retention is zero.
- **SC-CONS-60** (D-020's wording) has small but non-zero limits.
- These hot values are Chamis extrapolations above the material operating limit (`library/materials/HEAT.md` §5). They are indicative, not allowables.

## 4. Per-tube notes

- **DT.**
  - Stiffness from the 42 mm Zona Adventure DT.
  - Governing static loads are from `DB-PEDAL-OVERLOAD` (torque and bending); the governing impact load is from `DB-IMPACT-ENERGY`.
  - Most exposed to rock strikes: local extra ply or a guard on the underside.
  - Largest feasibility multiple of all tubes (G4).
- **TT.**
  - Stiffness from the Zona 31.7 TT.
  - Bending: `DB-IMPACT-ENERGY` (impact) and `DB-PEDAL-OVERLOAD` (static).
  - Torsion: `DB-PEDAL-OVERLOAD`.
  - Compression: `R-REAR-IMPACT`.
- **ST.**
  - Stiffness from the Zona external-butted ST (27.4 mm bore).
  - Governing load is `DB-PEDAL-OVERLOAD`.
  - Seat-clamp crush and post insertion depth are G2/G3 checks.
  - The stays' junction position (`GEO-G01-SS-ST-OFFSET` = 0) changes its bending; rerun if the stays are dropped.
- **HT.**
  - Stiffness from the Life 46 × 1.1 HT. Static bending is from `R-REAR-IMPACT`, torsion from `DB-PEDAL-OVERLOAD`. This is a stiff, short tube, and its real requirement is bearing-seat stiffness and roundness (joint/insert item, G3).
- **CS.**
  - Stiffness from the Life 30 × 17 oval (vertical in-plane; lateral reported separately).
  - Loads rose the most in the benchmark-section rerun; the larger values are used.
  - Drive-side chainring clearance is not yet checked.
- **SS.**
  - Stiffness from the 16 × 0.7 coned stay.
  - Governing load is pedal-overload compression and bending.
  - Geometry must change (bent or spread stays) to clear the tyre.

## 5. Interfaces handed on (`REQ-G01-INTERFACE-JOINTS`, `REQ-G01-GEO-BB`)

- **Joints and lugs (joints specialist, G3).**
  - Every tube-end load in `REQ-G01-<tube>-LOAD-*` is a lug load at that end.
  - Lugs must be designed for the *actual* (much stiffer) carbon tubes, not the benchmark (D-014 caveat).
  - The EFBe overload's 10 mm permanent-set criterion (G1 item 7) applies to the frame, joints included.
- **BB shell.** Carries the sum of the DT, ST and CS end loads plus the bearing loads. The steel/carbon bond is exposed to heat and wet cycling (`MAT-HEAT-REV-METAL-INSERT`).
- **Head tube.** TT and DT end loads plus the headset/fork loads (`LC-ISO-MTB-FORK-STATIC`, `LC-TBIS-MTB-FORK-FAT-S2`, `LC-ISO-RACE-FORK-TORSION`).

## 6. Consistency check across roles (units, IDs, conventions)

| # | Finding | Where | Effect | Action proposed |
|---|---|---|---|---|
| C-01 | The D-020 conservative scenario is "design moisture, 40 °C ambient" (= 60 °C riding); the R-007 brief says "design moisture, 65 °C"; HEAT.md calls 65 °C the conservative riding temperature (low inner-wall h). Three wordings of "conservative". | DECISIONS D-020, brief R-007, HEAT.md | Changes strain limits from finite to **none** (>10 %) | **Escalated**; owner to pick (Q-19). Both reported. |
| C-02 | Library RTD/HW ply records use the LB2 PC60 column; PC80 is mandatory. Recomputed at PC80: G12 −5.1 %, strengths +0.2 to +1.4 % (`output/scenario_plies.txt`) | ply-estimates-wet-layup.yaml | < 10 %; G12 unconservative by 5 % | Requirements use PC80 values computed in this run. G1 item 11 confirmed; materials researcher to regenerate. |
| C-03 | D-016 steel moduli (210/81 GPa) exist only in the decision log; no `MAT-` record. | metal-grades.yaml | none (used via `REQ-G01-BASIS-STEEL-E/G`) | Benchmark researcher to add `MAT-STEEL-E-D016`/`-G-D016` records. |
| C-04 | Loads-method case names (`DB-*`, `R-*`) are not ID-prefixed records; only their inputs are. | loads-method.md | Traceability | Glossary: propose `LC-MAP-` prefix, or register DB-/R- names as mapping IDs in the provenance skill. |
| C-05 | Ply densities in `g/cm³`; glossary internal density unit is `g/mm³`. | ply-estimates-wet-layup.yaml | Risk of ×1000 mass error | Convert or label in the tube analyst's code. |
| C-06 | `GEO-G01-BIKE-MASS` and `build.yaml` rider mass in kg (flagged by author). | geometry, build | none | Accept kg as an input-only exception, or convert; add to glossary. |
| C-07 | Oval dimensions are listed in inconsistent order (`oval: [30, 17]` Life vs `[16.0, 30.0]` Zona); no orientation stated. | metal-tubesets.yaml | Orientation assumption (long axis vertical) | Benchmark researcher: define `oval: [height, width]` or name fields. |
| C-08 | The frame model's seatstays meet at the ST centreline; such stays cannot clear the tyre. | placeholder-geometry.yaml | Seat-tube/stay loads at G2 | Loads analyst to model the stay spread or bend at G2. |
| C-09 | The frame model takes HT/TT/DT junctions at the HT ends (offsets 0). | placeholder-geometry.yaml | Footprint check is approximate | Update with the lug geometry (G3). |
| C-10 | Benchmark-section rerun raises loads > 10 % (up to 2.6×), beyond the ×0.5/×2 single-tube stiffness variants. | loads-method.md App. A | Requirement > 10 % | **Escalated**; larger values used. |
| C-11 | "Riding design temperature" (HEAT.md), "design temperature" (D-017) and "scenario temperature" (D-020) are all used. | several | Terminology | Glossary terms added (this run). |

---

## Generated tables

<!-- BEGIN GENERATED -->
### G1. Stiffness targets (steel benchmark, D-008/D-014/D-016)

| Tube | Benchmark chosen | EI in-plane (N·mm²) | EI lateral (N·mm²) | GJ (N·mm²) | EA (N) | Section floor EI (N·mm²) | IDs |
|---|---|---|---|---|---|---|---|
| TT | Zona 31.7 TT | 1.57e+09 | 1.57e+09 | 1.09e+09 | 1.16e+07 | 1.25e+09 | REQ-G01-TT-EI/-GJ/-EA/-STIFFNESS-FLOOR |
| DT | Zona Adventure DT | 3.64e+09 | 3.64e+09 | 2.5e+09 | 1.51e+07 | 2.95e+09 | REQ-G01-DT-EI/-GJ/-EA/-STIFFNESS-FLOOR |
| ST | Zona Gravel ST | 1.58e+09 | 1.58e+09 | 1.06e+09 | 1.4e+07 | 1.09e+09 | REQ-G01-ST-EI/-GJ/-EA/-STIFFNESS-FLOOR |
| HT | Life Gravel HT | 8.22e+09 | 8.22e+09 | 6.34e+09 | 3.26e+07 | 8.22e+09 | REQ-G01-HT-EI/-GJ/-EA/-STIFFNESS-FLOOR |
| CS | Life Gravel CS (oval) | 1.25e+09 | 5.06e+08 | 5.43e+08 | 1.37e+07 | 1.25e+09 | REQ-G01-CS-EI/-GJ/-EA/-STIFFNESS-FLOOR |
| SS | Life Gravel SS (Zona 16 x 0.7, coned) | 2.03e+08 | 2.03e+08 | 1.3e+08 | 6.65e+06 | 9.52e+07 | REQ-G01-SS-EI/-GJ/-EA/-STIFFNESS-FLOOR |

All candidates considered (from `runs/R-007/scripts/output/candidates.txt`):

| Tube | Candidate | EI in-plane eq | EI lateral eq | GJ eq | EA eq |
|---|---|---|---|---|---|
| TT | Zona 31.7 TT | 1.57e+09 | 1.57e+09 | 1.09e+09 | 1.16e+07 |
| TT | Life Gravel TT (butts assumed) | 1.5e+09 | 1.5e+09 | 1.01e+09 | 1.07e+07 |
| DT | Life Gravel DT | 2.42e+09 | 2.42e+09 | 1.67e+09 | 1.23e+07 |
| DT | Zona Adventure DT | 3.64e+09 | 3.64e+09 | 2.5e+09 | 1.51e+07 |
| ST | Life Gravel ST | 1.46e+09 | 1.46e+09 | 9.75e+08 | 1.29e+07 |
| ST | Zona Gravel ST | 1.58e+09 | 1.58e+09 | 1.06e+09 | 1.4e+07 |
| HT | Life Gravel HT | 8.22e+09 | 8.22e+09 | 6.34e+09 | 3.26e+07 |
| HT | Zona Gravel HT | 3.54e+09 | 3.54e+09 | 2.73e+09 | 2.31e+07 |
| CS | Life Gravel CS (oval) | 1.25e+09 | 5.06e+08 | 5.43e+08 | 1.37e+07 |
| CS | Zona 24 CS (oval, centre wall) | 8.33e+08 | 3.1e+08 | 3.4e+08 | 9.08e+06 |
| SS | Life Gravel SS (Zona 16 x 0.7, coned) | 2.03e+08 | 2.03e+08 | 1.3e+08 | 6.65e+06 |

### G2. Governing design loads per tube (before factors of safety)

| Tube | Kind | N tension (N) | N compression (N) | T (N·mm) | M (N·mm) |
|---|---|---|---|---|---|
| TT | static | 316 (R-BRAKE) | 2.03e+03 (R-REAR-IMPACT) | 2.31e+05 (DB-PEDAL-OVERLOAD) | 3.17e+05 (DB-PEDAL-OVERLOAD) |
| TT | impact | 686 (DB-IMPACT-ENERGY) | 112 (DB-IMPACT-ENERGY) | 0 (DB-IMPACT-ENERGY) | 1.03e+06 (DB-IMPACT-ENERGY) |
| TT | fatigue | 65.9 (DB-FORK-REACTION) | 1.77e+03 (DB-REAR-TRI) | 6.57e+04 (DB-PEDAL) | 1.98e+05 (DB-HFAT) |
| DT | static | 2.86e+03 (R-REAR-IMPACT) | 2.08e+03 (R-FORK-CURB) | 4.1e+05 (DB-PEDAL-OVERLOAD) | 1.05e+06 (DB-PEDAL-OVERLOAD) |
| DT | impact | 0 | 7.29e+03 (DB-IMPACT-ENERGY) | 0 (DB-IMPACT-ENERGY) | 2.38e+06 (DB-IMPACT-ENERGY) |
| DT | fatigue | 2.46e+03 (DB-REAR-TRI) | 693 (DB-FORK-REACTION) | 1.44e+05 (DB-PEDAL) | 3.49e+05 (DB-HFAT) |
| ST | static | 1.34e+03 (R-FRONT-IMPACT) | 600 (R-REAR-IMPACT) | 1.63e+05 (DB-PEDAL-OVERLOAD) | 3.65e+05 (DB-PEDAL-OVERLOAD) |
| ST | impact | 3.27e+03 (DB-IMPACT-ENERGY) | 0 | 0 (DB-IMPACT-ENERGY) | 5.12e+05 (DB-IMPACT-ENERGY) |
| ST | fatigue | 1.89e+03 (DB-REAR-TRI) | 643 (DB-HFAT) | 5.34e+04 (DB-PEDAL) | 1.41e+05 (DB-PEDAL) |
| HT | static | 556 (R-SPRINT) | 2.31e+03 (R-REAR-IMPACT) | 2.79e+05 (DB-PEDAL-OVERLOAD) | 4.41e+05 (R-REAR-IMPACT) |
| HT | impact | 0 | 2.48e+03 (DB-IMPACT-ENERGY) | 0 (DB-IMPACT-ENERGY) | 1.13e+06 (DB-IMPACT-ENERGY) |
| HT | fatigue | 495 (DB-HFAT) | 408 (DB-REAR-TRI) | 1.04e+05 (DB-PEDAL) | 2.25e+05 (DB-REAR-TRI) |
| CS | static | 1.75e+03 (DB-PEDAL-OVERLOAD) | 3.6e+03 (R-SPRINT) | 9.44e+04 (DB-PEDAL-OVERLOAD) | 1.3e+05 (DB-PEDAL-OVERLOAD) |
| CS | impact | 0 | 4.04e+03 (DB-IMPACT-ENERGY) | 1.08e+04 (DB-IMPACT-ENERGY) | 2.65e+05 (DB-IMPACT-ENERGY) |
| CS | fatigue | 616 (DB-REAR-TRI) | 2.07e+03 (DB-PEDAL) | 3.7e+04 (DB-PEDAL) | 5.16e+04 (DB-PEDAL) |
| SS | static | 1.21e+03 (DB-PEDAL-OVERLOAD) | 2.62e+03 (DB-PEDAL-OVERLOAD) | 5.29e+03 (DB-PEDAL-OVERLOAD) | 6.63e+04 (DB-PEDAL-OVERLOAD) |
| SS | impact | 0 | 602 (DB-IMPACT-ENERGY) | 2.56e+03 (DB-IMPACT-ENERGY) | 3.09e+04 (DB-IMPACT-ENERGY) |
| SS | fatigue | 204 (DB-PEDAL) | 1.25e+03 (DB-PEDAL) | 2.21e+03 (DB-PEDAL) | 2.26e+04 (DB-PEDAL) |

Fatigue ranges and cycles (record `REQ-G01-<tube>-LOAD-<case>`):

| Tube | Case | N range (N) | T range (N·mm) | M range (N·mm) | Cycles (ID) |
|---|---|---|---|---|---|
| TT | DB-PEDAL | 796 | 1.3e+05 | 2.26e+05 | 120000 (LC-TBIS-RACE-PEDAL-S1-N) |
| TT | DB-REAR-TRI | 1.77e+03 | 0 | 8.95e+03 | 100000 (LC-TBIS-REAR-TRI-FAT-N) |
| TT | DB-HFAT | 188 | 0 | 3.01e+05 | 120000 (LC-TBIS-RACE-HFAT-S1-N) |
| TT | DB-VFAT | 284 | 0 | 1e+05 | 60000 (LC-TBIS-RACE-VFAT-S1-N) |
| TT | DB-FORK-REACTION | 132 | 0 | 2.11e+05 | 100000 (LC-TBIS-MTB-FORK-FAT-S2-N) |
| DT | DB-PEDAL | 1.11e+03 | 2.84e+05 | 5.11e+05 | 120000 (LC-TBIS-RACE-PEDAL-S1-N) |
| DT | DB-REAR-TRI | 2.46e+03 | 0 | 4.53e+04 | 100000 (LC-TBIS-REAR-TRI-FAT-N) |
| DT | DB-HFAT | 1.98e+03 | 0 | 5.31e+05 | 120000 (LC-TBIS-RACE-HFAT-S1-N) |
| DT | DB-VFAT | 471 | 0 | 3.98e+04 | 60000 (LC-TBIS-RACE-VFAT-S1-N) |
| DT | DB-FORK-REACTION | 1.39e+03 | 0 | 3.72e+05 | 100000 (LC-TBIS-MTB-FORK-FAT-S2-N) |
| ST | DB-PEDAL | 879 | 1.01e+05 | 2.74e+05 | 120000 (LC-TBIS-RACE-PEDAL-S1-N) |
| ST | DB-REAR-TRI | 1.89e+03 | 0 | 8.9e+03 | 100000 (LC-TBIS-REAR-TRI-FAT-N) |
| ST | DB-HFAT | 977 | 0 | 1.66e+05 | 120000 (LC-TBIS-RACE-HFAT-S1-N) |
| ST | DB-VFAT | 555 | 0 | 1.22e+05 | 60000 (LC-TBIS-RACE-VFAT-S1-N) |
| ST | DB-FORK-REACTION | 684 | 0 | 1.16e+05 | 100000 (LC-TBIS-MTB-FORK-FAT-S2-N) |
| HT | DB-PEDAL | 205 | 2.01e+05 | 2.05e+05 | 120000 (LC-TBIS-RACE-PEDAL-S1-N) |
| HT | DB-REAR-TRI | 408 | 0 | 2.25e+05 | 100000 (LC-TBIS-REAR-TRI-FAT-N) |
| HT | DB-HFAT | 752 | 0 | 3.39e+05 | 120000 (LC-TBIS-RACE-HFAT-S1-N) |
| HT | DB-VFAT | 152 | 0 | 6.66e+04 | 60000 (LC-TBIS-RACE-VFAT-S1-N) |
| HT | DB-FORK-REACTION | 526 | 0 | 2.37e+05 | 100000 (LC-TBIS-MTB-FORK-FAT-S2-N) |
| CS | DB-PEDAL | 2.07e+03 | 6.49e+04 | 7.07e+04 | 120000 (LC-TBIS-RACE-PEDAL-S1-N) |
| CS | DB-REAR-TRI | 616 | 54.7 | 1.7e+03 | 100000 (LC-TBIS-REAR-TRI-FAT-N) |
| CS | DB-HFAT | 936 | 2.4e+03 | 7.33e+04 | 120000 (LC-TBIS-RACE-HFAT-S1-N) |
| CS | DB-VFAT | 312 | 158 | 9.28e+03 | 60000 (LC-TBIS-RACE-VFAT-S1-N) |
| CS | DB-FORK-REACTION | 655 | 1.68e+03 | 5.13e+04 | 100000 (LC-TBIS-MTB-FORK-FAT-S2-N) |
| SS | DB-PEDAL | 1.33e+03 | 3.29e+03 | 3.97e+04 | 120000 (LC-TBIS-RACE-PEDAL-S1-N) |
| SS | DB-REAR-TRI | 1.16e+03 | 24.9 | 574 | 100000 (LC-TBIS-REAR-TRI-FAT-N) |
| SS | DB-HFAT | 166 | 549 | 8.81e+03 | 120000 (LC-TBIS-RACE-HFAT-S1-N) |
| SS | DB-VFAT | 631 | 616 | 2.05e+04 | 60000 (LC-TBIS-RACE-VFAT-S1-N) |
| SS | DB-FORK-REACTION | 116 | 384 | 6.16e+03 | 100000 (LC-TBIS-MTB-FORK-FAT-S2-N) |

### G3. Design strain limits by heat scenario (ply axes, µε)

| Scenario | Ply | Matrix retention | ε1 tension ult | ε1 compression ult | γ12 ult | ε1 tension fatigue | ε1 compression fatigue | γ12 fatigue |
|---|---|---|---|---|---|---|---|---|
| SC-RT | TW | 1.0 | 2.52e+03 | 1.27e+03 | 4.04e+03 | 1.26e+03 | 635 | 2.02e+03 |
| SC-RT | UD | 1.0 | 2.47e+03 | 1.39e+03 | 4.04e+03 | 1.23e+03 | 694 | 2.02e+03 |
| SC-DEFAULT | TW | 0.417 | 2.57e+03 | 535 | 3.8e+03 | 1.28e+03 | 268 | 1.9e+03 |
| SC-DEFAULT | UD | 0.417 | 2.51e+03 | 584 | 3.8e+03 | 1.26e+03 | 292 | 1.9e+03 |
| SC-CONS-60 | TW | 0.198 | 2.58e+03 | 256 | 3.72e+03 | 1.29e+03 | 128 | 1.86e+03 |
| SC-CONS-60 | UD | 0.198 | 2.53e+03 | 279 | 3.72e+03 | 1.26e+03 | 139 | 1.86e+03 |
| SC-CONS-65 | TW | 0 | NONE | NONE | NONE | NONE | NONE | NONE |
| SC-CONS-65 | UD | 0 | NONE | NONE | NONE | NONE | NONE | NONE |
| SC-65-NOMINAL | TW | 0.329 | 2.57e+03 | 424 | 3.77e+03 | 1.29e+03 | 212 | 1.88e+03 |
| SC-65-NOMINAL | UD | 0.329 | 2.52e+03 | 463 | 3.77e+03 | 1.26e+03 | 231 | 1.88e+03 |

### G4. Feasibility indicator (information, not a requirement)

Multiple of the steel benchmark's stiffness, at the same OD, that a carbon tube would need for its twill fibre-compression strain to stay within the scenario limit under FoS x load (axial + bending). Values well above 1 mean strength, not stiffness, sizes the tube.

| Tube | SC-RT | SC-DEFAULT | SC-CONS-60 | SC-CONS-65 | SC-65-NOMINAL |
|---|---|---|---|---|---|
| TT | 8.3 (DB-IMPACT-ENERGY) | 20 (DB-IMPACT-ENERGY) | 41 (DB-IMPACT-ENERGY) | no allowable | 25 (DB-IMPACT-ENERGY) |
| DT | 11 (DB-IMPACT-ENERGY) | 27 (DB-IMPACT-ENERGY) | 56 (DB-IMPACT-ENERGY) | no allowable | 34 (DB-IMPACT-ENERGY) |
| ST | 4.2 (DB-PEDAL-OVERLOAD) | 9.9 (DB-PEDAL-OVERLOAD) | 21 (DB-PEDAL-OVERLOAD) | no allowable | 12 (DB-PEDAL-OVERLOAD) |
| HT | 2.6 (DB-IMPACT-ENERGY) | 6.1 (DB-IMPACT-ENERGY) | 13 (DB-IMPACT-ENERGY) | no allowable | 7.7 (DB-IMPACT-ENERGY) |
| CS | 6.4 (DB-IMPACT-ENERGY) | 15 (DB-IMPACT-ENERGY) | 32 (DB-IMPACT-ENERGY) | no allowable | 19 (DB-IMPACT-ENERGY) |
| SS | 3.5 (DB-PEDAL-OVERLOAD) | 8.4 (DB-PEDAL-OVERLOAD) | 18 (DB-PEDAL-OVERLOAD) | no allowable | 11 (DB-PEDAL-OVERLOAD) |

### G5. Steel benchmark calibration (information)

Highest von Mises stress / yield in the chosen steel benchmark tube (thinnest section) under the base loads at FoS 1.0, per kind of case:

| Tube | static | impact screening | fatigue peak |
|---|---|---|---|
| TT | 1.28 (DB-PEDAL-OVERLOAD) | 2.69 (DB-IMPACT-ENERGY) | 0.70 (DB-HFAT) |
| DT | 2.18 (DB-PEDAL-OVERLOAD) | 3.21 (DB-IMPACT-ENERGY) | 0.70 (DB-HFAT) |
| ST | 1.45 (DB-PEDAL-OVERLOAD) | 1.67 (DB-IMPACT-ENERGY) | 0.56 (DB-PEDAL) |
| HT | 0.30 (R-REAR-IMPACT) | 0.55 (DB-IMPACT-ENERGY) | 0.15 (DB-REAR-TRI) |
| CS | 0.81 (DB-PEDAL-OVERLOAD) | 0.73 (DB-IMPACT-ENERGY) | 0.34 (DB-PEDAL) |
| SS | 1.13 (DB-PEDAL-OVERLOAD) | 0.59 (DB-IMPACT-ENERGY) | 0.46 (DB-PEDAL) |

### G6. Geometry

| Tube | c-c length (mm) | Benchmark max OD (mm) | Min cured wall (mm) |
|---|---|---|---|
| TT | 561.7 | 31.7 | 1.397 |
| DT | 632.4 | 42.0 | 1.397 |
| ST | 540.0 | 29.8 | 1.397 |
| HT | 125.0 | 46.0 | 1.397 |
| CS | 436.6 | 30.0 | 1.219 |
| SS | 523.1 | 16.0 | 1.219 |

Angles between tube axes (deg): HT-TT 77.3, HT-DT 62.5, ST-TT 78.7, ST-DT 61.1, ST-SS 49.0, CS-SS 68.0, ST-CS (3D) 63.2.

Head tube: TT+DT footprint of the benchmark ODs along the HT = 79.8 mm; available after two edge allowances = 105 mm (REQ-G01-GEO-HT-FOOTPRINT).

Tyre clearance (REQ-G01-GEO-CLEARANCE), straight stays:

| Quantity | tyre high | tyre nominal |
|---|---|---|
| ST_max_OD_near_tyre | 62.1 | 62.1 |
| ST_axis_to_rear_axle | 388 | 388 |
| CS_max_width_at_tyre_crown | 25.5 | 30.5 |
| CS_centre_offset_at_tyre_crown | 41.3 | 41.3 |
| SS_max_width_at_tyre_crown | -10.3 | -5.29 |
| SS_centre_offset_at_tyre_crown | 23.4 | 23.4 |

Load reproduction check: largest difference between Appendix A and this rerun = 0.0 (rounded units). Benchmark-section rerun: 54 load components rose more than 10 % (listed in `output/loads_reproduction.txt`); the larger value is used.

| Case | Tube | Component | Appendix A | Benchmark-section rerun | Ratio |
|---|---|---|---|---|---|
| DB-PEDAL-OVERLOAD | SS | N_tension | 456 | 1210 | 2.65 |
| DB-FMASS | CS | M | 94220 | 246069 | 2.61 |
| DB-IMPACT-ENERGY | CS | M | 101564 | 265249 | 2.61 |
| DB-FMASS | CS | T | 4196 | 10009 | 2.39 |
| DB-IMPACT-ENERGY | CS | T | 4523 | 10789 | 2.39 |
| R-BRAKE | CS | M | 20509 | 36862 | 1.80 |
| DB-HFAT | CS | M | 26925 | 48205 | 1.79 |
| R-FORK-CURB | CS | M | 43081 | 77129 | 1.79 |
| DB-FORK-REACTION | CS | M | 14324 | 25644 | 1.79 |
| R-FRONT-IMPACT | CS | M | 8994 | 15461 | 1.72 |
| DB-PEDAL | CS | T | 22590 | 37033 | 1.64 |
| DB-PEDAL-OVERLOAD | CS | T | 57688 | 94440 | 1.64 |
| R-SPRINT | CS | T | 25125 | 40060 | 1.59 |
| R-REAR-IMPACT | CS | M | 20101 | 31236 | 1.55 |
| DB-FMASS | CS | N_compression | 2491 | 3746 | 1.50 |
| DB-IMPACT-ENERGY | CS | N_compression | 2685 | 4038 | 1.50 |
| DB-IMPACT-ENERGY | DT | M | 1580608 | 2376260 | 1.50 |
| DB-FMASS | DT | M | 1466311 | 2204428 | 1.50 |
| DB-IMPACT-ENERGY | TT | N_tension | 464 | 686 | 1.48 |
| DB-FMASS | TT | N_tension | 430 | 637 | 1.48 |
| DB-VFAT | CS | M | 6358 | 9277 | 1.46 |
| DB-IMPACT-ENERGY | DT | N_compression | 5015 | 7285 | 1.45 |
| DB-FMASS | DT | N_compression | 4653 | 6758 | 1.45 |
| DB-PEDAL-OVERLOAD | SS | N_compression | 1877 | 2623 | 1.40 |
| R-BRAKE | SS | N_tension | 101 | 138 | 1.36 |

(29 more in the output file.)
<!-- END GENERATED -->
