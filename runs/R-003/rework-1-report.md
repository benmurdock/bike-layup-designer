# R-003 Rework-1 raw report (verbatim, as returned by loads-analyst)

## R-003 rework-1: done

All 8 rework items are in, committed as **`fb7e6e1`** on `run/R-003-loads-analyst` (on top of `b86a30a`). Same author and trailers (Run: R-003, Gate: G1); not pushed. All 38 tests pass (30 before). Appendix A in `builds/gravel-01/requirements/loads-method.md` is regenerated, and the method note has a new §6 listing the changes.

### Escalation
**TBIS Annex H may not be meant for frames like ours.** Annex H is marked normative, but H.1 Note 3 says the sample "should be a suspension frame", and the pass criterion talks about "the composite sample". It is unclear whether TBIS intends it for rigid composite frames. I adopted it under D-014 and recorded the caveat. It is now the case that sets the governing axial-force range in the TT, DT, ST and SS, so this applicability question matters.

### Changes
1. **Fork fatigue ±700 N:** added `LC-TBIS-MTB-FORK-FAT-S2` (TBIS §5.5.2, Table 11, 100k cycles; I re-read the source). The design basis now selects it. Its rearward part (about 665 N) is above the 650 N rearward horizontal basis, so I mapped it to tube loads as a new case, DB-FORK-REACTION.
2. **Impact energy:** added `LC-TBIS-MTB-FMASS-S2-E` (92.3 J, applied quasi-statically at the dropout roller, rearward). The design-basis impact energy is now the maximum of the drop energies and the static requirements, so 92.3 J governs over the 360 mm drop (79.4 J). The new screening case DB-IMPACT-ENERGY sits alongside DB-FMASS.
3. **Rear-triangle fatigue:** TBIS Annex H is now its own case, DB-REAR-TRI: 3700 N straight down at the BB, 100k cycles. Supports follow the Annex H text: rear axle pinned (free to rotate about the axle), front axle on a roller. Minimum load assumed 0 N. It is mapped to all tubes and included in the fatigue ranges.
4. **Pedalling rig:** both readings of the rear-axle restraint are run and enveloped, in fatigue and in the overload case: `link` (vertical only) and `pinned` (fixed in x, y, z, free to rotate).
5. **Static pedal overload:** added DB-PEDAL-OVERLOAD, 2500 N on the ISO pedalling rig. The source does not say what its "26°" refers to, so I added an angle record (`LC-EFBE-GRAVITY-PEDAL-MAX-ANGLE`) and run it both as a 26° crank angle and at the ISO 45°. Sub-cases cover left/right, both tilt senses and both rear readings.
6. **Sprint force:** the records now state that it uses the mean + 1 SD of the Gross 2017 torque.
7. **Nits:**
   - ISO cycle-count records lowered to medium confidence.
   - De Lorenzo & Hull pages re-checked against the paper's running headers: p.402 for the >500 N handlebar and >1500 N front-wheel items, p.403 for the 1900/4000 N peaks, p.399 for rider mass.
   - The p.402 handlebar and front-wheel items are **load ranges** from rainflow counting, not peaks. I corrected those records.
8. **Fatigue ranges:** ranges are now formed only within one fatigue cycle, where the left and right pedals alternate under the same tilt sense and rear reading. Alternative fixtures are enveloped, never paired. This left the governing values unchanged.

New tests: rear-triangle lever rule against hand values (1517.1 / 2182.9 N), fork-reaction components (665.7 / 216.3 N), drop energy (79.43 J), energy-method self-consistency, both rear readings, the cycle grouping, and end-to-end checks of the new cases. The comparison script is `runs/R-003/scripts/compare_envelopes.py`.

### Governing tube loads that changed against b86a30a (worst case over all load cases, from the comparison script)

**Peak loads**

| Tube | Quantity | b86a30a | fb7e6e1 | Change | Now set by |
|---|---|---|---|---|---|
| DT | M | 1.433 kN·m | 1.545 kN·m | +7.8 % | DB-IMPACT-ENERGY |
| DT | compression | 4351 N | 4690 N | +7.8 % | DB-IMPACT-ENERGY |
| HT | M | 745.9 N·m | 804.0 N·m | +7.8 % | DB-IMPACT-ENERGY |
| TT | M | 704.7 N·m | 759.6 N·m | +7.8 % | DB-IMPACT-ENERGY |
| ST | M | 408.9 N·m | 440.8 N·m | +7.8 % | DB-IMPACT-ENERGY |
| ST | tension | 2367 N | 2552 N | +7.8 % | DB-IMPACT-ENERGY |
| DT | torque | 120.0 N·m | 276.4 N·m | +130 % | DB-PEDAL-OVERLOAD |
| HT | torque | 82.9 N·m | 195.4 N·m | +136 % | DB-PEDAL-OVERLOAD |
| TT | torque | 65.7 N·m | 126.3 N·m | +92 % | DB-PEDAL-OVERLOAD |
| ST | torque | 53.4 N·m | 102.7 N·m | +92 % | DB-PEDAL-OVERLOAD |
| CS | compression | 3598 N | 4856 N | +35 % | DB-PEDAL-OVERLOAD |
| CS | torque | 25.1 N·m | 44.0 N·m | +75 % | DB-PEDAL-OVERLOAD |
| CS | M | 75.8 N·m | 90.9 N·m | +20 % | DB-PEDAL-OVERLOAD |
| SS | M | 28.7 N·m | 44.6 N·m | +56 % | DB-PEDAL-OVERLOAD |
| SS | torque | 3.5 N·m | 4.5 N·m | +30 % | DB-PEDAL-OVERLOAD |

All other governing peak values are unchanged.

**Fatigue ranges**

| Tube | Quantity | b86a30a | fb7e6e1 | Change | Now set by |
|---|---|---|---|---|---|
| TT | axial | 796 N | 1772 N | +123 % | DB-REAR-TRI |
| ST | axial | 977 N | 1893 N | +94 % | DB-REAR-TRI |
| DT | axial | 1979 N | 2464 N | +25 % | DB-REAR-TRI |
| SS | axial | 979 N | 1162 N | +19 % | DB-REAR-TRI |
| HT | torque | 89.8 N·m | 189.8 N·m | +111 % | DB-PEDAL, pinned rear axle |
| DT | torque | 232.9 N·m | 278.1 N·m | +19 % | DB-PEDAL, pinned rear axle |
| SS | torque | 1.3 N·m | 3.3 N·m | +152 % | DB-PEDAL, pinned rear axle |
| CS | axial | 1819 N | 2025 N | +11 % | DB-PEDAL, pinned rear axle |
| CS | torque | 31.6 N·m | 38.4 N·m | +21 % | DB-PEDAL, pinned rear axle |
| CS | M | 40.9 N·m | 51.3 N·m | +25 % | DB-PEDAL, pinned rear axle |
| ST | M | 248.9 N·m | 274.0 N·m | +10 % | DB-PEDAL, pinned rear axle |

The bending ranges in HT, DT and TT are unchanged (still set by DB-HFAT).

### Notes for the verifier
- The pinned rear-axle reading is what doubles the HT torque in pedalling. I checked that the ranges are unchanged when only alternating-pedal states are paired, so the increase is real and not an artefact of pairing fixtures.
- All values above still rest on the assumed tube sections and should be rerun once the G2 tube designs exist.

### Files changed
- `/home/claude/worktrees/R-003/library/standards/load-cases.yaml`
- `/home/claude/worktrees/R-003/library/standards/README.md`
- `/home/claude/worktrees/R-003/calcs/frame/setups.py`
- `/home/claude/worktrees/R-003/calcs/frame/run_build.py`
- `/home/claude/worktrees/R-003/calcs/frame/tests/test_setups.py`
- `/home/claude/worktrees/R-003/calcs/frame/tests/test_build_inputs.py`
- `/home/claude/worktrees/R-003/builds/gravel-01/requirements/loads-method.md`
- `/home/claude/worktrees/R-003/runs/R-003/scripts/compare_envelopes.py` (new)

---
## CTO check (2026-12-03 09:50 ET)
Re-ran `pytest calcs/frame`: 38 passed. New cases sent for blind re-verification as V-004 before merge.
