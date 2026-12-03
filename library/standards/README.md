# Standards and load cases — landscape and recommended design basis

Library folder, so nothing here is specific to one frame. Numbers live in
[`load-cases.yaml`](load-cases.yaml) as records with IDs. This page names them by ID
only. Written by the loads-analyst in run R-003 (2026-12-02).

---

## 1. Plain-language summary (for approval)

**What this decides.** Every frame has to be checked against a set of loads: how hard
riders push on the pedals, how hard the front wheel hits things, how hard the bike gets
dropped. These loads come from bicycle safety standards and from studies that measured
real riding. The owner has left the choice of loads to us. The owner's rule D-014 says
that when sources disagree, we take the harder one.

**The problem.** No standard has a "gravel" category. The international standard
(ISO 4210) has city, young adult, mountain (MTB) and racing (road) categories. The
American system (ASTM F2043) sorts bikes by riding "condition". **Condition 2
explicitly includes gravel roads**, with drops up to about 15 cm. Test labs and
manufacturers usually test drop-bar gravel bikes to the ISO **racing** category. One
expert (Dirk Zedler) points out that this has no gravel-specific basis.

**Our proposal (decision to approve).**
1. **Design basis = the hardest public value for each test.** We compare ISO racing,
   ISO mountain, ASTM Condition 2, ASTM Condition 3 and the stricter Taiwanese test-lab
   version of ISO (TBIS 4210-6). For each test we take the highest force and the longest
   cycle count. In practice this is roughly **"mountain-bike strength, tested longer"**.
   It is harder than any single standard requires of a gravel bike.
2. **Plus real-riding checks.** Separate checks for an all-out standing sprint, a
   kerb strike, a hard pothole hit at either wheel and an emergency stop. They use
   measured loads from published studies. We never scale them down for a lighter rider.
3. **Sensitivity case = design basis × 1.3.** This copies one manufacturer's published
   internal margin on top of ISO. It shows how much reserve the design has. It is not a
   pass/fail line.

**Why this is reasonable.** Carbon parts made by hand with wet layup vary more than
factory parts. Bonded joints and lugs are presumed weakest. There is no lab to catch
mistakes before the bike is ridden. Designing to MTB-level loads costs some weight, and
the project ranks weight last.

**What it does *not* cover (see §5):** luggage, crash damage, heat, and the fact that
lab test cycles are far fewer than a lifetime of riding. These are handled elsewhere:
by safety factors, the design strain limit (D-003) and the proof tests.

---

## 2. Standards landscape

| Regime | What it is | Public access | Gravel? | Used for |
|---|---|---|---|---|
| **ISO 4210-6:2023** (test methods) + ISO 4210-2 (requirements) | International frame/fork test methods. Categories: city & trekking, young adult, mountain, racing. Frame tests: falling mass, falling frame, pedalling fatigue, horizontal fatigue, vertical fatigue, rear brake mount (new in 2023). | Paywalled. The free preview has §4.1–4.2 tables and the start of §4.3. Fatigue values are confirmed by two independent public sources (test reports from Mondince and Bossi). | No gravel category. Industry default for drop-bar gravel bikes is **racing**. Mondince notes that racing-tested frames are "not shown to survive the mountain-category impact case". | `LC-ISO-RACE-*`, `LC-ISO-MTB-*` |
| **EN 14764 / 14766 / 14781** | Former EU city / MTB / racing standards, replaced by ISO 4210:2014/2015. | n/a | — | Background only. TUHH quotes the ISO MTB and city values under these names. |
| **TBIS 4210-6** (Taiwan Bicycle Association, 2019 and 2026 editions) | Adopts the ISO 4210-6 methods and adds a second, harder stage. Stage 1 = ISO forces with about 20 % more cycles. Stage 2 = roughly +8–9 % force at ISO cycle counts. Extra annexes: rear-triangle fatigue and stiffness tests. | **Free, full text.** | No gravel category. | `LC-TBIS-*`. Source for the ISO fixture details (pedal offset, tilt, tie rod, seat-post extension). |
| **EN 17406:2020** | Use classification (categories 0–6) shown on bikes in the EU. A classification, not a set of test loads. | Paywalled. Category text only via manufacturers (e.g. Cube: category 2 = "unpaved roads and gravel paths … drops up to 15 cm"). | Category 2 matches gravel. | Classification only. |
| **ASTM F2043** | US use classification, conditions 0–5. **Condition 2 = "unpaved and gravel roads and trails with moderate grades … drops … 15 cm (6 in.) or less"**. | Free preview, plus manufacturer charts (Salsa). | **Yes: Condition 2.** | Category choice |
| **ASTM F2711-19** (methods) + **F2802** (Cond. 1), **F2868** (Cond. 2), **F2614** (Cond. 3) | Frame tests: horizontal fatigue, vertical fatigue, falling mass, falling frame. **There is no pedalling fatigue test.** | Free previews show the §5 requirement values for F2868 and F2614. | F2868 = Condition 2 (gravel) | `LC-ASTM-C2-*`, `LC-ASTM-C3-*` |
| **Test-lab practice beyond ISO**: EFBe TRI-TEST, Zedler | Labs' own, harsher programmes. EFBe "Gravity" (for MTB) uses a 1300 N pedalling force and a 2500 N static pedal overload. Zedler says ISO "sets a floor, not a ceiling" and caps total mass at 100 kg. | Partial (press releases, interviews). | Zedler: "There is no separate category for gravel bikes." | Context only (`LC-EFBE-GRAVITY-*`, `LC-ISO-SYSTEM-MASS-MAX`) |
| **Measured riding loads** | De Lorenzo & Hull 1999 (MTB, off-road wheel and handlebar loads, 75 kg riders; peaks ≈2.2× front and ≈4.7× rear of the 850 N rider-plus-equipment weight); TUHH 2015 (handlebar, fork and seat-post service and kerb-strike loads, 55–98 kg riders); Coleman & Hale 1998 and Gross et al. 2017 (sprint pedal force and crank torque); Huertas-Leyva 2019 (braking decelerations, citing pitch-over limits). | Open access or abstract. | MTB data cover worse terrain than gravel. Road/e-bike data cover milder terrain. | `LC-RIDE-*` |

### Key comparisons (computed by `calcs/frame/run_build.py`, table "Source comparisons")

- **ASTM Condition 2 vs ISO racing, horizontal fatigue:** ASTM requires a larger forward
  (tensile) force (`LC-ASTM-C2-HFAT-FTEN` vs `LC-ISO-RACE-HFAT-FFWD`, +33 %) but half the
  cycles (`LC-ASTM-C2-HFAT-N` vs `LC-ISO-RACE-HFAT-N`). **This is a >20 % disagreement
  (escalated).**
- **Vertical fatigue:** same peak force in ISO racing and ASTM Condition 2. ASTM has a
  120 N minimum (`LC-ASTM-C2-VFAT-FMIN`). The ISO minimum is missing; we assume 0 N, which
  gives the larger load swing.
- **Falling mass drop height:** ISO racing is 18 % above ASTM Condition 2; ISO mountain
  is 70 % above ISO racing.
- **ISO mountain vs racing:** the forward horizontal force doubles and the falling-mass
  drop height rises 70 %. These are different categories rather than a disagreement
  between standards. Choosing between them is the key decision; under D-014 we take mountain.

---

## 3. Recommended design basis (decision proposal; owner rule D-014 applied)

### 3a. Standard frame tests: the most demanding value per test

`calcs/frame/run_build.py::DESIGN_BASIS` lists the candidate IDs for each test and picks
the maximum. Records marked missing cannot be selected. Result:

| Test | Governing record (force) | Governing record (cycles) | Note |
|---|---|---|---|
| Pedalling fatigue | `LC-TBIS-MTB-PEDAL-S2-F` | `LC-TBIS-RACE-PEDAL-S1-N` | Fixture dimensions from `LC-ISO-RACE-PEDAL-*` (crank 175 mm, 45°, 150 mm, 7.5°, Rc 75 mm) |
| Horizontal fatigue, forward | `LC-TBIS-MTB-HFAT-S2-FFWD` | `LC-TBIS-RACE-HFAT-S1-N` | Covers ASTM C2 and C3 and ISO mountain |
| Horizontal fatigue, rearward | `LC-TBIS-RACE-HFAT-S2-F` (equal to `LC-TBIS-MTB-HFAT-S2-FRWD`) | as above | |
| Vertical fatigue | `LC-TBIS-RACE-VFAT-S2-F` | `LC-TBIS-RACE-VFAT-S1-N` | Minimum 0 N (larger swing than ASTM's 120 N) |
| Falling mass | `LC-ISO-MTB-FMASS-DROP`, striker `LC-ISO-RACE-FMASS-MASS` | — | Equal to `LC-ASTM-C3-FMASS-DROP`. As an energy (79.4 J), it is exceeded by the TBIS mountain static energy-absorption requirement `LC-TBIS-MTB-FMASS-S2-E` (92.3 J), which governs the impact screening (rework-1). |
| Rear-triangle fatigue (TBIS Annex H) | `LC-TBIS-REAR-TRI-FAT-F` | `LC-TBIS-REAR-TRI-FAT-N` | Adopted under D-014 (rework-1). Applicability to rigid composite frames is uncertain: the annex is written for suspension frames and refers to a "composite sample". |
| Static pedal overload (EFBe) | `LC-EFBE-GRAVITY-PEDAL-MAX` (one pedal, crank at 6 o'clock `LC-EFBE-GRAVITY-PEDAL-MAX-CRANK`, force tilted 26° laterally `LC-EFBE-GRAVITY-PEDAL-MAX-ANGLE`) | static | Adopted under D-014 (rework-1), even though it comes from a gravity-MTB test programme. Definition corrected in rework-2. |
| Falling frame | `LC-ISO-MTB-FFRAME-DROP`; masses `LC-ISO-RACE-FFRAME-M1/M2`, M3 from `LC-TBIS-RACE-FFRAME-S2-M3` | — | Physical test only (see loads-method) |
| Fork reactions into the head tube | `LC-ISO-MTB-FORK-STATIC`; fatigue `LC-TBIS-MTB-FORK-FAT-S2` (±700 N, above ISO mountain ±650 N); torsion `LC-ISO-RACE-FORK-TORSION` | `LC-TBIS-MTB-FORK-FAT-S2-N` | These are fork tests, but their reactions load the head tube, down tube and top tube. The fork static force acting rearward at the front axle is covered by the larger kerb-strike case `LC-RIDE-FORK-CURB`. The fatigue amplitude is mapped as DB-FORK-REACTION, because its rearward component exceeds the 650 N horizontal basis. Head-tube bearing loads are a G3 item. |
| Rear brake mount | `LC-ISO-MTB-BRAKEMOUNT-FRWD`, `LC-ISO-MTB-BRAKEMOUNT-FFWD`; arm `LC-ISO-RACE-BRAKEMOUNT-ARM`; cycles `LC-ISO-RACE-BRAKEMOUNT-N1/N2` | Stage 1 at 100 °C | TBIS values; ISO not confirmed. Mount and lug design are joint/fitting items (G3). |

Where D-014 was applied:
- Category: mountain instead of racing (frame tests, fork reactions and brake mount).
- Force: TBIS Stage 2 instead of ISO.
- Cycles: TBIS Stage 1 instead of ISO.
- Fatigue minimum: 0 N instead of ASTM's 120 N.
- Impact energy: TBIS mountain static energy instead of the 360 mm drop energy (rework-1).
- Lab-only tests (TBIS Annex H rear triangle, EFBe static pedal overload) are adopted, despite uncertain applicability (rework-1, D-018).
- Pedalling fixture: both readings of the rear-axle restraint are enveloped (rework-1).

Combining the highest force with the highest cycle count asks for more than any single
standard does.

### 3b. Riding load cases (static strength), unscaled or scaled up only

| Case | Records | Rule applied |
|---|---|---|
| Out-of-saddle sprint | `LC-RIDE-SPRINT-PEDAL-F` and `LC-RIDE-SPRINT-TORQUE` (+1 SD, `LC-RIDE-SPRINT-TORQUE-SD`) ÷ the build's crank length; **the larger is used** (D-014) | Scaled up only by rider mass; handlebar pull from rider equilibrium (`LC-RIDE-SPRINT-BAR-PULL` is missing) |
| Saddle load | `LC-RIDE-SEAT-SERVICE` | Not scaled (TUHH riders up to 98 kg) |
| Kerb strike, handlebar | `LC-RIDE-BAR-CURB` (misuse; used in place of service `LC-RIDE-BAR-SERVICE`) | D-014: misuse value chosen |
| Kerb strike, fork | `LC-RIDE-FORK-CURB` (in place of `LC-RIDE-FORK-SERVICE`) | D-014 |
| Wheel impacts, front / rear | `LC-RIDE-OFFROAD-FRONT`, `LC-RIDE-OFFROAD-REAR` (MTB rough trail) | Rougher terrain than the stated gravel use, kept anyway (D-014). Scaled up only. |
| Hard front braking | `LC-RIDE-BRAKE-DECEL-PITCHOVER` (`high`) | D-014: upper end of the range |

### 3c. Sensitivity case

All of 3a and 3b × 1.3, taken from Mondince's published "internal 1.3× release
protocol" (1.3× ISO racing). The model is linear, so tube loads scale by the same factor.

### What is conservative about this basis

- Mountain-category forces and impacts are applied to a bike the owner will ride on fire
  roads and rough unpaved roads, not MTB trails, and with no luggage (brief addendum 1).
- TBIS Stage 2 forces are combined with Stage 1 cycle counts.
- Measured riding loads are never scaled down. The worst of rider posture and load
  split, and of tube-stiffness variations (×0.5 / ×2 per tube), is enveloped.
- The fatigue load swing assumes a minimum of 0 N.
- Impact screening uses an energy method with a rigid fork, which overestimates peak force.

### What is *not* conservative, or is not covered

1. **The cycle counts do not represent the bike's life.** Standards use 50k–120k cycles
   at high load as an accelerated test calibrated on metal and factory carbon. TUHH
   (§6) multiplies measured service cycles by about 1000 to cover 20,000 km. A composite
   fatigue check must not treat the test cycle count as the service life. The design
   strain limit (D-003) has to cover this.
2. **No luggage, rack or bikepacking loads.** This follows the owner's answer to Q-05.
   Zedler warns that loaded gravel bikes exceed ISO's 100 kg system mass
   (`LC-ISO-SYSTEM-MASS-MAX`). Adding luggage later would need a new load run.
3. **Lateral and torsional loads.** The only lateral load in the ISO frame tests comes
   from the pedalling test. Out-of-plane loads from cornering, wheel side loads and
   frame torsion from standing climbs are covered only by the pedalling and sprint cases.
   Lateral wheel impact loads were not found publicly; De Lorenzo measured in-plane loads only.
4. **Impacts are dynamic.** The quasi-static screening and riding impact cases are
   approximate. The falling-mass and falling-frame tests themselves are the real criterion.
5. **Heat.** The rear brake mount test Stage 1 runs at 100 °C (TBIS, `LC-ISO-RACE-BRAKEMOUNT-T1`).
   This may be above the resin's Tg; the materials researcher needs to check.
6. **Local damage** (rock strikes, clamp crush, crash damage) is not a load case here. It
   belongs to the tube and joint checks and to the design strain limit.
7. **Pass criteria.** The ISO 4210-2 pass criteria are missing, apart from "no cracks".
   ASTM's falling-mass limit of under 40 mm permanent set is recorded.
8. **The measured riding data are thin.** Samples are small. The road data come from
   e-bikes and the off-road data from suspension MTBs. A rigid gravel fork on the same
   terrain could see higher peaks, but this has not been quantified.

---

## 4. Missing values (searched, not found publicly)

`LC-ISO-RACE-FMASS-PASS`, `LC-ISO-RACE-FFRAME-PASS`, `LC-ISO-RACE-PEDAL-PASS`,
`LC-ISO-RACE-VFAT-FMIN`, `LC-ISO-RACE-BRAKEMOUNT-STATIC`, `LC-ISO-MTB-PEDAL-N`,
`LC-ISO-MTB-VFAT-N`, `LC-ASTM-C2-FMASS-MASS`, `LC-ASTM-C2-FFRAME-ALL`,
`LC-RIDE-SPRINT-BAR-PULL`.

Values whose ISO origin is unconfirmed and that are recorded from TBIS (marked as such):
the fork and rear brake mount values. The 150 mm pedal offset, the 7.5° tilt and the sense
of that tilt, the tie-rod offset, h3 and the 70 mm offset are TBIS text describing the
ISO method.

## 5. How these records are used

`calcs/frame/` maps each case onto a beam model of the build's frame. The method, and
how rider mass and use case enter, is described in each build's
`requirements/loads-method.md`. Missing records raise an error in code instead of being
treated as zero.
