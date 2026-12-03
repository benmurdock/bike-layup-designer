# gravel-01 — Loads method: from frame load cases to tube loads

Run R-003 (loads-analyst), gate G1, 2026-12-02. Updated by R-003 rework-1 (D-018, after VER-003) and rework-2 (after VER-004): see §6.
Inputs:
- `builds/gravel-01/build.yaml` (rider mass)
- `builds/gravel-01/requirements/placeholder-geometry.yaml` (working geometry, sections, mapping assumptions)
- `library/standards/load-cases.yaml` (magnitudes, by ID)

Code: `calcs/frame/` (frame-agnostic, 42 pytest tests). Standards choice:
`library/standards/README.md`.

> **Status:** the tube loads in the appendix are **preliminary**. They depend on
> *assumed* tube sections (`model_sections`) and assumed joint positions. Rerun after the
> G2 tube designs exist. The design basis and the method are what G1 is asked to approve.

## 1. How this build's rider and use enter

| Input | Where from | How it is used |
|---|---|---|
| Rider mass | `build.yaml` → `rider.mass_kg` (owner-stated) | Measured riding loads are scaled by (build rider mass ÷ study rider mass), **only upward** (`run_build.py::scale_up_only`). Where a study cohort was lighter than this rider (the sprint-torque study), the load is scaled up slightly. Where it was heavier, it is not reduced. Rider weight also sets the sprint handlebar pull (pedal force − rider weight) and the braking inertia. |
| Standards loads | `library/standards/load-cases.yaml` | Applied as fixed values, not scaled by rider mass. They are meant for a total mass up to `LC-ISO-SYSTEM-MASS-MAX`; this rider plus the assumed bike mass is below that. |
| Use case | Brief addendum 1: gravel, fire roads and rough unpaved roads, **no luggage** | The design basis is the most demanding value per test across ISO racing and mountain, ASTM Condition 2 and 3, and TBIS (owner rule D-014; brief addendum 2). See README §3. No luggage or rack loads are included. |
| Geometry | Working geometry: Trek Checkpoint SL 5 54 cm frame + Ritchey WCS straight 1-1/8" carbon fork (`GEO-G01-*`) | Node coordinates of the beam model |
| Unknown build details | `model_inputs` and `GEO-*` records marked `assumed` | Chosen at the load-increasing end where the direction is clear (shortest common crank, small chainring, high bike mass). Other unknowns are covered by envelopes. |

## 2. Frame model (`calcs/frame/beam3d.py`, `geometry.py`)

- **Elements:** a linear-elastic 3D Euler–Bernoulli beam with axial, torsion and
  two-plane bending, solved by the direct stiffness method. Each tube is one beam
  between joint nodes on its centreline.
- **Joints:** rigid, transmitting moment. Real bonded and lugged joints are somewhat
  flexible. Assuming rigid joints puts more bending into the joints and less into the
  tube mid-spans. Envelopes from the stiffness variants partly cover this. Joint
  flexibility is a G3 item.
- **Axes:** X forward, Y rider's left, Z up, origin at the BB. Drive side is −Y.
- **Nodes:**
  - BB centre, with the BB shell ends at ±half shell width.
  - Rear axle centre and dropouts at ±half hub spacing.
  - Front axle, placed from the fork's axle-to-crown and offset. (`front_center` is
    used instead when no fork is given.)
  - Head-tube top (from reach and stack) and bottom (along the steering axis).
  - Seat-tube top (from seat angle and length).
  - Tube-junction points, with optional offsets that are currently 0 (`GEO-G01-*-OFFSET`).
  - Stem clamp point above the head tube.
  - Load points at the handlebar and saddle, connected rigidly.
- **Members and groups:**
  - Tubes: HT, TT, DT, ST (split at junctions), CS_L/R (from the BB shell ends to the
    dropouts) and SS_L/R (from the seat-tube junction to the dropouts).
  - Modelled as rigid (1000× the stiffest tube): the BB shell, the rear axle (thru-axle
    clamping), the steerer above the head tube and the fork.
  - The steering is locked: the fork and steerer are rigidly joined to the head tube.
    In-plane loads, which dominate every case here, are unaffected.
- **Sections:** round tubes from `model_sections` (assumed). Because the frame is
  statically indeterminate, how load splits between tubes depends on their relative
  stiffness. Every case is therefore run 13 times: the baseline, plus each tube group's
  EA, EI and GJ ×0.5 and ×2 (`GEO-G01-STIFF-FACTORS`). Every result in the appendix is the
  worst value across all 13 runs.
- **Results per tube group:**
  - Maximum tension N+ and compression N−
  - Maximum |torque| T
  - Maximum resultant bending moment M (at a member end; no loads act along a member)
  - For fatigue cases, the **range** of N, T and the bending-moment vector between any
    two states in the cycle, including the unloaded state.

  The maxima of N, T and M may come from different sub-cases or variants. Combining
  them in one stress check is conservative.
- **Checks built into the tests** (`calcs/frame/tests/`):
  - Cantilever deflection and root moment (PL³/3EI, PL)
  - Torsion (TL/GJ)
  - Pin-jointed triangle truss with hand values: −833.3 N and +666.7 N for a 3-4-5
    geometry under 1000 N
  - Rigid-joint triangle within 1 % of the truss result
  - Symmetric portal frame
  - Rotation invariance
  - Detection of a mechanism (an unstable support set)
  - Global equilibrium in every load set-up
  - The lever rule for the vertical test
  - Tie-rod and chain tension ≈ torque ÷ arm
  - Reproduction of the reference frame's published trail, wheelbase, BB height and
    effective top tube

## 3. Mapping of each load case (`calcs/frame/setups.py`)

| Case | Supports (fixture) | Loads | Sub-cases enveloped |
|---|---|---|---|
| **DB-PEDAL** (ISO §4.3 rig) | Front axle: ux, uy, uz, rx, rz fixed (hub free to rotate). Rear axle: **two readings, both run and enveloped** (rework-1): `link` = uz only (stiff vertical link with ball joint); `pinned` = ux, uy, uz fixed, rotations free (`setups.REAR_RESTRAINTS`). | Pedal force at a crank of `LC-ISO-RACE-PEDAL-CRANK` length, inclined `LC-ISO-RACE-PEDAL-ANGLE` forward-down, offset `LC-ISO-RACE-PEDAL-Q` from the centreline and tilted `LC-ISO-RACE-PEDAL-TILT`. The BB receives the force and its moments except the moment about the spindle axis. That torque goes into a tie rod running from height `LC-ISO-RACE-PEDAL-RC` above the BB to the rear axle at drive-side offset `LC-ISO-RACE-PEDAL-TIE`. | Left and right pedal; tilt outward and inward (the sense of the tilt is unconfirmed); both rear readings |
| **DB-PEDAL-OVERLOAD** (static; EFBe, adopted under D-014) | As DB-PEDAL, both rear readings | `LC-EFBE-GRAVITY-PEDAL-MAX` on **one pedal**, crank **straight down** (6 o'clock, `LC-EFBE-GRAVITY-PEDAL-MAX-CRANK`). The force is tilted **laterally** by `LC-EFBE-GRAVITY-PEDAL-MAX-ANGLE`. The source gives neither the dummy crank length nor the pedal offset, so the ISO rig values are used: `LC-ISO-RACE-PEDAL-CRANK` and `LC-ISO-RACE-PEDAL-Q` (150 mm from the centreline). With the crank vertical there is no drive torque, so the tie rod carries nothing. | L/R × tilt in/out × 2 rear readings (8) |
| **DB-REAR-TRI** (TBIS Annex H, fatigue) | Rear axle pinned (ry free) + front roller (uz), per the Annex H text | `LC-TBIS-REAR-TRI-FAT-F` vertically down at the BB node. Minimum 0 N assumed. Applicability uncertain (Annex H is written for suspension frames and a "composite sample"; see the record). | — |
| **DB-FORK-REACTION** (fatigue) | Rear pin + front roller | ± the design-basis fork fatigue amplitude (`LC-TBIS-MTB-FORK-FAT-S2`) at the front axle, in the wheel plane, perpendicular to the steering axis. The roller takes the vertical component, as a ground contact would. | forward / rearward |
| **DB-HFAT** (§4.4) | Rear axle pinned (free about the axle, ry); front axle on a roller (uz) | ±F horizontal at the front axle | Forward and rearward |
| **DB-VFAT** (§4.5) | As HFAT | Downward F at `LC-ISO-RACE-VFAT-H3` up the seat axis from the seat-tube top, then `LC-ISO-RACE-VFAT-OFFSET` rearward. The post is rigid. | — |
| **DB-FMASS** (screening only) | Two rear-dropout readings, enveloped (rework-2): `clamped` (rear axle fully fixed) and `pinned` (rear axle pinned, free about the axle, + front-axle roller) | Energy m·g·h (360 mm drop) is converted to a peak force F = √(2Ek), where k is the model stiffness at the front axle (rearward direction). F is applied rearward at the front axle. | — |
| **DB-IMPACT-ENERGY** (screening, governing) | As DB-FMASS (both readings) | Same method with the design-basis energy `impact_energy_Nmm`: the maximum of the drop energies and the TBIS static energy-absorption requirements (`LC-TBIS-MTB-FMASS-S2-E` governs). The TBIS requirement is applied quasi-statically at the same point and in the same direction as the drop. | — |
| **Falling frame** | **Not mapped.** It is a dynamic test in which the frame rotates about the rear axle; a static equivalent would mostly reflect assumptions. The physical test (G4/G5) is the criterion. Its D-014 masses and drop height are in README §3a. | | |
| **R-SPRINT** | Rear pin + front roller | Pedal at the horizontal crank, pushed straight down. The force is the larger of `LC-RIDE-SPRINT-PEDAL-F` and (`LC-RIDE-SPRINT-TORQUE` + SD) ÷ crank length (`GEO-G01-CRANK`). The drive-side chain runs from the chainring top (`GEO-G01-CHAINRING`) to the cog top (`GEO-G01-COG`). The same-side hand pulls up with (pedal force − rider weight). | Left and right |
| **R-SADDLE** | As above | `LC-RIDE-SEAT-SERVICE` downward at the saddle point | — |
| **R-BAR-CURB** | As above | `LC-RIDE-BAR-CURB` downward at the bar centre | — |
| **R-FORK-CURB** | As above | `LC-RIDE-FORK-CURB` rearward at the front axle (also covers the fork static test) | — |
| **R-FRONT / R-REAR-IMPACT** | As above, self-equilibrated (reactions ≈ 0) | `LC-RIDE-OFFROAD-FRONT` or `-REAR` acts upward at the struck axle. Two unknowns are solved from vertical-force and pitch-moment balance: the rider's total reaction (split over contact points by posture, `GEO-G01-RIDER-POSTURES`) and the other wheel's contact force. Sub-cases are excluded as non-physical if the other wheel would have to pull or would carry more than the struck wheel. This is a lever artefact of treating a dynamic pitching event as static; the excluded sub-cases are still listed. | 4 postures (physical ones only) |
| **R-BRAKE** | Front axle: ux, uy, uz, rx, rz; rear axle: uz (residual) | Deceleration `LC-RIDE-BRAKE-DECEL-PITCHOVER` (high) with all the weight on the front wheel. Ground normal and braking forces act at the contact patch, carried to the front axle through a lever arm. Rider weight and inertia act at the bar and BB in fractions `GEO-G01-BAR-FRACTIONS`; bike mass (`GEO-G01-BIKE-MASS`) acts at the BB. The rear-axle reaction is the equilibrium residual and is reported. | 3 bar fractions |

**Sensitivity case:** every load × 1.3 (README §3c). The model is linear, so every tube
load in the appendix scales by 1.3.

## 4. Limitations and what to do next

1. **Rerun with the real tube sections after G2,** using the same command. Joint offsets
   (`GEO-G01-*-OFFSET` = 0) should be updated from the lug design. Dropped seatstays, if
   chosen, change the seat-tube bending.
2. **Impact cases are screening estimates.** They are quasi-static. The falling-mass
   estimate assumes a rigid fork and that all energy is stored elastically, so it is
   high. Rear-impact results are sensitive to the rider-posture assumption. Physical
   proof and impact tests must carry the decision.
3. **Fatigue ranges are only good for comparing designs.** Ranges are formed only within one *cycle group*: the left and right pedal alternate under the same tilt sense and the same rear-restraint reading (`run_build.py::cycle_group`). Alternative fixtures and tilt senses are enveloped, not paired. Cycle counts from the
   standards are accelerated-test counts, not service life (README §3, "not
   conservative" item 1).
4. **Missing values are not used:** `LC-ISO-RACE-VFAT-FMIN` (0 N is assumed, which gives
   the larger range) and `LC-RIDE-SPRINT-BAR-PULL` (derived from equilibrium instead).
5. **Owner inputs that would change results:**
   - Actual fork model (axle-to-crown, offset)
   - Rear hub spacing and BB shell (Q-03)
   - 1x or 2x drivetrain and chainring (Q-04)
   - Crank length, stem length and bar width
   - Saddle height
6. **Not modelled:**
   - Lateral wheel loads
   - Cornering
   - Bottle-cage and rack bosses
   - Cable ports and other local stress raisers
   - Head-tube bearing contact loads (G3)

## 6. Rework-1 changes (D-018, after VER-003)

| # | Change |
|---|---|
| 1 | `LC-TBIS-MTB-FORK-FAT-S2` (±700 N, Table 11) added. It governs `fork_fatigue` and is mapped by the new DB-FORK-REACTION case. |
| 2 | `LC-TBIS-MTB-FMASS-S2-E` (92.3 J) added. The design basis takes the maximum of all impact energies, so it governs over the 360 mm drop (79.4 J). DB-FMASS (79.4 J) is kept alongside the new DB-IMPACT-ENERGY. |
| 3 | TBIS Annex H rear-triangle fatigue is adopted as DB-REAR-TRI: mapped to all tubes and included in the fatigue ranges. |
| 4 | Pedalling (fatigue and overload) is enveloped over both rear-restraint readings. |
| 5 | EFBe 2500 N static pedal overload is adopted as DB-PEDAL-OVERLOAD. |
| 6 | Library notes now state that the sprint force uses mean + 1 SD of the Gross 2017 torque. |
| 7 | ISO cycle-count records lowered to medium confidence. De Lorenzo & Hull pages corrected: p.402 for the >500 N handlebar and >1500 N front-wheel items, which are **load ranges** from rainflow counting, not peaks; p.403 for the 1900/4000 N peaks; p.399 for rider mass. |
| 8 | Appendix A regenerated. Changes against b86a30a were listed with `runs/R-003/scripts/compare_envelopes.py`. |

**Rework-2 (after VER-004):**

| # | Change |
|---|---|
| R2-1 | DB-PEDAL-OVERLOAD redefined from the source text. One pedal, crank at 6 o'clock, 2500 N tilted 26° **laterally** (inward and outward), left and right, both rear readings. The crank-angle variants in fb7e6e1 were a misreading and are removed. |
| R2-2 | The impact screening cases (DB-FMASS, DB-IMPACT-ENERGY) are enveloped over a clamped and a pinned+roller rear fixture. |
| R2-3 | De Lorenzo & Hull pages recorded as unconfirmed ranges (p.403–404 for the peaks, p.402–403 for the range items). Peak-to-weight wording corrected to ≈2.2× / ≈4.7× of the paper's 850 N normalising load (`runs/R-003/scripts/delorenzo_ratios.py`). The abstract says "approaching 3 and 5 times". |
| R2-4 | Appendix A regenerated. A hand-checkable lateral-tilt overload test was added (`test_overload_lateral_tilt_6oclock_hand_values`). |

## 5. How to reproduce

```
cd <repo root>
python -m pytest calcs/frame                    # 42 tests
python calcs/frame/run_build.py builds/gravel-01/build.yaml \
    builds/gravel-01/requirements/placeholder-geometry.yaml library/standards/load-cases.yaml
```

The appendix below is the unedited output of that command at the R-003 commit.

---

## Appendix A — generated output of `calcs/frame/run_build.py` (R-003)

### Geometry consistency checks (calcs/frame/geometry.py::geometry_checks)

- fork_offset_from_points: 47.0 mm
- trail: 65.9 mm
- front_center_model: 615.0 mm
- front_center_published: 617.4 mm
- front_axle_height_above_bb: 103.1 mm
- axle_to_crown_along_axis: 383.0 mm
- wheelbase: 1034.6 mm
- effective_top_tube: 575.4 mm
- bb_height: 275.0 mm

### Source comparisons (difference of first relative to second)

| record A | A | record B | B | (A-B)/B | > 20 %? |
|---|---|---|---|---|---|
| LC-ASTM-C2-HFAT-FTEN | 800 | LC-ISO-RACE-HFAT-FFWD | 600 | +33.3% | YES |
| LC-ASTM-C2-HFAT-FCOMP | 600 | LC-ISO-RACE-HFAT-FRWD | 600 | +0.0% | no |
| LC-ASTM-C2-HFAT-N | 50000 | LC-ISO-RACE-HFAT-N | 100000 | -50.0% | YES |
| LC-ASTM-C2-VFAT-FMAX | 1200 | LC-ISO-RACE-VFAT-F | 1200 | +0.0% | no |
| LC-ASTM-C2-VFAT-N | 50000 | LC-ISO-RACE-VFAT-N | 50000 | +0.0% | no |
| LC-ISO-RACE-FMASS-DROP | 212 | LC-ASTM-C2-FMASS-DROP | 180 | +17.8% | no |
| LC-TBIS-RACE-PEDAL-S2-F | 1200 | LC-ISO-RACE-PEDAL-F | 1100 | +9.1% | no |
| LC-TBIS-RACE-HFAT-S2-F | 650 | LC-ISO-RACE-HFAT-FFWD | 600 | +8.3% | no |
| LC-TBIS-RACE-VFAT-S2-F | 1300 | LC-ISO-RACE-VFAT-F | 1200 | +8.3% | no |
| LC-ISO-MTB-FMASS-DROP | 360 | LC-ISO-RACE-FMASS-DROP | 212 | +69.8% | YES |
| LC-ISO-MTB-HFAT-FFWD | 1200 | LC-ISO-RACE-HFAT-FFWD | 600 | +100.0% | YES |
| LC-ISO-MTB-PEDAL-F | 1200 | LC-ISO-RACE-PEDAL-F | 1100 | +9.1% | no |

### Design basis (most demanding public value per test, rule D-014)

| quantity | value | governing record | candidates |
|---|---|---|---|
| impact_energy_Nmm | 92300 | LC-TBIS-MTB-FMASS-S2-E | LC-ISO-RACE-FMASS-MASS x g x LC-ISO-RACE-FMASS-DROP, LC-ISO-RACE-FMASS-MASS x g x LC-ISO-MTB-FMASS-DROP, LC-ISO-RACE-FMASS-MASS x g x LC-ASTM-C2-FMASS-DROP, LC-ISO-RACE-FMASS-MASS x g x LC-ASTM-C3-FMASS-DROP, LC-TBIS-RACE-FMASS-S2-E, LC-TBIS-MTB-FMASS-S2-E |
| pedal_force | 1300 | LC-TBIS-MTB-PEDAL-S2-F | LC-ISO-RACE-PEDAL-F, LC-ISO-MTB-PEDAL-F, LC-TBIS-RACE-PEDAL-S1-F, LC-TBIS-RACE-PEDAL-S2-F, LC-TBIS-MTB-PEDAL-S2-F |
| pedal_cycles | 120000 | LC-TBIS-RACE-PEDAL-S1-N | LC-ISO-RACE-PEDAL-N, LC-TBIS-RACE-PEDAL-S1-N, LC-TBIS-RACE-PEDAL-S2-N, LC-TBIS-MTB-PEDAL-S2-N |
| hfat_forward | 1250 | LC-TBIS-MTB-HFAT-S2-FFWD | LC-ISO-RACE-HFAT-FFWD, LC-ISO-MTB-HFAT-FFWD, LC-ASTM-C2-HFAT-FTEN, LC-ASTM-C3-HFAT-FTEN, LC-TBIS-RACE-HFAT-S2-F, LC-TBIS-MTB-HFAT-S2-FFWD |
| hfat_rearward | 650 | LC-TBIS-RACE-HFAT-S2-F | LC-ISO-RACE-HFAT-FRWD, LC-ISO-MTB-HFAT-FRWD, LC-ASTM-C2-HFAT-FCOMP, LC-ASTM-C3-HFAT-FCOMP, LC-TBIS-RACE-HFAT-S2-F, LC-TBIS-MTB-HFAT-S2-FRWD |
| hfat_cycles | 120000 | LC-TBIS-RACE-HFAT-S1-N | LC-ISO-RACE-HFAT-N, LC-ISO-MTB-HFAT-N, LC-ASTM-C2-HFAT-N, LC-ASTM-C3-HFAT-N, LC-TBIS-RACE-HFAT-S1-N, LC-TBIS-RACE-HFAT-S2-N |
| vfat_force | 1300 | LC-TBIS-RACE-VFAT-S2-F | LC-ISO-RACE-VFAT-F, LC-ISO-MTB-VFAT-F, LC-ASTM-C2-VFAT-FMAX, LC-ASTM-C3-VFAT-FMAX, LC-TBIS-RACE-VFAT-S2-F, LC-TBIS-MTB-VFAT-S2-F |
| vfat_cycles | 60000 | LC-TBIS-RACE-VFAT-S1-N | LC-ISO-RACE-VFAT-N, LC-ASTM-C2-VFAT-N, LC-TBIS-RACE-VFAT-S1-N, LC-TBIS-RACE-VFAT-S2-N |
| fmass_drop | 360 | LC-ISO-MTB-FMASS-DROP | LC-ISO-RACE-FMASS-DROP, LC-ISO-MTB-FMASS-DROP, LC-ASTM-C2-FMASS-DROP, LC-ASTM-C3-FMASS-DROP |
| fframe_drop | 300 | LC-ISO-MTB-FFRAME-DROP | LC-ISO-RACE-FFRAME-DROP, LC-ISO-MTB-FFRAME-DROP, LC-ASTM-C3-FFRAME-DROP |
| fframe_m3 | 68000 | LC-TBIS-RACE-FFRAME-S2-M3 | LC-ISO-RACE-FFRAME-M3, LC-TBIS-RACE-FFRAME-S2-M3 |
| fork_static | 1500 | LC-ISO-MTB-FORK-STATIC | LC-ISO-RACE-FORK-STATIC, LC-ISO-MTB-FORK-STATIC |
| fork_fatigue | 700 | LC-TBIS-MTB-FORK-FAT-S2 | LC-ISO-RACE-FORK-FAT, LC-ISO-MTB-FORK-FAT, LC-TBIS-MTB-FORK-FAT-S2 |
| rear_triangle_force | 3700 | LC-TBIS-REAR-TRI-FAT-F | LC-TBIS-REAR-TRI-FAT-F |
| rear_triangle_cycles | 100000 | LC-TBIS-REAR-TRI-FAT-N | LC-TBIS-REAR-TRI-FAT-N |
| pedal_overload | 2500 | LC-EFBE-GRAVITY-PEDAL-MAX | LC-EFBE-GRAVITY-PEDAL-MAX |
| brake_mount_rearward | 500 | LC-ISO-MTB-BRAKEMOUNT-FRWD | LC-ISO-RACE-BRAKEMOUNT-FRWD, LC-ISO-MTB-BRAKEMOUNT-FRWD |
| brake_mount_forward | 200 | LC-ISO-MTB-BRAKEMOUNT-FFWD | LC-ISO-RACE-BRAKEMOUNT-FFWD, LC-ISO-MTB-BRAKEMOUNT-FFWD |

### Riding-case magnitudes (scaled up only; D-014 max)

- sprint_pedal_force_from_force_study: 1100.0
- sprint_pedal_force_from_torque_study: 1568.3
- sprint_pedal_force_used: 1568.3
- front_impact: 1900.0
- rear_impact: 4000.0
- brake_decel: 7.0
- rider_weight_N: 733.5
- chainring_radius: 60.7
- cog_radius: 22.5

### Tube load envelopes (N, N·mm) — 13 stiffness variants each

N+ = max tension, N- = max compression, |T| = max torque, M = max resultant bending moment.


**DB-PEDAL (fatigue peak)**

| tube | N+ (N) | N- (N) | abs T (N·mm) | M (N·mm) | M driver |
|---|---|---|---|---|---|
| HT | 0 | 205 | 101594 | 139717 | L/in/link|DTx0.5 |
| TT | 0 | 796 | 65660 | 115139 | L/in/pinned|DTx0.5 |
| DT | 1107 | 0 | 143745 | 253816 | L/in/link|TTx0.5 |
| ST | 879 | 0 | 53412 | 141406 | R/in/pinned|DTx0.5 |
| SS | 0 | 1013 | 2213 | 22501 | L/in/link|SSx2 |
| CS | 342 | 2025 | 22590 | 43810 | R/in/pinned|DTx0.5 |

**DB-PEDAL-OVERLOAD (static)**

| tube | N+ (N) | N- (N) | abs T (N·mm) | M (N·mm) | M driver |
|---|---|---|---|---|---|
| HT | 0 | 281 | 255927 | 319285 | L/in/pinned|DTx0.5 |
| TT | 0 | 1076 | 230897 | 296882 | R/in/pinned|DTx0.5 |
| DT | 1496 | 0 | 394386 | 1038719 | L/in/link|TTx0.5 |
| ST | 1195 | 0 | 163193 | 365097 | R/in/pinned|DTx0.5 |
| SS | 456 | 1877 | 5292 | 56701 | L/in/link|SSx2 |
| CS | 1605 | 960 | 57688 | 109958 | R/in/pinned|DTx0.5 |

**DB-REAR-TRI (fatigue peak)**

| tube | N+ (N) | N- (N) | abs T (N·mm) | M (N·mm) | M driver |
|---|---|---|---|---|---|
| HT | 0 | 408 | 0 | 224959 | down|DTx0.5 |
| TT | 0 | 1772 | 0 | 8945 | down|HTx0.5 |
| DT | 2464 | 0 | 0 | 45320 | down|HTx0.5 |
| ST | 1893 | 0 | 0 | 8897 | down|STx2 |
| SS | 0 | 1162 | 24 | 556 | down|HTx0.5 |
| CS | 616 | 0 | 36 | 1108 | down|HTx0.5 |

**DB-HFAT (fatigue peak)**

| tube | N+ (N) | N- (N) | abs T (N·mm) | M (N·mm) | M driver |
|---|---|---|---|---|---|
| HT | 495 | 257 | 0 | 222767 | forward|DTx0.5 |
| TT | 63 | 121 | 0 | 197883 | forward|DTx0.5 |
| DT | 1302 | 677 | 0 | 340331 | forward|DTx2 |
| ST | 334 | 643 | 0 | 108982 | forward|STx2 |
| SS | 109 | 57 | 315 | 4370 | forward|DTx0.5 |
| CS | 593 | 308 | 886 | 26925 | forward|CSx2 |

**DB-VFAT (fatigue peak)**

| tube | N+ (N) | N- (N) | abs T (N·mm) | M (N·mm) | M driver |
|---|---|---|---|---|---|
| HT | 146 | 0 | 0 | 63753 | down|STx0.5 |
| TT | 0 | 278 | 0 | 96770 | down|TTx2 |
| DT | 460 | 0 | 0 | 36925 | down|STx0.5 |
| ST | 0 | 555 | 0 | 122450 | down|STx2 |
| SS | 0 | 623 | 561 | 16400 | down|SSx2 |
| CS | 312 | 0 | 80 | 6358 | down|TTx0.5 |

**DB-FMASS (impact screening)**

| tube | N+ (N) | N- (N) | abs T (N·mm) | M (N·mm) | M driver |
|---|---|---|---|---|---|
| HT | 0 | 1736 | 0 | 773063 | drop-energy/pinned|TTx2 |
| TT | 430 | 104 | 0 | 709136 | drop-energy/pinned|TTx2 |
| DT | 0 | 4653 | 0 | 1466311 | drop-energy/pinned|DTx2 |
| ST | 2367 | 0 | 0 | 408891 | drop-energy/clamped|STx2 |
| SS | 0 | 542 | 1748 | 28671 | drop-energy/clamped|SSx2 |
| CS | 0 | 2491 | 4196 | 94220 | drop-energy/pinned|CSx2 |

**DB-IMPACT-ENERGY (impact screening, governing)**

| tube | N+ (N) | N- (N) | abs T (N·mm) | M (N·mm) | M driver |
|---|---|---|---|---|---|
| HT | 0 | 1871 | 0 | 833322 | design-basis-energy/pinned|TTx2 |
| TT | 464 | 112 | 0 | 764412 | design-basis-energy/pinned|TTx2 |
| DT | 0 | 5015 | 0 | 1580608 | design-basis-energy/pinned|DTx2 |
| ST | 2552 | 0 | 0 | 440763 | design-basis-energy/clamped|STx2 |
| SS | 0 | 584 | 1885 | 30906 | design-basis-energy/clamped|SSx2 |
| CS | 0 | 2685 | 4523 | 101564 | design-basis-energy/pinned|CSx2 |

**DB-FORK-REACTION (fatigue peak)**

| tube | N+ (N) | N- (N) | abs T (N·mm) | M (N·mm) | M driver |
|---|---|---|---|---|---|
| HT | 263 | 263 | 0 | 118508 | forward|DTx0.5 |
| TT | 64 | 64 | 0 | 105270 | forward|DTx0.5 |
| DT | 693 | 693 | 0 | 181051 | forward|DTx2 |
| ST | 342 | 342 | 0 | 57977 | forward|STx2 |
| SS | 58 | 58 | 168 | 2325 | forward|DTx0.5 |
| CS | 316 | 316 | 471 | 14324 | forward|CSx2 |

**R-SPRINT (static)**

| tube | N+ (N) | N- (N) | abs T (N·mm) | M (N·mm) | M driver |
|---|---|---|---|---|---|
| HT | 551 | 0 | 82933 | 170688 | R|DTx2 |
| TT | 0 | 955 | 41566 | 44401 | L|DTx0.5 |
| DT | 1422 | 0 | 101068 | 135467 | R|TTx0.5 |
| ST | 1070 | 0 | 40973 | 142875 | L|STx2 |
| SS | 0 | 1065 | 3487 | 21082 | L|SSx2 |
| CS | 0 | 3598 | 25125 | 67299 | R|CSx2 |

**R-SADDLE (static)**

| tube | N+ (N) | N- (N) | abs T (N·mm) | M (N·mm) | M driver |
|---|---|---|---|---|---|
| HT | 0 | 34 | 0 | 61891 | down|STx0.5 |
| TT | 0 | 407 | 0 | 40833 | down|TTx2 |
| DT | 594 | 0 | 0 | 14622 | down|DTx2 |
| ST | 0 | 595 | 0 | 51550 | down|STx2 |
| SS | 0 | 638 | 241 | 7124 | down|SSx2 |
| CS | 330 | 0 | 29 | 2792 | down|CSx2 |

**R-BAR-CURB (static)**

| tube | N+ (N) | N- (N) | abs T (N·mm) | M (N·mm) | M driver |
|---|---|---|---|---|---|
| HT | 0 | 666 | 0 | 79756 | down|DTx0.5 |
| TT | 0 | 113 | 0 | 23315 | down|DTx0.5 |
| DT | 65 | 0 | 0 | 53005 | down|DTx2 |
| ST | 66 | 0 | 0 | 15691 | down|STx2 |
| SS | 0 | 55 | 35 | 481 | down|DTx0.5 |
| CS | 27 | 0 | 133 | 4119 | down|CSx2 |

**R-FORK-CURB (static)**

| tube | N+ (N) | N- (N) | abs T (N·mm) | M (N·mm) | M driver |
|---|---|---|---|---|---|
| HT | 0 | 791 | 0 | 356427 | rearward|DTx0.5 |
| TT | 193 | 0 | 0 | 316612 | rearward|DTx0.5 |
| DT | 0 | 2083 | 0 | 544529 | rearward|DTx2 |
| ST | 1029 | 0 | 0 | 174371 | rearward|STx2 |
| SS | 0 | 175 | 504 | 6992 | rearward|DTx0.5 |
| CS | 0 | 949 | 1418 | 43081 | rearward|CSx2 |

**R-FRONT-IMPACT (static)**

| tube | N+ (N) | N- (N) | abs T (N·mm) | M (N·mm) | M driver |
|---|---|---|---|---|---|
| HT | 0 | 1553 | 0 | 245121 | standing_bar30|DTx0.5 |
| TT | 0 | 1316 | 0 | 52115 | standing_bar50|DTx0.5 |
| DT | 1694 | 0 | 0 | 127727 | standing_bar50|DTx2 |
| ST | 1323 | 0 | 0 | 36405 | standing_bar50|STx2 |
| SS | 0 | 834 | 66 | 1002 | standing_bar50|DTx0.5 |
| CS | 440 | 0 | 293 | 8994 | standing_bar50|CSx2 |

**R-REAR-IMPACT (static)**

| tube | N+ (N) | N- (N) | abs T (N·mm) | M (N·mm) | M driver |
|---|---|---|---|---|---|
| HT | 0 | 2303 | 0 | 441331 | seated_bar|DTx0.5 |
| TT | 0 | 2019 | 0 | 130304 | seated_bar|TTx2 |
| DT | 2847 | 0 | 0 | 169553 | seated_bar|DTx2 |
| ST | 0 | 600 | 0 | 116083 | seated|STx2 |
| SS | 0 | 2190 | 556 | 16754 | seated_bar|SSx2 |
| CS | 1130 | 0 | 504 | 20101 | seated_bar|CSx2 |

**R-BRAKE (static)**

| tube | N+ (N) | N- (N) | abs T (N·mm) | M (N·mm) | M driver |
|---|---|---|---|---|---|
| HT | 0 | 918 | 0 | 145383 | bar0.3|DTx0.5 |
| TT | 314 | 0 | 0 | 154661 | bar0.3|DTx0.5 |
| DT | 0 | 326 | 0 | 258625 | bar0.3|DTx2 |
| ST | 471 | 0 | 0 | 83799 | bar0.3|STx2 |
| SS | 101 | 65 | 251 | 3555 | bar0.3|DTx0.5 |
| CS | 37 | 49 | 678 | 20509 | bar0.3|CSx2 |

### Fatigue ranges (max difference between any two states of the cycle, incl. unloaded)


**DB-PEDAL (fatigue peak) — ranges**

| tube | N range (N) | T range (N·mm) | M range (N·mm) |
|---|---|---|---|
| HT | 205 | 189751 | 205146 |
| TT | 796 | 130228 | 216379 |
| DT | 1107 | 278053 | 505993 |
| ST | 879 | 100730 | 274040 |
| SS | 1013 | 3290 | 34299 |
| CS | 2025 | 38417 | 51337 |

**DB-REAR-TRI (fatigue peak) — ranges**

| tube | N range (N) | T range (N·mm) | M range (N·mm) |
|---|---|---|---|
| HT | 408 | 0 | 224959 |
| TT | 1772 | 0 | 8945 |
| DT | 2464 | 0 | 45320 |
| ST | 1893 | 0 | 8897 |
| SS | 1162 | 24 | 556 |
| CS | 616 | 36 | 1108 |

**DB-HFAT (fatigue peak) — ranges**

| tube | N range (N) | T range (N·mm) | M range (N·mm) |
|---|---|---|---|
| HT | 752 | 0 | 338606 |
| TT | 184 | 0 | 300782 |
| DT | 1979 | 0 | 517303 |
| ST | 977 | 0 | 165653 |
| SS | 166 | 479 | 6643 |
| CS | 902 | 1347 | 40927 |

**DB-VFAT (fatigue peak) — ranges**

| tube | N range (N) | T range (N·mm) | M range (N·mm) |
|---|---|---|---|
| HT | 146 | 0 | 63753 |
| TT | 278 | 0 | 96770 |
| DT | 460 | 0 | 36925 |
| ST | 555 | 0 | 122450 |
| SS | 623 | 561 | 16400 |
| CS | 312 | 80 | 6358 |

**DB-FORK-REACTION (fatigue peak) — ranges**

| tube | N range (N) | T range (N·mm) | M range (N·mm) |
|---|---|---|---|
| HT | 526 | 0 | 237017 |
| TT | 129 | 0 | 210541 |
| DT | 1385 | 0 | 362101 |
| ST | 684 | 0 | 115953 |
| SS | 116 | 335 | 4650 |
| CS | 631 | 943 | 28648 |

### Sub-case information and baseline support reactions (N)

- DB-PEDAL (fatigue peak) [L/out/link]: tie_rod_tension=2126.5 reactions={'FA': [0.0, -169.7, 687.7], 'RA': [0.0, 0.0, 601.2]}
- DB-PEDAL (fatigue peak) [L/in/link]: tie_rod_tension=2126.5 reactions={'FA': [0.0, 169.7, 687.7], 'RA': [0.0, 0.0, 601.2]}
- DB-PEDAL (fatigue peak) [R/out/link]: tie_rod_tension=2126.5 reactions={'FA': [0.0, 169.7, 687.7], 'RA': [0.0, 0.0, 601.2]}
- DB-PEDAL (fatigue peak) [R/in/link]: tie_rod_tension=2126.5 reactions={'FA': [-0.0, -169.7, 687.7], 'RA': [-0.0, 0.0, 601.2]}
- DB-PEDAL (fatigue peak) [L/out/pinned]: tie_rod_tension=2126.5 reactions={'FA': [-67.0, -214.5, 686.0], 'RA': [67.0, 44.8, 602.9]}
- DB-PEDAL (fatigue peak) [L/in/pinned]: tie_rod_tension=2126.5 reactions={'FA': [-67.0, 21.5, 686.0], 'RA': [67.0, 148.2, 602.9]}
- DB-PEDAL (fatigue peak) [R/out/pinned]: tie_rod_tension=2126.5 reactions={'FA': [-67.0, 170.1, 686.0], 'RA': [67.0, -0.4, 602.9]}
- DB-PEDAL (fatigue peak) [R/in/pinned]: tie_rod_tension=2126.5 reactions={'FA': [-67.0, -65.9, 686.0], 'RA': [67.0, -103.8, 602.9]}
- DB-PEDAL-OVERLOAD (static) [L/out/link]: tie_rod_tension=0.0 reactions={'FA': [-0.0, -1095.9, 930.2], 'RA': [0.0, 0.0, 1316.8]}
- DB-PEDAL-OVERLOAD (static) [L/in/link]: tie_rod_tension=0.0 reactions={'FA': [0.0, 1095.9, 930.2], 'RA': [0.0, 0.0, 1316.8]}
- DB-PEDAL-OVERLOAD (static) [R/out/link]: tie_rod_tension=0.0 reactions={'FA': [0.0, 1095.9, 930.2], 'RA': [0.0, -0.0, 1316.8]}
- DB-PEDAL-OVERLOAD (static) [R/in/link]: tie_rod_tension=0.0 reactions={'FA': [-0.0, -1095.9, 930.2], 'RA': [0.0, 0.0, 1316.8]}
- DB-PEDAL-OVERLOAD (static) [L/out/pinned]: tie_rod_tension=0.0 reactions={'FA': [-105.2, -711.3, 927.4], 'RA': [105.2, -384.6, 1319.5]}
- DB-PEDAL-OVERLOAD (static) [L/in/pinned]: tie_rod_tension=0.0 reactions={'FA': [-105.2, 452.3, 927.4], 'RA': [105.2, 643.7, 1319.5]}
- DB-PEDAL-OVERLOAD (static) [R/out/pinned]: tie_rod_tension=0.0 reactions={'FA': [-105.2, 711.3, 927.4], 'RA': [105.2, 384.6, 1319.5]}
- DB-PEDAL-OVERLOAD (static) [R/in/pinned]: tie_rod_tension=0.0 reactions={'FA': [-105.2, -452.3, 927.4], 'RA': [105.2, -643.7, 1319.5]}
- DB-REAR-TRI (fatigue peak) [down]:  reactions={'RA': [0.0, -0.0, 2168.3], 'FA': [0.0, -0.0, 1531.7]}
- DB-HFAT (fatigue peak) [forward]:  reactions={'RA': [-1250.0, -0.0, -32.7], 'FA': [0.0, 0.0, 32.7]}
- DB-HFAT (fatigue peak) [rearward]:  reactions={'RA': [650.0, 0.0, 17.0], 'FA': [-0.0, 0.0, -17.0]}
- DB-VFAT (fatigue peak) [down]:  reactions={'RA': [-0.0, 0.0, 1136.7], 'FA': [-0.0, -0.0, 163.3]}
- DB-FMASS (impact screening) [drop-energy/clamped]: energy_Nmm=79433.9, stiffness=114.6, force=4266.3 reactions={'RA': [4266.3, 0.0, -0.0]}
- DB-FMASS (impact screening) [drop-energy/pinned]: energy_Nmm=79433.9, stiffness=118.0, force=4329.2 reactions={'RA': [4329.2, 0.0, 113.4], 'FA': [-0.0, -0.0, -113.4]}
- DB-IMPACT-ENERGY (impact screening, governing) [design-basis-energy/clamped]: energy_Nmm=92300.0, stiffness=114.6, force=4598.8 reactions={'RA': [4598.8, 0.0, -0.0]}
- DB-IMPACT-ENERGY (impact screening, governing) [design-basis-energy/pinned]: energy_Nmm=92300.0, stiffness=118.0, force=4666.7 reactions={'RA': [4666.7, 0.0, 122.2], 'FA': [-0.0, 0.0, -122.2]}
- DB-FORK-REACTION (fatigue peak) [forward]:  reactions={'RA': [-665.0, -0.0, -17.4], 'FA': [0.0, -0.0, -201.2]}
- DB-FORK-REACTION (fatigue peak) [rearward]:  reactions={'RA': [665.0, 0.0, 17.4], 'FA': [-0.0, 0.0, 201.2]}
- R-SPRINT (static) [L]: chain_tension=4276.2, bar_pull=834.8 reactions={'RA': [-0.0, 0.0, 570.0], 'FA': [-0.0, 0.0, 163.6]}
- R-SPRINT (static) [R]: chain_tension=4276.2, bar_pull=834.8 reactions={'RA': [-0.0, 0.0, 570.0], 'FA': [-0.0, 0.0, 163.6]}
- R-SADDLE (static) [down]:  reactions={'RA': [0.0, 0.0, 1180.7], 'FA': [0.0, 0.0, 319.3]}
- R-BAR-CURB (static) [down]:  reactions={'RA': [0.0, -0.0, 83.0], 'FA': [0.0, 0.0, 617.0]}
- R-FORK-CURB (static) [rearward]:  reactions={'RA': [2000.0, 0.0, 52.4], 'FA': [-0.0, -0.0, -52.4]}
- R-FRONT-IMPACT (static) [standing_bar30]: rider_total=-3428.3, other_wheel=1528.3, physical=1.0 reactions={'RA': [0.0, -0.0, -0.0], 'FA': [0.0, -0.0, -0.0]}
- R-FRONT-IMPACT (static) [standing_bar50]: rider_total=-2933.5, other_wheel=1033.5, physical=1.0 reactions={'RA': [0.0, -0.0, -0.0], 'FA': [0.0, 0.0, -0.0]}
- R-FRONT-IMPACT (static) [seated]: rider_total=-6478.2, other_wheel=4578.2, physical=0.0 reactions={'RA': [0.0, -0.0, -0.0], 'FA': [0.0, -0.0, -0.0]}
- R-FRONT-IMPACT (static) [seated_bar]: rider_total=-4188.3, other_wheel=2288.3, physical=0.0 reactions={'RA': [0.0, -0.0, -0.0], 'FA': [0.0, 0.0, -0.0]}
- R-REAR-IMPACT (static) [standing_bar30]: rider_total=-8972.8, other_wheel=4972.8, physical=0.0 reactions={'RA': [0.0, -0.0, -0.0], 'FA': [0.0, 0.0, -0.0]}
- R-REAR-IMPACT (static) [standing_bar50]: rider_total=-11353.9, other_wheel=7353.9, physical=0.0 reactions={'RA': [-0.0, -0.0, -0.0], 'FA': [0.0, 0.0, -0.0]}
- R-REAR-IMPACT (static) [seated]: rider_total=-5660.1, other_wheel=1660.1, physical=1.0 reactions={'RA': [0.0, -0.0, -0.0], 'FA': [0.0, -0.0, -0.0]}
- R-REAR-IMPACT (static) [seated_bar]: rider_total=-7321.2, other_wheel=3321.2, physical=1.0 reactions={'RA': [0.0, -0.0, -0.0], 'FA': [0.0, -0.0, -0.0]}
- R-BRAKE (static) [bar0.3]: braking_force=607.6, normal_force=851.2 reactions={'FA': [-0.0, -0.0, -159.4], 'RA': [0.0, 0.0, 159.4]}
- R-BRAKE (static) [bar0.5]: braking_force=607.6, normal_force=851.2 reactions={'FA': [-0.0, -0.0, -30.1], 'RA': [-0.0, 0.0, 30.1]}
- R-BRAKE (static) [bar0.7]: braking_force=607.6, normal_force=851.2 reactions={'FA': [-0.0, -0.0, 99.2], 'RA': [0.0, -0.0, -99.2]}
