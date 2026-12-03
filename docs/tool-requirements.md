# Designer tool — requirements captured so far

Owner-facing analysis tool built on `calcs/` (software-architect, later phase). Items are added as the owner states them.

## Environment and process scenario (D-020)
Heat is an analysis input, not a fixed project assumption. The designer can set and compare:
- **Post-cure schedule** — toggle/select: none (room temperature only), 40 °C, 60 °C, 80 °C (LB2 TDS columns), or another resin's schedule.
- **Resin system** — selectable from library records (LB2 default; others as added).
- **Finish** — black / clear over carbon, light opaque (absorptance input).
- **Design ambient** (°C) and **sun exposure** (parked in sun / riding).
- **Moisture condition** — dry, nominal, conservative.

For each scenario the tool reports: estimated wet Tg, operating limit, frame temperature, property retention, and the resulting margins for every tube requirement — clearly marking where a scenario falls outside the material's operating limit. It does not refuse a scenario; it shows the consequence.

## Resin library (R-006)
- Each resin is a selectable library system with its own post-cure schedules and Tg per schedule (LB2 default; LY 5052, PRO-SET HTP-182/286, EL160 recorded — EL160 flagged non-structural).
- Open: moisture uptake and the operating-limit margin (28 °C) should become per-resin inputs with defaults, since only LB2-analogue moisture data exist.

## Other
- Every result shows its governing load case and the provenance status of its inputs (from `software-architect` role).
- A new frame is created from data (rider, use case, geometry, materials), with no code changes (D-004).
