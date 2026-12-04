# Build Diary

Plain-language status, newest first. One short entry per session or step. Times are US Eastern.
For details: decisions in `decisions/DECISIONS.md`, agent work in `runs/`, questions in `builds/gravel-01/open-questions.md`.

**Right now:** Tube Layup Designer v1.2 is live: road–MTB bands on every scale, twisting-buckle check, realistic 4-ply starting example. Nothing running. Biggest open question: your real ply thickness/fiber content (a test panel would settle it).

---

**2026-12-04 · 16:02** — Graphs on the tube view now collapse to one line each (name, value, hot-day value, ratio to steel) so you can focus on a few metrics; Show all / Hide all; your choice is remembered.

**2026-12-04 · 15:45** — Frame summary is live: a "Frame" button after SS lets you pick one saved design per tube, set lengths and counts, and see total tube weight next to a typical steel tubeset for the same lengths. Your selections are saved.

**2026-12-04 · 15:25** — Your request is live: click or tap any steel tube mark to pin its note; it now lists source links (maker spec pages, catalogues, the road/MTB label page, yield source) that open in a new tab. All 63 steel tubes have at least one link.

**2026-12-04 · 16:20** — Page republished with road–MTB bands for all six tubes; its calculator matches the Python one on 10,177 checks. Sobering result: with the pessimistic material numbers, a top tube needs ~50 mm diameter and ~5 mm wall (~500 g) to match steel strength; with typical numbers, ~41 mm and 2.6 mm (~230 g, steel-like weight). Which one is true depends on your actual fiber content — a test panel would tell us.

**2026-12-04 · 16:05** — Steel tube list verified and merged; oval steel chainstays now included (I spot-checked one independently — exact match), so every tube type has a road–MTB target band. Thin spots, shown on the page: the head-tube and chainstay-strength bands each rest on a single modern MTB tube.

**2026-12-04 · 15:10** — Overnight a usage limit stopped the data update halfway and the steel-list check before it read any source; both restarted. You asked why the example top tube wall is 3.14 mm: six plies, four of them the heavy 9.4 oz UD, at the pessimistic 30% fiber content. A 4-ply twill/UD/UD/twill tube is about 1.5–1.9 mm and roughly matches steel top-tube stiffness, but at the pessimistic settings has about half the steel's bending strength. Measuring your real ply thickness on a test panel would settle which is right.

**2026-12-04 · 00:20** — Steel benchmark list is in: 64 tubes from Columbus, Reynolds, Dedacciai, Tange, Kaisei, Velospec and framebuilder shops, each tagged road or MTB from the maker's own label. Some modern MTB tubes are scarce, so 1990s tubes fill gaps — they'll show faded and won't set the target band. Where a maker gives no yield strength, we assume a high one (harder target). Next page update adds the road–MTB band and a twisting-buckle check.

**2026-12-03 · 23:10** — First version of the tool is published: pick a tube, set mandrel size and plies, see stiffness, weight and strength against steel tubes, with room vs hot-day pointers and saved designs per tube. Its calculator matches the separately written Python one on all 7,432 test values. I caught one bug before publishing (designs would have saved only to your browser). Not yet: road vs MTB labels on the steel tubes (data still coming), and a twisting-buckle check.

**2026-12-03 · 23:00** — The reference calculator and the page's data file are done (232 tests pass). It found four refinements, now adopted for both calculators: the hot-day result is always shown next to the room-temperature one, buckling uses the worst material case, stiffness is computed ply by ply (more accurate for thick walls), and there's an optional impact-damage knockdown you can set. The steel road/MTB list is still being collected.

**2026-12-03 · 22:15** — You set the product spec: a web page where you pick a tube, a diameter and plies, and compare against steel road and MTB tubes from framebuilder suppliers; save several designs per tube; post-cure toggle; no standards, no lugs. That also fixes the calibration problem. Now building: steel road/MTB benchmark data, a Python reference calculator, and the web page with its own independently written calculator — the two calculators must agree to 0.1% before you see it.

**2026-12-03 · 21:55** — The core calculator exists: describe a tube as a mandrel size plus a ply list and it reports wall, diameter, weight, stiffness vs the steel benchmark, and pass/fail margins for every load — whole frame in a third of a second. Running an example layup showed the real issue: our strength requirements are wrongly calibrated. Proven steel tubes would be stressed 2–3× past yield by our impact cases, because the standards' impact tests allow permanent bending and we treated them as must-not-yield loads. Proposed fix: judge carbon tubes against what the proven steel tube can carry. Your call.

**2026-12-03 · 21:15** — Course correction from you: ovens are out of scope; back to the core product. Oven work archived. Honest status: we have verified inputs (materials, benchmarks, loads, heat) and draft per-tube requirements, but not yet the calculator that evaluates a layup and diameter — that's now being built. Draft requirements show the loads we chose are tough: even the benchmark steel tubes would yield under some of them, and with today's pessimistic material guesses no reasonable carbon tube passes the hot scenarios. The tool will let you see and adjust those assumptions.

**2026-12-03 · 13:20** — Cheaper oven design: $700–900 (was $1,000–1,400), one insulation layer, two plug-in temperature controllers plus a heat-fuse that must be reset by hand. Trade-off: about 16 hours per post-cure with someone home, 15 manual setpoint changes, and the room must be at least 15 °C. Lug molds: print in a high-temperature resin (e.g. Siraya Sculpt) or take lugs out of the molds before post-cure. Alternative resins added to the library.

**2026-12-03 · 12:25** — Started the per-tube requirements (stiffness targets from a framebuilder steel gravel set, design loads, proposed safety factors). Three alternative resins added to the library as tool options; best home-oven option (LY 5052 at 100 °C) is ~12 °C more heat-tolerant than LB2. Being checked.

**2026-12-03 · 12:05** — Heat model checked and merged as part of the tool: you can now set post-cure, paint, climate and moisture and see the effect. All 85 tests pass. Waiting on the cheaper oven design and the alternative-resin entries, then the per-tube requirements.

**2026-12-03 · 11:35** — Your call: heat isn't a blocker — it's an input. The tool will let you pick post-cure, resin, paint, climate and moisture, and show the margins for each choice. Default for this bike: LB2 with the 80 °C post-cure and light paint, with the tougher case shown alongside. Oven cost-cutting is back on.

**2026-12-03 · 11:25** — Biggest finding yet: LB2 likely isn't heat-tolerant enough for a bike that sits in summer sun. Even with light paint and the 80 °C post-cure, a parked frame gets hotter than LB2 can safely handle once it has absorbed normal humidity — and a hot car could damage it permanently. This holds even with typical (not worst-case) assumptions. The team is now comparing higher-temperature laminating resins and what oven each needs; oven cost-cutting waits for that choice.

**2026-12-03 · 11:00** — Oven design is back. A heat gun isn't safe for hours of unattended switching, so it uses ceramic heat bulbs behind a baffle, a programmable controller and two independent safety cut-outs. Catch: LB2's full-strength post-cure is a stepped 40/60/80 °C cycle, about 19 hours with someone home, and the parts list estimates $1,000–1,400. Also, PLA/PETG lug molds can't go in the oven. Asking you which way to go before refining it.

**2026-12-03 · 10:35** — Corrected load tests passed their re-check (within 1%) and are merged. The project now has verified materials, benchmarks and loads, plus 92 passing tests. Biggest effect: twisting loads on the main tubes went up 30–80%, so expect more ±45° plies. Still waiting on the temperature numbers and the oven design before writing per-tube requirements.

**2026-12-03 · 10:10** — The second blind check earned its keep: one new load test (a 2500 N pedal overload) had been set up from a misread description. Set up the way the source actually says, some tube loads are up to 2.4× higher. Sent back for correction and re-check. Everything else matched within about 1%.

**2026-12-03 · 09:55** — You'll post-cure (and need an oven) and the bike never goes on a car rack. So we keep LB2, make the 80 °C post-cure mandatory, and size the tubes for riding temperature rather than hot-car temperature. Overnight the four tougher load tests went in: pedal-overload twist on the down tube more than doubled, and the rear-triangle test doubled fatigue push-pull in the top and seat tubes. Started: oven design, temperature numbers, and a blind check of the new loads.

**2026-12-02 · 22:55** — Loads passed their blind check: a separately written frame model matched all 120 checked numbers to within 1%. The checker found four tougher tests we hadn't included and a test setup we'd read the easy way; per your rule they're all going in, which may roughly double some rear-triangle loads. On heat: you asked if heat damage is permanent — mostly no if the frame isn't loaded while hot, so we'll likely size for riding temperature and just require it to survive a hot car unloaded, with the 80 °C post-cure mandatory.

**2026-12-02 · 22:40** — Materials data passed its blind check and is merged. But the checker made the heat problem worse: a car interior hits ~70 °C, and even with its best post-cure LB2 keeps under half its strength at that temperature and has no safety margin. You need to choose: a higher-temperature resin, LB2 with strict heat rules, or testing at temperature. Also: the fiber content of shrink-tape layup is still a guess until you make a test panel.

**2026-12-02 · 22:30** — Loads research is back. Gravel has no test category of its own, and real gravel riding hits harder than road-bike tests, so following your harder-target rule the team proposes designing to mountain-bike strength, tested for longer. Working geometry: a 54 cm Trek Checkpoint with a straight-steerer carbon fork. A tested frame model now turns those loads into forces in each tube. Blind check running.

**2026-12-02 · 22:20** — First verified data is in the main project: the benchmark tube library, after the researcher fixed every issue the blind checker found. I double-checked that the fixes changed no numbers.

**2026-12-02 · 22:15** — Materials research is back, and it found the first real safety issue: LB2 resin softens at fairly low temperatures, and how hot you post-cure it decides how hot the bike can safely get. A black frame in summer sun or a parked car can get close. We also learned the twill is a budget grade with wider quality scatter, the TotalBoat UD's fiber type is unknown, and nobody publishes data on shrink tape over wet LB2 — so a trial tube is worth making. Estimates are deliberately pessimistic and now going to a blind check.

**2026-12-02 · 22:05** — The blind check of the benchmark data passed with notes: every Columbus tube, Rock West carbon tube and frame-test number matched its source. It found labeling slips and a formatting bug, now being fixed by the researcher. Following your harder-target rule, stiffness targets will use steel at 210 GPa and titanium at 115 GPa.

**2026-12-02 · 21:55** — New rule from you: when sources disagree, aim for the harder target (stiffer, stronger, higher loads). That settles the steel/titanium stiffness disagreement. Fork has a straight 1-1/8" steerer. Verifier switched to a different AI model after a billing hiccup.

**2026-12-02 · 21:45** — Benchmark research is back: a detailed Columbus tube table (steel and titanium), Columbus gravel tubesets, Rene Herse × Kaisei all-road sets with "who should ride these" guidance, 11 Rock West carbon tubes with published layups, and magazine frame-stiffness data. Sources disagree on how stiff titanium and steel are; that's being settled. A blind checker is now verifying it all against the original sources.

**2026-12-02 · 21:35** — You described the build process: tubes wound on a mandrel and squeezed with heat-shrink tape; bought carbon fork; steel T47 BB shell wrapped in fiberglass then carbon; LB2 tack-glue then forged-carbon lugs in 3D-printed molds; a dial indicator for testing. The materials specialist is now checking that shrink-tape heat and LB2 resin play well together.

**2026-12-02 · 21:30** — GitHub is connected and the repo is pushed. You answered: 5'8" rider, any endurance gravel geometry, no bikepacking, and benchmark against frame builders' metal tubes. I passed those to the specialists mid-run. The team will pick the test standard and explain it in plain words for you to approve.

**2026-12-02 · 21:20** — Kicked off Phase 1. Three specialists are researching in parallel: what your resin and fabrics are really made of (and what a wet layup of them should be able to do), proven metal and carbon tubes to compare against, and the forces a gravel frame has to survive. Each result gets a blind check before we use it.

**2026-12-02 · 21:15** — Set up the project. Wrote the ground rules every agent follows, a shared vocabulary, ten role descriptions, six how-to skills (drafts), and a folder layout that keeps reusable data separate from this bike so the tool works for future frames. Logged the first five decisions.

**2026-12-02 · 20:48** — Locked the first build: gravel bike, 165 lb rider, coped and glued tubes with forged-carbon lugs, LB2 resin, 200 g twill, 9.4 oz UD. Testing will use weight plates — no lab gear.

**2026-12-02 · 20:38** — Decided the goal is "safe to ride," not "better than metal." Matching a proven steel tube's stiffness is a guide; safety comes from strength, fatigue, impact and especially the joints.

**2026-12-02 · 20:25** — Started the project: a tool to design carbon tube layups, built by a team of AI specialists who check each other, with you approving each stage.
