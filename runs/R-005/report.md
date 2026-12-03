# R-005 Raw report (verbatim, as returned by test-engineer)

**Escalations**
1. **Don't use a heat gun as the heat source.** I couldn't make a heat-gun design reasonably safe for a multi-hour cycle switched by a controller without modifying the tool.
   - The Steinel HL1800E manual says "Do not leave tool unattended while running or cooling down". The Harbor Freight/Bauer manual says the same about leaving it unattended.
   - The air comes out at 100–593 °C, which creates hot spots and is above the rating of the box materials.
   - A controller switching it on and off also stops its cooling fan each time while the element is still hot, hundreds of times in one cycle.
   - The recommended oven uses four 150 W ceramic heat emitters instead, hidden behind a baffle. Full reasoning is in guide section B4.
2. **The post-cure takes about 19 hours, not 4.** The resin datasheet's maximum-Tg cycle (`MAT-LB2-CURE-CYCLE-2`) is 4 h at 40 °C, then 4 h at 60 °C, then 4 h at 80 °C, with gradual ramps between. With 15 °C/h ramps and a controlled cool-down, one cycle is 19.1 h (`OVN-CYCLE-TOTAL`), and someone awake must be in the building throughout. That is a real burden on the owner and the CTO should confirm it. The brief said 80 °C for 4 h but also said to follow the datasheet, so the guide follows the datasheet.
3. **A stuck-on heater would ruin parts in about 11 minutes.** If the relay fails on, a 600 W oven goes from 80 to 90 °C in about 11 min and reaches the insulation's 121 °C limit in about 0.8 h (`OVN-RUNAWAY`). The two independent cut-outs and attendance are therefore required, not optional.
4. **The datasheet prefers in-mold post-cure, which rules out PLA and PETG molds.** It says to post-cure in the mold without demolding where possible. PLA (heat-deflection temperature 53–60 °C) and PETG (69–78 °C) soften below 80 °C. Lug molds must be PC, PC-ABS or annealed PA-CF, or the lugs must come out of the molds at 24 h or later and accept the distortion risk the datasheet warns about.
5. **I placed the control probe in the air, not on the part.** The brief asks for the probe "at the part". Explore Composites says the control thermocouple must always be in the air, because controlling on a lagging part makes the air overshoot. So the control probe is in the air within 25 mm of the parts, and probes taped to the parts are used to time the soaks. Please confirm.

**Summary**
I researched home-built cure ovens (Explore Composites, System Three, Smooth-On, a boat-builders' forum) and the rating of every material in the box. I then designed one oven:
- **Box:** a lidded box 1600 × 950 × 450 mm inside, walls of two layers of 2 in foil-faced polyiso (rated 121 °C).
- **Heat:** a 300 mm heater compartment lined with mineral wool, holding 4 × 150 W ceramic emitters in porcelain sockets. No emitter is visible from where the parts sit.
- **Air:** a 120 mm all-metal fan rated to 90 °C moves the air. Warm air enters under the rack.
- **Control:** a ramp/soak PID controller (Auber SYL-2352P) switching a solid-state relay.
- **Cut-outs:** an Inkbird ITC-308 set to 10 °C above the current step, and a KSD301 120 °C manual-reset switch in the heater compartment. Both are wired in series with the heaters.

The guide also covers fire safety, venting of resin fumes, an empty-oven thermal survey and a full-length rehearsal (TS-1, TS-2) with predictions and pass/fail limits, log templates, a table of mold materials, and a bill of materials. One alternative heater is given (finned strip heaters).

**Files written**
- `builds/gravel-01/tests/post-cure-oven.md`
- `runs/R-005/scripts/oven_heat_balance.py` and `oven_heat_balance_output.txt`
- `runs/R-005/scripts/oven_bom_total.py` and `oven_bom_total_output.txt`
- Commit `3cff44c` on `run/R-005-test-engineer` (not pushed). Both scripts' `--test` checks pass.

**Key results (with IDs)**

| ID | Result |
|---|---|
| `OVN-UA` | Heat-loss coefficient 2.35 / 3.48 / 5.75 W/K (low / nominal / high) with 2 × 50 mm walls. With a single 50 mm layer it is 3.57–8.22 W/K, which is why two layers were adopted. |
| `OVN-POWER-NEED` | 578 W worst case (85 °C inside, 5 °C room, ramping 15 °C/h, high-loss case) |
| `OVN-HEATER-POWER` | 600 W, 5.0 A at 120 V (1.04 × the worst case) |
| `OVN-SOAK-DUTY` | Heaters on 24–59 % of the time at the 80 °C soak (nominal 36 %) |
| `OVN-PLENUM-RISE` | Heater-compartment air 6.1–15.0 K above the work zone at soak; 25.2 K at full power |
| `OVN-COOL` | 1.4–3.5 h to cool from 80 to 40 °C with heaters off |
| `OVN-RUNAWAY` | Stuck-on steady state 274 °C; 80 → 90 °C in 11 min |
| `OVN-CYCLE-TOTAL` | 1145 min (19.08 h) |
| `OVN-BOM-TOTAL` | US$983–1,397. Only two prices are checked (ITC-308 $35.99, IBT-4XS $52.99–59.99); the rest are estimates. |

Survey pass criteria: every work-zone probe within ±5 °C of the step, spread ≤ 8 °C, overshoot ≤ 3 °C. The ITC-308 must cut the heaters when set low, and with the fan unplugged the KSD301 must trip before the heater-compartment air reaches 130 °C.

**Assumptions**
- Ramp rate 15 °C/h; the datasheet only says "gradually".
- Controlled ramp-down at 15 °C/h; the datasheet gives no requirement.
- A soak counts from when the slowest part probe is within 3 °C of the step temperature, with 15 min allowed per soak.
- Wait 24 h before post-curing (the longer of the two demould figures, per D-014).
- Heat-model inputs (insulation conductivity, thermal bridges, air leakage, contents' heat capacity, fan flow) are assumed ranges, listed in the script.
- For in-mold post-cure, the mold material's heat-deflection temperature must be at least 105 °C (85 °C plus 20 °C margin).
- Mold dimensions may change by no more than 0.2 mm in the rehearsal.
- After an interruption, restart the interrupted step.
- No wood inside the box, and no foam pads at supports (engineering judgement).

**Open questions** (guide section B12)
- **OQ-1, OQ-2:** ask Easy Composites for the ramp rate, cool-down rate and what to do after an interrupted cycle.
- **OQ-3:** what tube mandrels are made of during post-cure; plastic ones may soften.
- **OQ-4:** the temperature rating of the porcelain lampholder (the Leviton page doesn't give one).
- **OQ-5:** mold tolerance after post-cure.
- **OQ-6:** frame alignment tolerances for the before/after check.
- The oven must not be used to shrink heat-shrink tape above 85 °C (links to Q-12).

**Proposed glossary terms:** "post-cure", "ramp/soak", "plenum", "HDT (heat-deflection temperature)".

**Confidence and what the verifier should check first**
- Confidence is medium on the safety architecture and the material ratings, which are sourced. Confidence is low–medium on the heat-model numbers, since many inputs are assumed; TS-1 measures them.
- Check first:
  1. The datasheet cycle and in-mold wording quoted in B1.
  2. The cut-out settings and wiring order in A4 and B5, especially that the ITC-308 heating outlet behaves as a high limit. I set its parameters from general knowledge of the ITC-308, not from its manual.
  3. The runaway numbers and the 120 °C KSD301 choice against the 25 K full-power heater-compartment rise.
  4. The fan's 90 °C rating against 85–90 °C work-zone air; the margin is thin.
  5. The mold-material table against the Polymaker source.
- An electrician should check the wiring before first power-up. This is not a safety authority; a human expert should review it at G1.

---
## CTO check (2026-12-03 ~11:00 ET)
Both scripts' `--test` checks pass. Not merged: awaiting owner decision on cost/time and a safety review (fire/electrical) before the guide is released.
