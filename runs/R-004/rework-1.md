# R-004 Rework request 1 — 2026-12-03 ~11:55 ET (sent to materials-researcher, resumed with context)

Source: VER-005 (PASS WITH NOTES). Context: D-020 (heat is a scenario input).
1. Record inner-wall heat-exchange treatment (h_in) as an explicit `assumed` input record; make it a parameter of `solar_heating.tube_temperature`.
2. Add sensitivity records: light/black parked crown at h_in = 3 and adiabatic.
3. Riding design temperature as scenario values: 60 °C model value; 65 °C conservative scenario. Reword HEAT.md as scenario outputs, not project go/no-go.
4. Tests passing; add a test for the h_in parameter.
