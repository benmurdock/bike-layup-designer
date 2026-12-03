# V-004 Raw report (verbatim, as returned by verifier, model sonnet)

**Overall result: PASS WITH NOTES.** The numbers reproduce, but one load case is defined wrongly in the library, and that is escalated below. Commit `ecf1504` on `run/V-004-verifier`.

**Summary**
I re-derived the new cases with my own 3D frame model. It is the V-003 model with the geometry path changed. Its 4 tests pass.

Tube loads reproduce the claim within about 1 % for DB-REAR-TRI, DB-PEDAL (peaks and ranges), DB-PEDAL-OVERLOAD (as the author defined it) and DB-FORK-REACTION. DB-IMPACT-ENERGY is within 3 % under one reading of the rig, and 22 % off under the other (Escalation 2). Governing tubes and signs agree.

I did not open the author's code, method note, branches or `runs/R-003/`.

**Files written**
- `/home/claude/worktrees/V-004/builds/gravel-01/verification/VER-004.md`
- Scripts and outputs in `/home/claude/worktrees/V-004/runs/V-004/scripts/`: `vframe.py`, `test_vframe.py`, `run_v004.py`, `run_ranges.py`, `run_impact_fork.py`, `run_impact_axleline.py`, `run_impact_clamped.py`, `run_overload_lateral.py`, `compare_v004.py`, and the `*_output.txt` files.

**Key results**
- **Sources:**
  - The TBIS26 values match: fork Stage 2 ±700 N at 100 000 cycles (mountain), 92.3 J quasi-static at 15 mm/min, and Annex H 3700 N down at BB for 100 000 cycles with the stated boundary conditions.
  - TBIS applies the fork force "perpendicular to the fork steerer tube". The claimed DB-FORK-REACTION matches that exactly. Purely horizontal 700 N would be 5.3 % higher.
  - The Pole blog confirms 2500 N, 1300 N at 100 000 cycles and 45° cranks.
- **DB-REAR-TRI:** exact match. DT 2464 N and ST 1893 N are the governing axial loads.
- **DB-PEDAL:** peaks within 1.2 %. Ranges within 0.7 % for N, T and M.
- **DB-PEDAL-OVERLOAD (author's reading):** within 1.2 % on every tube, with the same governing sub-cases and the same tie-rod tensions (5198 and 4090 N).
- **DB-FORK-REACTION:** exact match.
- **DB-IMPACT-ENERGY:**
  - Reading 1, rear dropouts clamped with the front axle free in X and Z: every tube is within 3 %. The claim has no vertical rear reaction, which fits this reading.
  - Reading 2, rear pinned with a front roller: the claim is not reproduced on the stays. CS bending is **+22 %** above the claim, DT axial is +4 %, and SS and CS torque are lower.
  - The force direction (horizontal versus along the axle line) makes no difference.
- **Fatigue-range pairing:** PASS. I formed ranges only within one cycle: {0, L, R} under one fixture and tilt sense, and {fwd, rwd} for fully reversed loads. My values match the claimed ranges. Mixing fixtures gives identical numbers on this frame, so the numbers alone cannot show how the author paired them. They are consistent with correct pairing.
- **Annex H applicability:** unresolved, and the TBIS text contradicts itself. H.1 item 1 says "applicable to all frames including folding mechanisms". Item 3 says "The sample should be a suspension frame". The ISO 4210-6:2023 preview contents list no rear-triangle test at the BB, but the full text is paywalled. The yaml's "UNCERTAIN" label is accurate. I did not challenge D-018. Adopted or not, it is a real driver: DT, ST and TT axial loads are about 1.9 times the other fatigue peaks.
- **De Lorenzo & Hull:**
  - 1900 N and 4000 N are peaks and are on p.404. The yaml says p.403.
  - The 500 N handlebar value is a rainflow load range, which is correct. The paper does not say whether 1500 N is a range or a peak, and the yaml's hedge is right.
  - My fetch puts the 1500 N and 500 N sentences on p.403. V-003 read p.402 and the yaml was corrected to p.402. I cannot settle this from the fetch tool; someone needs to look at the PDF.

**Assumptions**
- Impact rig: both rear-dropout restraint readings were run. The ISO figure is not public.
- Lateral overload reading (my own): crank straight down, pedal 150 mm off centre, 26° lateral tilt in or out, single pedal, both rear-axle readings.

**Open questions**
- Does TBIS apply Annex H to rigid frames in practice? I found no public statement.
- The lateral direction (in or out) and the pedal offset for the EFBe case are not stated in the source.

**Confidence**
- High on the numerics. They agree to 0.0–1.2 % wherever the rig reading is shared.
- Medium on the EFBe and impact findings, because those depend on readings of non-public rig details.
- The Pole blog sentence was confirmed by two separate fetches, but both go through a summarising tool.

**Escalations**
1. **EFBe 2500 N overload is misdefined.**
   - The cited source reads: "A single-sided static load of 2500N at a **lateral angle of 26degrees** is applied to a dummy crank arm placed on the **6 o'clock position**".
   - The yaml says the 26° is "not defined in the public text" and models it as a crank angle below horizontal.
   - Under the source's wording, my tube loads exceed the claimed overload envelope on all six tubes by more than the 10 % limit:

     | Tube | Quantity | Ratio, mine to claimed |
     |---|---|---|
     | DT | bending | 2.1x |
     | TT | torque | 1.8x |
     | ST | torque | 1.6x |
     | CS | tension | 2.4x |
     | DT | torque | 1.4x |
     | HT | torque | 1.3x |
     | HT | bending | 1.2x |

   - Recommendation: the author redefines the case (6 o'clock crank, 26° lateral tilt, single pedal, both rear readings) and reruns it. I then re-verify.
   - The notes on `LC-EFBE-GRAVITY-PEDAL-MAX` and `-ANGLE` need correcting.
2. **Falling-mass rear-dropout restraint.** If the rear dropouts can rotate, the claimed CS bending is 22 % low. Suggest enveloping both readings.
3. **Library nits:** the De Lorenzo page citations, and the "three and five times rider weight" wording. The paper's own roughly 850 N rider and equipment weight gives 2.2x and 4.7x.
