# R-003 Rework request 1 — 2026-12-02 ~22:55 ET (sent to loads-analyst, resumed with context)

Source: VER-003 (PASS WITH NOTES). Applying owner rule D-014 (decision D-018):
1. Add TBIS MTB Stage 2 fork fatigue ±700 N (Table 11); design basis selects it.
2. Add TBIS MTB Stage 2 static energy absorption 92.3 J as a record and an extra impact-screening case; design basis uses the more demanding.
3. Adopt TBIS Annex H rear-triangle fatigue (3700 N vertical at BB, 100 000 cycles) as a design-basis case; define/document boundary conditions; map to tube loads; include in fatigue ranges; record applicability uncertainty.
4. Pedalling: envelope both rear-axle restraint readings (vertical-only link; pinned x, y, z).
5. Add EFBe 2500 N static pedal overload as a static design case, mapped to tube loads.
6. State that sprint pedal force uses mean + 1 SD of Gross 2017 torque.
7. Nits: ISO cycle-count confidence → medium; verify De Lorenzo & Hull page (p.402).
8. Regenerate Appendix A; keep tests passing; add tests for new cases (one hand-checkable).
Report the governing tube loads that changed versus b86a30a.
