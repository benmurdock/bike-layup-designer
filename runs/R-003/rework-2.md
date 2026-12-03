# R-003 Rework request 2 — 2026-12-03 ~10:10 ET (sent to loads-analyst, resumed with context)

Source: VER-004 (PASS WITH NOTES), escalations 1–3.
1. EFBe 2500 N overload misdefined: source says 2500 N single-sided static load at a 26° LATERAL angle, crank at 6 o'clock. Redefine DB-PEDAL-OVERLOAD (crank down, single pedal, 26° lateral tilt inward and outward, stated pedal offset, both rear-axle readings, L/R). Remove unsourced crank-angle variants. Correct LC-EFBE notes. Verifier's reading gave up to 2.4× current envelope.
2. Envelope both rear-dropout restraint readings for DB-IMPACT-ENERGY and DB-FMASS (pinned reading gives CS bending ~22 % higher).
3. De Lorenzo & Hull: peaks p.404; 1500/500 N sentences "p.402–403 (unconfirmed; check PDF)"; ratio wording ~2.2× and ~4.7× of ~850 N.
4. Regenerate Appendix A; tests pass; add hand-checkable test for lateral-tilt overload; report changed governing loads vs fb7e6e1.
After rework-2: V-004 re-verifies the redefined cases before merge.
