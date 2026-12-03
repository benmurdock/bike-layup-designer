# R-002 Raw report (verbatim, as returned by benchmark-researcher)

## Escalations
1. **Sources disagree on titanium stiffness (affects safety-relevant targets).** For Ti-3Al-2.5V, Young's modulus is 115 GPa in Reynolds' comparison table (`MAT-TI3AL25V-E-REYNOLDS`). The two alloy producers give 95–105 GPa (TIMET, `MAT-TI3AL25V-E-TIMET`) and 100 GPa for cold-worked tube (Alleima, `MAT-TI3AL25V-E-ALLEIMA-CWSR`). Steel modulus is 207 GPa from Reynolds (`MAT-REYNOLDS-STEEL-E`) against 190 GPa from a reference database for 4130 (`MAT-STEEL-4130-E-LIT`). I recorded all of them. I recommend 100 GPa for describing real Ti tubes. For setting steel targets, 207 GPa is the conservative choice because it gives the higher stiffness target. The chief-engineer should decide both.
2. **The same tube has different dimensions in different sources:**
   - **Columbus XCr Gravel set seat tube (XCRS13650):** the retailer lists it as 31.7 × 635 mm, but the code ends in 650 and the Columbus table row with the same walls is 650 mm long.
   - **Columbus Hyperion (Ti) stays:** the 2024 Ti catalogue PDF gives 24 mm OD chainstays at 450 mm and 16/19 mm OD stays with 0.9 mm walls. The Columbus website gives 500 mm and 0.75 mm. The PDF text came out garbled, so I used only the website values.
3. **Gravel-specific data exists but is incomplete.** Complete gravel tubesets do exist (Columbus XCr Gravel, Life Gravel kit, three Zona gravel sets). However, the retailer listings give no butt lengths, and the Zona sets mostly give no wall thicknesses. No maker or supplier publishes a numeric rider-weight rating.

## Summary
I wrote four YAML files and a README under `library/benchmarks/`, each with sources and a retrieval date of 2026-12-02. Following addendum 1, metal tubes sold to framebuilders are treated as the primary benchmark.
- **Primary set:** the Columbus manufacturer tube table gives OD, walls, butt and taper lengths, and tube length for the Life/Spirit, XCR and Zona steels and Hyperion titanium. On every row the butt and taper lengths add up to the tube length, which confirms how I read the columns. To that I added the gravel tubesets as sold to framebuilders, and the Rene Herse × Kaisei all-road sets with the seller's rider guidance.
- **Secondary data:** 11 Rock West carbon tubes with layups, and frame stiffness datasets, each tied to a test-method record.
- **Not computed:** I did not calculate EI, GJ or EA.
- **Addendum source:** the addendum came to me as a coordinator message. I did not read `runs/R-002/brief-addendum-1.md` because it is on main, outside my working copy.
- **Rider-specific values kept out of the library:** I left the 75 kg / 173 cm rider details out of the library, per the generality rule. Supplier guidance is recorded only as their general statements.

## Files written
- `/home/claude/worktrees/R-002/library/benchmarks/metal-tubesets.yaml`
- `/home/claude/worktrees/R-002/library/benchmarks/metal-grades.yaml`
- `/home/claude/worktrees/R-002/library/benchmarks/carbon-tubes.yaml`
- `/home/claude/worktrees/R-002/library/benchmarks/frame-stiffness.yaml`
- `/home/claude/worktrees/R-002/library/benchmarks/README.md`

Commit: **b062026** on `run/R-002-benchmark-researcher`. Not pushed.

## Key results (with IDs)
- **Gravel tubesets sold to framebuilders:**
  - `BM-SET-COL-XCR-GRAVEL`: down tube 38 × 670, 0.65/0.45/0.65, which matches `BM-COL-TX380D670C133`.
  - `BM-SET-COL-LIFE-GRAVEL`: down tube matches `BM-COL-TL380D670C177`.
  - `BM-SET-COL-ZONA-GRAVEL-CX`, `-650B-GRAVEL` and `-ADVENTURE`: wall data is sparse.
- **Columbus tube rows:** 58 round or oval rows, as `BM-COL-TL*` (Life), `BM-COL-TX*` (XCR), `BM-COL-TZ*` (Zona) and `BM-COL-TY*` (Hyperion Ti).
- **Rider guidance (qualitative only):**
  - `BM-SET-KAISEI-RH-SUPERLIGHT`: "most flexible"; heavier or stronger riders may need stiffer tubes. The article's author (181 cm, 70 kg) rides this set.
  - `-MULE`: for riders who find Superlight too flexible.
  - `-OVERSIZE`: "tall, heavy and/or very strong riders".
- **Grades:** strength values are `MAT-COLUMBUS-{ZONA,CROMOR,OMNICROM,XCR}-*` and `MAT-REYNOLDS-*`. The titanium set is `MAT-TI3AL25V-*`: cold-worked minimums UTS 860 / yield 725 MPa, G 43–45 GPa, ν 0.30, endurance limit about 0.5 × UTS. Fatigue values are literature values with low confidence.
- **Carbon validation cases:**
  - Plain-angle layups: `BM-RWC-45265`, `-45242`, `-45277`, `-45274`, `-45276`, `-45203`, `-45234`, `-45231-DL`.
  - Glass scrim plus hoop plies: `-46679`.
  - Twill outer ply: `-45246`.
  - Dimensions and Rock West CLT values only, layup missing: `-45245`.
- **Frame stiffness (TOUR data, reported second-hand by CyclingAbout):**
  - `BM-FS-TOUR-AGG-BY-MATERIAL`: steering stiffness averages are steel 88 and Ti 86 N/mm. Bottom bracket averages are 53 N/mm for both steel and Ti.
  - `BM-FS-TOUR-GRAVEL-STIFF-2025`: one steel gravel bike, VSF GX-500, at 9.5 N/mm lateral and 74 N/mm bottom bracket.
- **Frame deflection, older protocol:** `BM-FS-RINARD-1995` has 62 steel, Ti, carbon and aluminium frames tested by one method (211.3 N load).
- **Method definitions:** `METHOD-TOUR-2024`, `-2018`, `-AGG-CA`, `METHOD-RINARD-1995`, `METHOD-CN-SILVERSTONE-2026`.

## Assumptions
- **Rock West units:** I assumed weights are in lb, which is consistent with the paired linear density in lb/ft. I assumed the CLT values are in psi, because the pages show no units.
- **Rock West CLT values:** recorded as `datasheet` with low confidence. They are the maker's own calculations, not test results.
- **Tube matches:** linking set tubes to Columbus table rows by OD, length and wall is my inference, and the notes say so.
- **Kaisei Superlight down tube wall:** I applied the general "main tubes 0.7-0.4-0.7" statement to the down tube. This is flagged as an inference.
- **Old-protocol TOUR unit:** I read CyclingAbout's "N per degree" as probably TOUR's older Nm/° unit. It is not confirmed.
- **Unit conversions:** I did these (in→mm, lb→g, psi→MPa, °F→°C) with a throwaway script in `/tmp`, which is not committed. The factors are stated in the file headers.

## Open questions
1. CLAUDE.md requires calculations to be done by code in the run folder, but the brief limits what I may write. Where should conversion scripts be committed?
2. Density has no internal unit in the glossary. I used g/mm³ and propose adding it.
3. Should someone ask Reynolds (toptubes@reynoldstechnology.biz) and Rene Herse/Kaisei directly for tube drawings? That would fill the biggest gaps in the primary benchmark.
4. The Seven Cycles rider-weight chart and the per-bike tables for TOUR's titanium gravel test exist only as images. Could someone transcribe them by hand?

## Confidence and what the verifier should check first
- **Columbus tables:** high confidence. This is a clean manufacturer HTML table and the arithmetic cross-checks.
- **Rock West layups:** medium confidence. Three near-identical 38–44 mm tubes (45265, 45277, 45242) show three different ±45 orderings. The pages were read through a summarising fetch tool, so re-read the layup tabs directly.
- **Rock West 45274:** the page shows identical Ey and Gxy, which may be a page error.
- **What to check first:**
  1. The Columbus XCr, Life and Zona rows against https://www.columbus1919.com/pages/tube-specifications.
  2. The Rock West layup tabs listed above.
  3. The titanium and steel modulus conflicts in `metal-grades.yaml`.
  4. That no two frame-stiffness datasets with different method IDs are compared downstream.
