# Decision Log

Newest first. Each entry: ID · date · decision · decided by · why · alternatives considered · status.

---

### D-029 · 2026-12-04 · Collapsible metric graphs
- **Decided by:** Owner — hide/reveal each graph while still seeing the metric.
- **What:** each metric collapses to a one-line row (name, value, hot-day value, ratio to band middle); Show all / Hide all; preference remembered per browser. Build: R-011 rework-3.
- **Status:** Done — published 2026-12-04 (version 1796418102-c345).

### D-028 · 2026-12-04 · Frame summary view
- **Decided by:** Owner — a button after TT…SS to pick saved tube layups, set a length for each, and total the weight.
- **What (CTO detail):** one row per tube with saved-design selector, length (default typical), count (CS/SS ×2); per-tube and total weight; steel band-middle and road/MTB median weights for the same lengths; tubes-only disclaimer; summary saved in the db. Build: R-011 rework-2.
- **Status:** Done — published 2026-12-04 (version 1796417036-93ae).

### D-027 · 2026-12-04 · Clickable source links on benchmark marks
- **Decided by:** Owner — wants to click from a benchmark's note to its source to investigate personally.
- **What:** bundle gets `links [{label, url}]` per benchmark (R-010 rework-4); page pins the detail note on click/tap and shows the links (R-011).
- **Status:** Done — published 2026-12-04 (version 1796415535-170d); 63/63 benchmarks have links.

### D-026 · 2026-12-04 · Butted steel benchmarks are compared at their thinnest (centre) wall
- **Decided by:** Owner — "We should be comparing against the thinner wall."
- **Check:** all 63 bundle benchmarks verified against their source records (incl. `ref:` rows): 38 are butted; 0 use a wall thicker than the thinnest listed (CTO script, 2026-12-04).
- **Note:** butts put extra material at the joints, where bending is highest; carbon end reinforcement (local plies) is a possible future feature.
- **Status:** Active (already implemented by contract v1.0+).

### D-025 · 2026-12-04 · Benchmark rules and method v1.2 (from R-009 / R-011 escalations)
- **Decided by:** CTO (applying D-014 and D-023)
- **What:** (1) Road–MTB band from **current** tubes only; historical (1990s) tubes shown faded, outside the band; band middle = mean of road and MTB medians. (2) Missing steel yield: σy = 0.95 × UTS when UTS is known (harder target), flagged as estimated; otherwise no strength marks. (3) Torsional buckling added to the carbon torque capacity (long-cylinder, knock-down 0.67). (4) Seatstay road/MTB overlap accepted (same Columbus tubes sold with different bends). (5) Rock West stiffness depends on stacking order, so their published values are not pure membrane values — they remain a loose sanity check only, not a validation target.
- **Addendum 2026-12-04:** Rene Herse × Kaisei tubes are treated as `gravel` (allroad/randonneur is not a maker road label; VER-008 first pass), so they do not set the road band.
- **Addendum 2 (2026-12-04):** Kaisei count is 6. Oval steel stays are included via the verified ellipse section (EI/My about the stiffer axis — harder target; lateral EI shown for reference) so chainstays get a band. Short tubes (head tube): long-cylinder torsional buckling is conservative; accepted.
- **Addendum 3 (2026-12-04, from VER-008):** `era: current` means *modern design practice* (listed by a maker or supplier in the last ~10 years, e.g. BFD 2018–19 catalogue, Ceeway listings), not proven in stock today; 1990s tubes are `historical`. Ceeway and BFD rows stay in the band on that basis, flagged `availabilityUnconfirmed`. BM-SRM-BFD-CM4716-1000 is tagged MTB only (road listing not confirmed). The generic 4130 yield/UTS pairing stays low-confidence and is flagged in the UI.
- **Status:** Active.

### D-024 · 2026-12-03 · Comparison method v1.1 (from R-010 escalations)
- **Decided by:** CTO
- **What:** (E1) condition default stays Room per D-020/D-023, but the UI always shows the hot-day result too; (E2) buckling uses the worst of low/nominal/high cases; (E3) add a visible damage knock-down input, default 1.0 (none), with a note — owner may set it; (E4) stiffness summed ply by ply (thick walls); (E5) schemas, tie rule and labels fixed by reference to docs/compare-engine.md; (E6) D-016 moduli get a library record.
- **Why:** keeps the owner's simple defaults while never hiding the safety-relevant effects; E2/E4 are accuracy fixes that only make results more realistic.
- **Status:** Active.

### D-023 · 2026-12-03 · Product spec: a web page comparing carbon tube designs with steel road and MTB tubes
- **Decided by:** Owner — "A web page is good. I pick a tube, a diameter and layup schedule and see how it compares against benchmarks of metal tubes from frame builder sites. Forget ISO standards… save multiple designs for each tube… If heat treating is important, make a note and a toggle. I don't care about lugs… We're targeting steel benchmarks. Show road tubes and mountain tubes so I can target something in the middle. Use the other carbon tubes to validate the internal composite strength model, but I don't need to see those in the tool."
- **What:** Method contract `docs/comparison-method.md`: stiffness (EI, GJ, EA), weight, and strength capacities (bending, torsion, compression; first-ply failure and local buckling, ÷ a visible design factor) of the carbon tube vs yield capacities of steel road and MTB benchmark tubes. Post-cure and room/hot are toggles. Saved designs per tube in the page's database. Python reference (R-010) and independent JavaScript engine (R-011) checked against each other by test vectors.
- **Supersedes:** standards-based load cases as the tool's basis (R-003 library kept as reference only); R-007 per-tube requirements (archived unmerged, branch `run/R-007-chief-engineer`) and the requirement-check parts of R-008. D-020's scenario inputs are reduced to the post-cure and room/hot toggles.
- **CTO note:** this also fixes the calibration problem found in R-007/R-008 (standards impact cases would have yielded the proven steel tubes 2–3×).
- **Status:** Active.

### D-022 · 2026-12-03 · Ovens are out of scope; focus on the tube evaluator
- **Decided by:** Owner — "Ovens are outside the scope. We are supposed to be focused on identifying a carbon layup... Cancel any work related to ovens."
- **What:** All oven work stops. R-005 (oven guide) is archived unmerged on branch `run/R-005-test-engineer`; D-021 is withdrawn. Post-cure remains an analysis input (D-020). Priority is the core tool: evaluate candidate layups and tube diameters against requirements and benchmarks (R-008 onward).
- **CTO note:** process lesson — check new work against the core product before commissioning it.
- **Status:** Active.

### D-021 · 2026-12-03 · Cheap oven: engineering acceptances
- **Decided by:** CTO
- **What:** (1) Accept two identical Inkbird ITC-308 controllers as main control and limit, because a third, different technology (KSD301 120 °C manual-reset thermal cut-out in the heater compartment) and a pre-run cross-check against an independent thermometer cover a common-mode controller fault. (2) Accept natural (uncontrolled) cool-down after the 80 °C soak; the LB2 TDS gives no cool-down requirement — revisit if the trial tube or rehearsal shows warping or print-through. (3) Room ≥ 15 °C is an operating rule. (4) One box for tubes and frame. (5) Default lug-mold practice: demold after ≥ 24 h and post-cure without molds; in-mold only with fully post-cured high-temperature printer resin after a rehearsal check.
- **Status:** Withdrawn by D-022 (ovens out of scope).

### D-020 · 2026-12-03 · Heat is an analysis input, not a blocker
- **Decided by:** Owner — "we're making an analysis tool; include that as part of the analysis; put in a post-cure toggle".
- **What:** Post-cure schedule, resin, finish, ambient, sun exposure and moisture become user-selectable scenario inputs (`docs/tool-requirements.md`). Requirements and designs report margins per scenario; the owner chooses the scenario for each build. Heat no longer blocks G1.
- **Default scenario for gravel-01 G1/G2 work:** LB2, 80 °C post-cure, light opaque finish, nominal moisture; the conservative scenario (design moisture, 40 °C ambient) is reported alongside so the effect is visible.
- **Supersedes:** the open status of D-017 (R-004 results are kept as model inputs).
- **Status:** Active.

### D-019 · 2026-12-03 · Oven: cut cost; molds: resin-printed
- **Decided by:** Owner
- **What:** Owner asked for a cheaper DIY oven rather than the ~$1,000–1,400 design (R-005). Lug molds will be made on a resin (SLA/MSLA) printer.
- **CTO note:** Cost-cutting is held until the resin decision (R-004/R-006), because a higher-Tg resin may need a hotter post-cure than the polyiso box (rated 121 °C) allows. Mold resin must have a heat-deflection temperature well above the post-cure temperature, or lugs are demolded first; to be specified with the resin choice.
- **Update 2026-12-03 (D-020):** LB2 stays the default resin; oven cost-cut resumed for an 80 °C post-cure.
- **Status:** Active.

### D-018 · 2026-12-02 · Load basis additions from VER-003
- **Decided by:** CTO, applying owner rule D-014
- **What:** Add to the design basis: TBIS MTB fork fatigue ±700 N; TBIS MTB static energy absorption 92.3 J; TBIS Annex H rear-triangle fatigue 3700 N / 100 000 cycles (possibly ~2× current rear-triangle fatigue loads); EFBe 2500 N static pedal overload. Pedalling case enveloped over both plausible rear-axle restraints (up to 2.2× on some tubes).
- **Why:** Each is a public, more demanding value or reading; D-014 says take it.
- **Status:** Active; implemented in R-003 rework-1.

### D-017 · 2026-12-02 · Design temperature — OPEN, owner decision required
- **Raised by:** R-001 escalation 1; VER-002 escalation 1
- **Facts:** Parked-car interiors reach ~70 °C (black surfaces > 90 °C). With LB2's best datasheet post-cure (4 h at 80 °C), estimated wet Tg ≈ 84 °C, operating limit (wet Tg − 28 °C) ≈ 56 °C, and estimated matrix-property retention at 70 °C ≈ 0.42. Room-temperature-only and 40 °C post-cures are barred outright.
- **Options:** (a) switch to a laminating epoxy with a higher Tg; (b) keep LB2 with a mandatory 80 °C post-cure plus storage/colour rules and a 56 °C design temperature; (c) keep LB2 and design/test at 70 °C with heavy knockdowns.
- **Also open:** resin moisture uptake 1.5 % assumed; 2–3 % is common and would lower wet Tg further.
- **Owner input 2026-12-02 22:50:** won't ride the bike while it's hot from a car; asked whether heat damage is permanent. CTO proposal: split into a riding design temperature and an unloaded survival temperature, with the 80 °C post-cure mandatory. Owner unsure whether 80 °C post-cure is possible yet; car-rack use not yet answered.
- **Owner input 2026-12-03 09:47:** can post-cure (will build an oven); bike will never be carried on a roof or hitch rack.
- **Direction (CTO):** keep LB2; 80 °C / 4 h post-cure mandatory; heat requirement split into a riding design temperature (full strength with margin) and an unloaded survival temperature (no permanent damage). Values to be set from R-004; oven designed in R-005.
- **R-004 result (2026-12-03):** riding design temperature 60 °C (light opaque finish, ambient ≤ 40 °C); unloaded survival 70 °C. LB2 after 80 °C post-cure: operating limit 35–45 °C (design/nominal moisture) — below both. Escalated; higher-Tg resin options commissioned (R-006); verification V-005.
- **Status:** Superseded by D-020.

### D-016 · 2026-12-02 · Metal moduli for stiffness targets
- **Decided by:** CTO, applying the owner's rule D-014 to verification VER-001 escalations 1–2
- **What:** For setting stiffness targets from metal benchmark tubes:
  - **CrMo / carbon steel:** E = 210 GPa, G = 81 GPa (upper end of the verifier's sourced range; above Reynolds' 207).
  - **Ti-3Al-2.5V cold-worked tube:** E = 115 GPa (Reynolds; the highest published value, kept because of D-014 even though alloy producers give 95–107 GPa), G = 45 GPa (producers' upper value). E and G are carried separately, not derived from ν.
  - Real-tube descriptions use E 205 / G 80 (steel) and E 100 / G 44 (Ti), labelled as such.
  - Stainless steel grades are not yet characterised; they are not used for targets until they are.
- **Why:** Higher modulus → higher stiffness target → harder for the carbon tube to pass, per D-014.
- **Open:** VER-001 recommends confirming these from MMPDS or the ASM Handbook. Added to the G1 human-expert review list.
- **Status:** Active.

### D-015 · 2026-12-02 · Fork steerer: straight 1-1/8"
- **Decided by:** Owner. No other fork specifics needed; typical published values for that fork type are used, cited. Answers Q-02b.
- **Status:** Active.

### D-014 · 2026-12-02 · When in doubt, pick the harder-to-reach target
- **Decided by:** Owner
- **What:** Where sources or options disagree, use the value that makes the design harder to pass: higher stiffness targets (e.g. steel E = 207 GPa rather than 190 GPa; Ti E = 115 GPa if a titanium tube is used as a benchmark), higher loads, more severe test categories, lower material properties.
- **Why:** The owner is not concerned about tubes being somewhat stiffer or heavier than necessary; a ~15 % increase is acceptable.
- **CTO caveat (to be checked at G2/G3, not a reason to deviate now):** a much stiffer tube draws more load into the joints and creates a bigger stiffness step at the lug edge. The joints specialist must design lugs for the tubes actually chosen, not for the benchmark.
- **Resolves:** R-002 escalation 1 (modulus conflict) for target-setting purposes.
- **Status:** Active.

### D-013 · 2026-12-02 · Verifier and safety reviewer run on Sonnet
- **Decided by:** CTO
- **Why:** The planned model (Fable) requires usage credits not available on this account; V-001's first attempt failed before doing any work. Sonnet still differs from the specialists' model (Opus), preserving some independence.
- **Alternative:** Enable usage credits and switch back to Fable for gate-critical verifications — owner's call.
- **Status:** Active.

### D-012 · 2026-12-02 · Dial indicator will be purchased
- **Decided by:** Owner. Enables accurate weight-plate stiffness tests (G4).
- **Status:** Active.

### D-011 · 2026-12-02 · Joint process: LB2 tack bond, forged-carbon lugs in 3D-printed molds
- **Decided by:** Owner
- **What:** Coped tubes are tacked with LB2 laminating epoxy, then over-molded with forged carbon in 3D-printed molds.
- **CTO notes for G3 (not decided):** (1) the tack bond only locates the tubes; the lug must carry the load (consistent with skill `bonded-joint-and-lug-design`). (2) The mold plastic must stay rigid at LB2 cure/post-cure and exotherm temperatures — joints specialist to check. (3) Laminating epoxy is less tough than structural adhesives; acceptable as a tack bond if no strength is credited to it.
- **Status:** Active.

### D-010 · 2026-12-02 · Purchased components: carbon fork, steel T47 BB shell
- **Decided by:** Owner
- **What:** Commercial carbon fork (model to confirm). Steel T47 BB shell, over-wrapped with fiberglass then carbon. The fiberglass layer isolates the steel from the carbon, which also guards against galvanic corrosion. Tire and drivetrain specifics are not needed; clearances follow the reference geometry.
- **Status:** Active.

### D-009 · 2026-12-02 · Tube process: mandrel wet layup with heat-shrink tape compaction
- **Decided by:** Owner
- **Consequence:** Material estimates (R-001) use shrink-tape wet layup as nominal. Shrink-tape heat vs. LB2 cure behaviour to be checked in R-001.
- **Status:** Active.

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
