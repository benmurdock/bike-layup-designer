# Brief R-005 — Low-cost post-cure oven for tubes and a whole frame

- **Role:** test-engineer
- **Gate:** G1 (process enabler)
- **Working copy:** `/home/claude/worktrees/R-005`, branch `run/R-005-test-engineer`
- **Commit trailers:** `Agent-Role: test-engineer`, `Run: R-005`, `Gate: G1`

## Context
- The owner must post-cure LB2 parts at **80 °C for 4 hours** (see `library/materials/lb2-resin.yaml` for the TDS cure/post-cure schedule, including any ramp or pre-cure requirements — follow the TDS). Tubes (up to ~700 mm long) are post-cured before assembly; the **assembled frame with lugs** (roughly 1100 × 750 × 200 mm envelope, no fork or wheels) must also be post-cured.
- The owner has no oven and asked for a cheap home-built one, **perhaps using a heat gun**. He has general DIY ability.
- Lug molds are 3D printed; molds must either withstand the post-cure or be removed first.

## Tasks
1. **Research** DIY composite post-cure ovens (hobby composites forums, supplier guides such as Easy Composites, Fibreglast, ACP; maker projects): box construction, insulation, heat sources (heat gun, ceramic/space heater, incandescent/halogen lamps, hot-plate/element), controllers, air circulation, typical costs.
2. **Design** one recommended oven (and at most one alternative) that:
   - fits the whole frame and also tubes; holds **80 °C ± 5 °C at the part** for 4+ hours, with controlled ramp up/down per the TDS;
   - uses insulation and materials rated well above the maximum temperature they will see (state the rating and source for each — e.g. some foam boards soften below 80 °C and must not be used);
   - keeps heat-source electronics outside the hot zone where possible, or uses components rated for it;
   - uses a separate temperature controller (e.g. PID or thermostat controller) with a probe **at the part**, plus an independent over-temperature cutoff;
   - avoids hot spots: no heat source blowing directly onto parts; baffle/diffuser and circulation fan; parts supported so nothing sags or touches hot surfaces;
   - addresses **fire safety** explicitly: heat-gun duty cycle and thermal protection, electrical load and wiring, combustibles, smoke alarm, extinguisher, attendance rules, venting of resin fumes.
3. **Validation procedure:** an empty-oven thermal survey with multiple probes (where in the box, how long, acceptance criteria), and how to log a real post-cure.
4. **Lug molds:** list common 3D printing materials with heat-deflection/softening temperatures (sourced) and recommend either a mold material that survives 80 °C or a demold-before-post-cure procedure (citing the TDS demould time).
5. **Bill of materials** with approximate prices and example parts.

## Required outputs
- `builds/gravel-01/tests/post-cure-oven.md` — plain-language build guide first (what to buy, how to build, how to run it safely), then engineering detail and sources.
- `library/standards/process-postcure-oven.yaml` is **not** required; keep everything in the build guide. Commit any calculation (e.g. heat-loss / heater sizing) as a script in `runs/R-005/scripts/` and cite its results.

## Escalate
- If no design using a heat gun can be made reasonably safe for multi-hour operation, say so plainly and recommend the alternative.
