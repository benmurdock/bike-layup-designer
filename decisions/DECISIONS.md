# Decision Log

Newest first. Each entry: ID · date · decision · decided by · why · alternatives considered · status.

---

### D-005 · 2026-12-02 · Repository is the single source of truth
- **Decided by:** Owner (with CTO)
- **Why:** Auditability. Agents hand off through files; shared documents are views; run logs record every brief and report.
- **Alternatives:** Shared documents as source of truth (rejected: no line-by-line history); chat relay (rejected: not auditable).
- **Status:** Active.

### D-004 · 2026-12-02 · Tool must be reusable across frames
- **Decided by:** Owner
- **Why:** Future frames will have different geometries, riders and use cases.
- **Consequence:** `library/` and `calcs/` are frame-agnostic; build-specific inputs live in `builds/<build-id>/`.
- **Status:** Active.

### D-003 · 2026-12-02 · Primary strength check is a design strain limit; Tsai-Wu secondary
- **Decided by:** CTO (proposed, awaiting owner approval at G1)
- **Why:** A strain limit is a simple, conservative way to cover fatigue, hidden impact damage and wet-layup scatter, and is common composite practice. The actual limit value will be set at G1 from research.
- **Alternatives:** Tsai-Wu only; Hashin/Puck (more detailed, but needs property data we will not have for these materials).
- **Status:** Proposed.

### D-002 · 2026-12-02 · Safety first: conservative end of every uncertain range; joints presumed weakest
- **Decided by:** Owner
- **Status:** Active.

### D-001 · 2026-12-02 · First build: gravel-01
- **Decided by:** Owner
- **What:** Gravel bike, 165 lb (74.8 kg) rider; coped and bonded tubes over-molded with forged-carbon lugs; LB2 bio epoxy, Easy Composites 200 g 2x2 twill 3k, TotalBoat 9.4 oz UD. Testing with weight plates (no lab equipment).
- **Status:** Active.
