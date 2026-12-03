# R-003 Rework-2 raw report (verbatim, as returned by loads-analyst)

## R-003 rework-2: done

All four rework items are fixed, committed as **`64006ca`** on `run/R-003-loads-analyst` (on top of `fb7e6e1`). Same author and trailers (Run: R-003, Gate: G1); not pushed. All 42 tests pass (37 before), and Appendix A in `loads-method.md` is regenerated.

### Changes
1. **EFBe 2500 N overload redefined.** I re-read the Pole text and the verifier is right: "A single-sided static load of 2500N at a lateral angle of 26degrees is applied to a dummy crank arm placed on the 6 o'clock position". The case DB-PEDAL-OVERLOAD now uses:
   - one pedal, crank straight down, force tilted 26° sideways, inward and outward
   - left and right pedal, both rear-axle readings: 8 sub-cases in all
   - the old 26°/45° crank-angle variants removed
   - the ISO rig's crank length (175 mm) and pedal offset (150 mm from the centreline), because the source gives neither
   - no drive torque: with the crank vertical, the tie rod carries nothing

   I added a crank-position record (`LC-EFBE-GRAVITY-PEDAL-MAX-CRANK`, 90° below horizontal) and corrected the notes on `LC-EFBE-GRAVITY-PEDAL-MAX` and `-MAX-ANGLE`.
2. **Impact rig.** DB-FMASS and DB-IMPACT-ENERGY are now run with both rear-dropout readings, clamped and pinned with a front roller, and the larger result is reported.
3. **De Lorenzo & Hull.**
   - **Page numbers:** my fetch places the 1900/4000 N sentence just after the p.403 running header, while VER-004 reads p.404. I did not record p.404 outright. Both pages are recorded as unconfirmed: "p.403–404 (unconfirmed; check PDF)" for the peaks and "p.402–403 (unconfirmed; check PDF)" for the 1500 N and 500 N items.
   - **Ratios:** the abstract says "approaching 3 and 5 times". Against the paper's 850 N normalising load the peaks are 2.24× and 4.71×, computed by `runs/R-003/scripts/delorenzo_ratios.py`. The 850 N is now its own record (`LC-RIDE-OFFROAD-WEIGHT-NORM`).
4. **New tests:** `test_overload_lateral_tilt_6oclock_hand_values` checks the lateral-tilt overload against hand values:
   - lateral force 1095.93 N, vertical force −2246.99 N
   - moment about X at the BB = −145 261 N·mm
   - no tie-rod force

   Other new tests: the inward tilt reverses the lateral force, both impact readings store the right energy and react correctly, and an end-to-end check of the new sub-case sets.

### Governing tube loads that changed against fb7e6e1
Worst case over all load cases, from `runs/R-003/scripts/compare_envelopes.py`.

| Tube | Quantity | fb7e6e1 | 64006ca | Change | Now set by |
|---|---|---|---|---|---|
| CS | bending | 90.9 N·m | 110.0 N·m | +21 % | DB-PEDAL-OVERLOAD |
| CS | tension | 1130 N | 1605 N | +42 % | DB-PEDAL-OVERLOAD |
| CS | compression | 4856 N | 3598 N | −26 % | R-SPRINT (was overload) |
| CS | torque | 44.0 N·m | 57.7 N·m | +31 % | DB-PEDAL-OVERLOAD |
| DT | bending | 1.545 kN·m | 1.581 kN·m | +2.3 % | DB-IMPACT-ENERGY, pinned |
| DT | compression | 4690 N | 5015 N | +6.9 % | DB-IMPACT-ENERGY |
| DT | torque | 276.4 N·m | 394.4 N·m | +43 % | DB-PEDAL-OVERLOAD |
| HT | bending | 804.0 N·m | 833.3 N·m | +3.6 % | DB-IMPACT-ENERGY |
| HT | torque | 195.4 N·m | 255.9 N·m | +31 % | DB-PEDAL-OVERLOAD |
| SS | bending | 44.6 N·m | 56.7 N·m | +27 % | DB-PEDAL-OVERLOAD |
| SS | tension | 109 N | 456 N | ×4.2 | DB-PEDAL-OVERLOAD |
| SS | torque | 4.5 N·m | 5.3 N·m | +17 % | DB-PEDAL-OVERLOAD |
| ST | torque | 102.7 N·m | 163.2 N·m | +59 % | DB-PEDAL-OVERLOAD |
| TT | bending | 759.6 N·m | 764.4 N·m | +0.6 % | DB-IMPACT-ENERGY |
| TT | tension | 314 N | 464 N | +48 % | DB-IMPACT-ENERGY |
| TT | torque | 126.3 N·m | 230.9 N·m | +83 % | DB-PEDAL-OVERLOAD |

- **Governing fatigue ranges:** unchanged.
- **Chainstay compression went down** because the old overload definition pushed the chainstays together through a large tie-rod force. With the crank vertical there is no drive torque, so the sprint case now governs CS compression.

### Comparison with the verifier's numbers
- **Agree:**
  - Overload DT bending is 2.13× the fb7e6e1 overload value (1.039 against 0.488 kN·m), matching their ~2.1×. It still does not govern DT bending, which stays with the impact case.
  - Overload CS tension is 2.44× (1605 against 658 N), matching their ~2.4×.
- **Small difference:** CS bending under the pinned impact reading is +24.3 % in my run against their "~22 %". Worth a look at the next verification.

### Files changed
- `library/standards/load-cases.yaml`, `library/standards/README.md`, `calcs/frame/setups.py`, `calcs/frame/run_build.py`, `calcs/frame/tests/test_setups.py`, `calcs/frame/tests/test_build_inputs.py`, `builds/gravel-01/requirements/loads-method.md`, `runs/R-003/scripts/compare_envelopes.py`, `runs/R-003/scripts/delorenzo_ratios.py` (new)

---
## CTO check (2026-12-03 10:20 ET)
Re-ran `pytest calcs/frame`: 42 passed. Sent to V-004 for re-verification of the redefined cases before merge.
