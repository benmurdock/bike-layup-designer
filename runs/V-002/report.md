# V-002 Raw report (verbatim, as returned by verifier, model sonnet)

**Overall result: PASS WITH NOTES** (commit ac7327a on run/V-002-verifier)

**Escalations**
1. **Design temperature (brief trigger met).** I recommend 70 C for ply strength checks on any frame that can be parked in sun or a car. The author's 60 C is not conservative. Evidence:
   - BIKE magazin: a parked car's interior reaches about 70 C, and black dashboards and seats often exceed 90 C.
   - ASU study: dashboard averaged about 69 C after one hour in the sun.
   - I could not find any measured temperature of a black carbon frame.
   The resin cannot support 70 C with the CMH-17 margin (wet Tg minus 28 C), even with its best TDS post-cure:

   | Post-cure | Wet Tg | Operating limit | Retention at 70 C |
   |---|---|---|---|
   | +24 h at 40 C | 57 C | 29 C | 0 |
   | +8 h at 60 C | 75 C | 47 C | 0.27 |
   | +4 h at 80 C | 83.7 C | 55.7 C | 0.42 |

   The owner and CTO need to decide between a higher-Tg resin, a storage and colour rule, or testing at temperature. The 40 C post-cure and room-temperature-only cure must stay barred.
2. **Non-conservative inputs for the CTO to decide on.**
   - Moisture of 1.5 % of resin is unsupported. 2 to 3 % is common for amine epoxies, which would lower wet Tg.
   - The high Vf of 0.45 is above Gurit's hand lay-up range of 30 to 40 %. It is not used in design.
   - Wet-layup Vf and void content are unverified. I found no published data for shrink tape over room-temperature wet epoxy. Coupon measurement is needed before G2.
3. **No claimed value exceeds my estimate by more than tolerance.** The nominal UD Xt is about 10 % above the one wet-layup measurement the author cites (Abdurohman et al. 2026, Vf 0.38), but that is within the measurement scatter and is not a design value.

**Summary**
- **LB2 datasheet:** every datasheet value I checked matches the TDS PDF and the product page. That covers mix ratio, viscosity, density, working times, cure cycles, all properties in the three post-cure columns, and Tg onset of 69, 90 and 100 C. Not re-read: the 15 to 30 C ambient range and the TDS full-cure row.
- **Fabric records:** the Easy Composites 200 gsm twill and TotalBoat UD pages match the records.
  - TotalBoat's 9.4 oz has no area unit on the page, so `datasheet` is too strong. I suggest `literature` or lower confidence.
  - The TotalBoat 12K vs 3K contradiction is real.
- **Hot/wet model:** I recomputed wet Tg, operating limit and retention for all three post-cures. They match exactly: 57.0, 75.0 and 83.7 C wet Tg. Gaps in source confirmation:
  - The NASA TM-83320 retention form and the 28 C margin are confirmed.
  - The Tgw polynomial coefficients could not be read from the fetched text, so they are unconfirmed.
- **Ply estimates:** all 96 values I compared match within tolerance. The maximum difference is 1.74 %, and nearly all are under 0.6 %.
  - The comparison covered E1, E2, G12, XT, XC, YT, YC and S12 for twill and UD, room-temperature-dry and hot/wet, low, nominal and high.
  - Not recomputed: ν12, the strain values, the shrink-pressure records and the anchor records.
- **Independence caveat:** where the yaml did not state a formula, I inferred it by trial against the claimed numbers. So this shows the claims are reproducible from the stated inputs by standard models, not that the model choice was blind-tested.
- **Halpin-Tsai vs Chamis:** the author's Halpin-Tsai E2 and G12 are lower than Chamis, by about 9 % and 20 %, so the choice is conservative.
- **Forged-carbon file:** the HexMC-i data match the Hexcel datasheet. Density 1.55 and Tg 120 C were not visible in the fetched extract. Nothing else in that file was checked.
- **METHOD.md:** I did not open it, and no post-check release was used.

**Files written**
- `/home/claude/worktrees/V-002/library/verification/VER-002.md`
- `/home/claude/worktrees/V-002/runs/V-002/scripts/ver_ply.py`
- `/home/claude/worktrees/V-002/runs/V-002/scripts/ver_compare.py`
- `/home/claude/worktrees/V-002/runs/V-002/scripts/ver_compare_output.txt`
- `/home/claude/worktrees/V-002/runs/V-002/scripts/ver_ply_output.txt`

**Assumptions**
- I read "Ends: 5 cm" and "Picks: 5 cm" as 5 per cm.
- I used Tg in degF in the Chamis wet-Tg formula, matching the NASA worked example. Using degC would raise wet Tg by about 2.5 C and PC60 retention at 60 C from 0.474 to 0.511.

**Open questions**
- Who decides the design temperature, and whether to change resin or add a storage and colour rule.
- I could not find any measured temperature of a black carbon frame in sun.

**Confidence and what to check first**
- High confidence on transcription and arithmetic.
- Low confidence on the physical inputs: Vf, voids, moisture, crimp factors and the matrix strength model factor. These are judgement values that I cannot confirm by recomputation.
- A human expert should check the design temperature and the hot/wet retention at 60 to 70 C, since that is extrapolation with no LB2 test data.
- Not independently confirmed, though cited by the author: the Abdurohman et al. tables, the Toray T300 datasheet, the Autodesk constituent table, the R&G shrink-tape page and ASTM D4803.
- Two environment notices mid-run claimed the primary working directory had changed. I ignored them and stayed in the V-002 worktree.

---
## CTO note (2026-12-02 22:40 ET)
Independence was weaker than intended for the ply estimates: the verifier reproduced formulas by fitting to the claimed numbers where the YAML did not state them. Treat this as a reproducibility check, not a blind model check. Physical inputs (Vf, voids, moisture) remain unverified and must be measured on owner-made coupons/trial tube before G2. Design-temperature escalation goes to the owner as decision Q-10/Q-11.
