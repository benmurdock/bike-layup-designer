# Decision Log

Newest first. Each entry: ID · date · decision · decided by · why · alternatives considered · status.

---

### D-008 · 2026-12-02 · Stiffness targets from frame builders' metal tubes; test standard chosen by the team
- **Decided by:** Owner
- **What:** Per-tube stiffness targets (EI, GJ, EA) will be anchored to metal tubes sold by frame builders' suppliers, in the selections recommended for this rider and use. The owner delegates the choice of load standard to the team; the loads analyst proposes it in plain language and the owner approves at G1.
- **Why:** Proven tubes give a ride-quality and stiffness reference with a long safety record.
- **CTO note:** Load cases are still required for strength, fatigue, buckling and joint checks, because a carbon tube that matches a steel tube's stiffness can still fail differently.
- **Status:** Active.

### D-007 · 2026-12-02 · No bikepacking or luggage loads
- **Decided by:** Owner
- **Status:** Active.

### D-006 · 2026-12-02 · Geometry: any published endurance gravel geometry for a 173 cm rider
- **Decided by:** Owner
- **What:** Rider 5 ft 8 in (173 cm). The loads analyst selects and cites a published endurance gravel frame in the appropriate size (~54 cm / M) as the working geometry.
- **Status:** Active.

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
