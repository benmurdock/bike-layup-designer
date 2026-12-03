# R-003 Raw report (verbatim, as returned by loads-analyst)

## Escalations

**E1. Two standards disagree by more than 20 % on a gravel-relevant magnitude.**
- ASTM F2868-19 (Condition 2, which explicitly covers gravel roads) requires an 800 N forward horizontal fatigue force (`LC-ASTM-C2-HFAT-FTEN`). ISO 4210 racing, the industry default for drop-bar gravel bikes, requires 600 N (`LC-ISO-RACE-HFAT-FFWD`). ASTM is 33 % higher.
- The cycle counts disagree the other way: ASTM needs 50k cycles, ISO 100k (−50 %).
- Under D-014 I took the higher force and the higher cycle count. The comparison table is computed by `calcs/frame/run_build.py` (`CONFLICT_PAIRS`).

**E2. There is evidence that gravel needs loads beyond the road (racing) category.**
- ASTM puts gravel in Condition 2, which has its own higher horizontal load.
- Dirk Zedler (TOUR, 2025) says "There is no separate category for gravel bikes" and that ISO stops at 100 kg total mass.
- Mondince, a frame maker that tests its gravel frame to ISO racing, says racing-tested frames are "not shown to survive the mountain-category impact case".
- Measured kerb-strike fork loads of 2000 N (TUHH) and off-road wheel peaks of 1900 N front and 4000 N rear (De Lorenzo & Hull) are far above the racing test forces.
- **Response:** I propose a design basis at mountain-bike level, per D-014.

**E3. Heat (for the materials researcher).** The rear brake-mount test Stage 1 runs at 100 °C (TBIS; whether ISO does the same is unconfirmed). This may be above LB2's Tg.

## Summary
- **Standards and recommendation.** I surveyed the paywalled standards through free previews, the public Taiwanese TBIS 4210-6 (which adopts ISO's methods and adds stricter stages), and test-lab and manufacturer reports, plus published riding measurements. I recorded every load case with a source. The recommendation (README §1, written for the owner) is:
  - **Design basis:** for each test, the most demanding public value across ISO racing, ISO mountain, ASTM Condition 2 and 3, and TBIS. In effect this is "MTB strength, tested longer" (D-014 applied).
  - **Riding checks:** measured riding static cases are added. They are never scaled down for this rider.
  - **Sensitivity case:** design basis × 1.3 (Mondince's internal release margin).
- **Frame model.** I built and tested a frame-agnostic 3D beam model in `calcs/frame/`. It reads geometry from the build file and maps each case to axial force, torque and bending moment per tube. It envelopes left/right pedal, force sense, rider posture, and each tube's stiffness ×0.5/×2. Fatigue cases also get ranges.
- **Working geometry** (addenda 1 and 2): 2023 Trek Checkpoint SL 5, size 54, with a published straight 1-1/8" fork (Ritchey WCS Carbon Disc Cross: axle-to-crown 383 mm, offset 47 mm).
- **Commit:** `b86a30a` on `run/R-003-loads-analyst`. Not pushed. All 30 pytest tests pass.

## Files written
- `/home/claude/worktrees/R-003/library/standards/load-cases.yaml`
- `/home/claude/worktrees/R-003/library/standards/README.md`
- `/home/claude/worktrees/R-003/builds/gravel-01/requirements/loads-method.md` (method, plus Appendix A: the unedited run output)
- `/home/claude/worktrees/R-003/builds/gravel-01/requirements/placeholder-geometry.yaml`
- `/home/claude/worktrees/R-003/calcs/frame/`: `beam3d.py`, `geometry.py`, `setups.py`, `loadlib.py`, `run_build.py`, `conftest.py`, `__init__.py`, and `tests/` (`test_beam3d.py`, `test_setups.py`, `test_build_inputs.py`)

## Key results (with IDs)
Each design-basis value is selected by `run_build.py::DESIGN_BASIS`:

| Test | Force | Cycles | Notes |
|---|---|---|---|
| Pedalling | 1300 N (`LC-TBIS-MTB-PEDAL-S2-F`) | 120k (`LC-TBIS-RACE-PEDAL-S1-N`) | ISO racing is 1100 N / 100k |
| Horizontal | +1250 N (`LC-TBIS-MTB-HFAT-S2-FFWD`) / −650 N | 120k | |
| Vertical | 1300 N, minimum 0 N | 60k | |
| Falling mass | 22.5 kg dropped 360 mm (`LC-ISO-MTB-FMASS-DROP`) | — | |
| Falling frame | masses 30/10/68 kg, 300 mm drop | — | Test only, not mapped |
| Fork static (MTB) | 1500 N | — | |
| Fork fatigue (MTB) | ±650 N | — | |
| Brake mount | 500 N rearward / 200 N forward | — | TBIS values |

Riding cases:
- **Sprint pedal force:** 1568 N. This is the larger of the two studies (Gross 2017: (232 + 24) N·m ÷ 165 mm crank). Coleman's 1100 N is the smaller value.
- **Saddle:** 1500 N.
- **Handlebar kerb strike:** 700 N.
- **Fork kerb strike:** 2000 N.
- **Front / rear wheel impacts:** 1900 N / 4000 N.
- **Braking:** 7.0 m/s² (`LC-RIDE-BRAKE-DECEL-PITCHOVER` high).

Preliminary tube loads use assumed sections and are given in full in Appendix A. Examples:
- Down tube in the falling-mass screening: compression 4.35 kN, bending 1.43 kN·m.
- Down tube under the kerb-strike fork load: bending 0.54 kN·m.
- Chainstay in the sprint: compression 3.6 kN.
- Down tube in pedalling: torque range 0.23 kN·m, bending range 0.51 kN·m.

Missing (searched, not found publicly):
- ISO 4210-2 pass criteria
- ISO vertical-fatigue minimum force
- ISO MTB pedalling and vertical cycle counts
- ASTM Condition 2 falling mass and falling-frame values
- ISO frame static brake-mount force
- Sprint handlebar pull force

## Assumptions
- **Model sections** (tube OD and wall, E = 50 GPa, G = 20 GPa) are used only to split load between tubes. They are low confidence; the ×0.5/×2 stiffness envelope covers some of that.
- **Joints and fork:** joints are rigid at the centreline intersections with zero offsets. Seatstays meet at the seat-tube top. Steering is locked. The fork is rigid. Lower headset stack is 0.
- **Unknown build details:** 12×142 rear hub, 68 mm BB shell, 165 mm crank, 30T chainring, 11T cog, 12 kg bike, 90 mm stem, 420 mm bar, 180 mm saddle extension.
- **Rider load splits:** posture and bar-fraction splits are assumed. Impact sub-cases where the other wheel would have to pull, or would carry more than the struck wheel, are excluded as non-physical but still listed.
- **Interpretations:** ASTM "tensile" is read as forward. The ISO 7.5° tilt sense is unknown, so both are run. h3 is measured along the seat axis.
- **Scaling:** riding loads are scaled up only. TUHH loads are never scaled, because per-event rider mass is not given.

## Open questions
- **Owner:** actual fork model; Q-03 (hub spacing, BB shell); Q-04 (drivetrain); crank, stem and bar sizes; saddle height; confirm that size 54 fits (the source page did not show Trek's rider-height range).
- **CTO:**
  - I propose a `GEO-` record prefix for geometry and an internal acceleration unit (m/s²) for the glossary and provenance skill.
  - The impact and falling-frame cases need a proper dynamic treatment, or reliance on physical tests.
  - Lateral wheel loads were not found publicly.
- **Note:** the 1.3 sensitivity factor is a project choice, recorded in the README and method note rather than as a library record.

## Confidence and what the verifier should check first
- **High:**
  - ISO impact values (from ISO's own preview)
  - ISO racing fatigue values (two independent public sources)
  - ASTM F2868 and F2614 §5.1 values
  - Solver correctness (hand-checked truss and cantilever tests, equilibrium, rotation invariance)
- **Medium:**
  - Fixture details taken from TBIS
  - Riding measurements
- **Low:**
  - Fork and brake-mount values (TBIS only)
  - Absolute tube loads
  - Impact screening

**Verify first:**
1. Re-read `F2868P §5.1.1` (the 800/600 N interpretation) and the Mondince and Bossi ISO racing values. These drive E1.
2. Check the pedalling rig: supports, tie-rod torque reaction, and the decision to zero the moment about the spindle axis (`setups.py::crank_drive_loads`).
3. Check the impact exclusion rule and the rear-impact posture sensitivity.
4. Independently re-derive DB-HFAT and DB-VFAT tube loads for the baseline sections, using a 2D frame hand model.
