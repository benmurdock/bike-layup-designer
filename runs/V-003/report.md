# V-003 Raw report (verbatim, as returned by verifier, model sonnet)

**Overall result: PASS WITH NOTES** (commit 7f6020a on run/V-003-verifier; stage-A numbers were committed earlier as 9e74726 before I opened the author's README/method note).

Report: /home/claude/worktrees/V-003/builds/gravel-01/verification/VER-003.md
Scripts: /home/claude/worktrees/V-003/runs/V-003/scripts/ (vframe.py own 3D frame model, test_vframe.py, run_cases.py, compare.py, rows.py, geomcheck.py, annexH_scale.py, plus *_output files)

## Escalations
1. Design-basis values lower than public values I found, all in TBIS 4210-6 (2026):
   - fork_fatigue is 650 N, but MTB Stage 2 is ±700 N (Table 11). The library does not record this value. The effect on tube loads is nil, because the 2000 N rearward kerb-strike case covers it.
   - fmass is 360 mm, i.e. 79.4 J, but MTB Stage 2 requires 92.3 J static energy absorption (+16 %). This is a different test mode. The library records only the racing value, 56.1 J.
   - Annex H rear-triangle fatigue, 3700 N vertical at the BB for 100 000 cycles, is normative in TBIS. It is recorded in the yaml but is not in the design basis and was never mapped to tube loads. The Annex text refers to a "composite sample", so I could not tell whether it applies to whole frames. A scale check with my model under guessed boundary conditions gives DT N+ 2464 N, ST N− 1893 N and TT N− 1772 N. The claimed fatigue peaks are 1302, 849 and 796 N, so these could be about 2x higher. A decision is needed. If it is adopted, it needs a new load case and run.
2. Pedalling tube loads depend on the rear-axle restraint, which is not confirmed.
   - The author's boundary conditions (rear axle restrained vertically only, as with a ball-jointed vertical link) reproduce the claim.
   - If the rear axle is instead pinned in x, y and z, my values exceed the claimed envelope by up to 2.2x. HT torque is 100 842 vs 45 500 N·mm, and TT bending is 114 480 vs 60 794 N·mm.
   - The vertical-only reading is the more plausible one. The ISO figure is not public. I recommend confirming it or enveloping both readings.
3. Sources I could not confirm: paywalled or unfetched text for ISO 4210-6 §4.4/4.5, ISO 4210-2 pass criteria, the BOSSI page, ISO striker mass 22.5 kg, VFAT offsets (70 mm, h3 250 mm) and c.g. distance 75 mm. The ISO fatigue forces and cycle counts rest on a manufacturer's lab-report page (Mondince) plus TBIS26, not on ISO text. TUHH confirms the MTB values (1200/600, 50 000 cycles).

## Key results
- **Tube loads.** From a model written from scratch, all 120 quantities (HFAT 1250/650, VFAT 1300, saddle 1500, fork-curb 2000, pedalling 1300; 6 tubes × N+, N−, |T|, M) agree with the claimed 13-variant envelopes.
  - The largest relative difference is 0.63 % on values ≥1000.
  - Signs, governing tubes and drivers match, and so do all the support reactions and the 2126.5 N tie-rod tension.
  - I compared against the claimed envelope columns, running the same 13 variants and all sub-cases.
  - The model passes its own tests: cantilever bending, torsion, and rigid-link insensitivity.
  - Because I inferred the same boundary conditions the author used, this confirms the implementation. It does not confirm that reading of the ISO rig (see escalation 2).
- **Geometry.** Trek Checkpoint SL 5 54 cm and Ritchey WCS fork numbers match their sources exactly. Front centre 615.0, trail 65.9, wheelbase 1034.6 and effective top tube 575.4 reproduce.
- **Rider fit.** 173 cm falls within Trek's 54 cm range of 168–174 cm. That range comes from a third-party reproduction of Trek's chart, since the trekbikes.com page did not show the guide. 173 cm is 1 cm from the top of the range and 1 cm from the 56 cm boundary, so the owner or a fitter should confirm.
- **Source data.** The ASTM F2868 and F2614 values (800/600 N, 1200→120 N, 180/360 mm, 50 000 cycles), ISO Table 1 and Table 2, TBIS Tables 3–6, 8 and 11, TUHH, De Lorenzo & Hull, Coleman & Hale, Gross 2017 (232 ± 24 N·m) and Huertas-Leyva all match.
  - The ASTM direction convention (tensile = forward) is not defined in F2868 or F2711. This is harmless, because the basis uses 1250 forward and 650 rearward either way.
  - The sprint pedal force of 1568.3 N reproduces only if mean + 1 SD of the torque is used, which the claimed file does not state.
  - Nits: the ISO cycle-count confidence of "high" rests on one lab page, so I suggest medium. The De Lorenzo yaml page citation is p.403 but I found p.402.
- **Design-basis logic.** Every other selected value is the maximum of its public candidates.
  - EN 17406 is a usage classification, not a load standard.
  - The EFBe 2500 N static pedal overload has no counterpart in the basis. It is context only, but worth a conscious decision.
- **Recommendation review** (after my own numbers were recorded; I read the README and method note only via `git show`).
  - The basis is sound, owner-rule-consistent and clearly explained. It is over-conservative in stated and acceptable ways: MTB loads with the longest cycle counts, BMX sprint torque, then ×1.3.
  - It is under-covered by the three omissions above.
  - The pedalling reserve over what racing-category factory frames see is only 1300/1100 = 1.18 in force, so the pedalling case is not far above what those frames see.
  - Reading the README did not change any of my numbers.

## Not checked
Tube-load envelopes for DB-FMASS, R-SPRINT, R-BAR-CURB, R-FRONT-IMPACT, R-REAR-IMPACT and R-BRAKE (outside the brief's minimum set). The riding-load magnitudes that feed them were checked.
