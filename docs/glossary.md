# Glossary and Conventions

Shared vocabulary for every agent and every document. Add terms by proposing them in a run report; the Chief Engineer owns this file.

## Units (internal)

| Quantity | Unit | Notes |
|---|---|---|
| Force | N | 1 lbf = 4.448 N |
| Length | mm | 1 in = 25.4 mm |
| Stress, modulus | MPa (= N/mm²) | 1 GPa = 1000 MPa; 1 ksi = 6.895 MPa |
| Moment, torque | N·mm | 1 N·m = 1000 N·mm |
| Bending stiffness EI, torsional stiffness GJ | N·mm² | |
| Axial stiffness EA | N | |
| Strain | µε (microstrain) | 1000 µε = 0.1 % |
| Mass | g | 1 lb = 453.6 g |
| Areal weight | g/m² (gsm) | 1 oz/yd² = 33.9 g/m² |
| Density | g/mm³ | 1 g/cm³ = 0.001 g/mm³ (added after R-002) |
| Acceleration | m/s² | Exception to mm-based units, for readability (added after R-003) |
| Temperature | °C | |

## Axes and angles

- **Tube axes:** x = along the tube, θ = around the circumference (hoop), r = through the wall (radial).
- **Ply axes:** 1 = fiber direction, 2 = across the fibers in the ply plane, 3 = through the ply thickness.
- **Ply angle:** angle between fiber direction and tube axis. 0° runs along the tube; 90° runs around it (hoop).
- **Frame axes (for loads):** X forward, Y to the rider's left, Z up; origin at the bottom bracket centre unless a build says otherwise.

## Layup notation

- `[0/±45/90]` — plies listed **from the inside surface outward** unless stated otherwise.
- `±45` — a +45 ply and a −45 ply. Subscript n repeats a ply: `0₂` = two 0° plies.
- `s` — symmetric: the listed sequence is mirrored about the mid-plane.
- `(0/90)f` — one woven fabric ply (e.g. twill) with warp at 0° and weft at 90°. `(±45)f` — fabric rotated 45°.
- **Balanced** — every +θ ply has a matching −θ ply. **Symmetric** — the layup mirrors about the mid-plane.

## Materials terms

- **UD** — unidirectional: nearly all fibers in one direction.
- **Twill (2x2)** — woven fabric where each tow passes over two and under two; drapes well; fibers are slightly wavy (crimp), which lowers stiffness and compressive strength versus UD.
- **3k** — 3000 filaments per tow.
- **Vf** — fiber volume fraction (fiber volume ÷ laminate volume). Wet layup typically gives lower Vf than prepreg; this is a major driver of properties.
- **Void content** — volume fraction of trapped air; lowers strength, especially compression and interlaminar shear.
- **Forged carbon** — chopped carbon fiber in resin, molded under pressure. Roughly in-plane isotropic but with much lower and more variable properties than continuous-fiber laminate.
- **Tg** — glass transition temperature of the resin; above it, stiffness and strength drop sharply.
- **Cured ply thickness (t_ply)** — thickness of one ply after cure; depends on areal weight and Vf.
- **Post-cure** — heating a laminate after its room-temperature cure to raise Tg and finish the cure (e.g. LB2 PC80 = +4 h at 80 °C). Written PC<temperature>. (added R-007)
- **Ramp / soak** — post-cure oven schedule terms: *ramp* = the controlled rate of temperature rise or fall (°C/h); *soak* = the hold at the set temperature. (added R-007)
- **Wet Tg** — Tg of the resin after it has absorbed moisture; lower than the dry Tg. Estimated here with the Chamis formula (library/materials/METHOD.md §5). (added R-007)
- **MOL (material operating limit)** — wet Tg − 28 °C; the highest temperature at which matrix-dependent properties are used without elevated-temperature test data (CompositesWorld; METHOD.md §5). (added R-007)
- **HDT (heat-deflection temperature)** — the temperature at which a plastic deflects a set amount under a set load (ISO 75 / ASTM D648); used for mold resins, not laminates. (added R-007)
- **Property case** — `low` / `nominal` / `high` set of ply properties computed together from stacked inputs (low = every unfavourable input at once). Never mix cases. (added R-007)

## Analysis terms

- **CLT** — classical laminate theory: computes laminate stiffness from ply properties and layup.
- **ABD matrix** — CLT output. **A**: in-plane (stretch and shear) stiffness. **B**: stretch–bend coupling (zero for symmetric layups). **D**: bending stiffness of a flat plate.
- **Ex, Gxθ (effective)** — the wall's effective axial modulus and shear modulus, derived from A. Used with tube geometry for EI, GJ, EA.
- **EI** — bending stiffness of a tube (modulus × second moment of area). Governs deflection under bending.
- **GJ** — torsional stiffness (shear modulus × polar moment of area). Governs twist.
- **EA** — axial stiffness. Governs stretch/shortening.
- **Local (shell) buckling** — the tube wall wrinkles or crimps under compression or bending before the material fails. A risk for large-diameter thin-walled tubes.
- **Ovalization / crushing** — the round section flattens under a local or radial load (clamps, impacts, Brazier effect in bending).
- **Failure criteria:** *max strain*, *max stress*, *Tsai-Wu*, *Hashin*, *Puck* — rules that predict ply failure from stresses or strains. This project's primary check is a **design strain limit**, with Tsai-Wu as a secondary check, unless a decision changes this.
- **Design strain limit** — the maximum strain allowed at design load, chosen low enough to cover fatigue, impact damage and material scatter.
- **Load case (LC)** — a defined set of forces and their points of application on the frame, from a standard or derived. IDs like `LC-PEDAL-01`.
- **Design load** — the load the structure must carry with margin. **Proof load** — load applied in a test to show adequacy without causing damage.
- **Margin of safety (MS)** — (allowable ÷ (applied × factor of safety)) − 1. MS ≥ 0 passes.
- **Reserve factor (RF)** — allowable ÷ applied. **Failure index (FI)** — applied ÷ allowable (FI < 1 passes). State which one you use.
- **Factor of safety (FoS)** — multiplier on design load; project values are set in `decisions/DECISIONS.md`.
- **Knockdown factor** — multiplier < 1 applied to a property or capacity to account for effects such as moisture, temperature, defects or buckling imperfections.
- **Kink-band compression** — fibre compressive failure by local fibre rotation (microbuckling) into a band; strength ≈ matrix shear strength ÷ (shear yield strain + initial fibre misalignment) (Budiansky). Very sensitive to matrix softening by heat and moisture. (added R-007)
- **Brazier effect** — ovalisation of a thin-walled tube under bending, which lowers its bending stiffness and leads to collapse at a limit moment. (added R-007)
- **BVID** — barely visible impact damage: internal delamination from an impact that leaves little surface mark; the main reason composite compression allowables are knocked down. (added R-007)
- **Damage knockdown (KDAM)**, **fatigue fraction (KFAT)** — project factors (build requirement records `REQ-<build>-KDAM`, `-KFAT`) applied to ply failure strains to set the design strain limit. (added R-007)
- **Ultimate (`_ult`) / fatigue (`_fat`) strain limit** — the design strain limit applied to strains at FoS × static or impact load / at the peak of a fatigue cycle. (added R-007)
- **Compliance-equivalent stiffness** — the uniform EI (GJ, EA) that stores the same strain energy as a butted or tapered tube for a stated moment shape along it: 1/K_eq = ∫m²/K dx ÷ ∫m² dx (`calcs/sections/tube.py`). Used to turn a butted benchmark tube into one target number. (added R-007)
- **Stiffness floor** — the smallest section stiffness allowed anywhere along a tube (the benchmark's thinnest section). (added R-007)
- **Impact screening** — a quasi-static estimate of impact-test tube loads from an energy balance; screens designs, does not replace the physical test. (added R-007)
- **Loads-method case** — a mapping of load-case records onto the frame model, named `DB-*` (design-basis standard tests) or `R-*` (measured riding loads) in a build's `requirements/loads-method.md`. Cite with the underlying `LC-` IDs. (added R-007)
- **In-plane / lateral bending** — bending in the frame's X–Z plane / X–Y plane. (added R-007)
- **Verification** — checking that a calculation was done correctly. **Validation** — checking that the model matches reality (tests, published data).

## Heat and environment (added R-007, from R-004 / D-020)

- **Heat scenario** — a user-selected set of resin, post-cure, finish, ambient, sun exposure and moisture (D-020); requirements and margins are reported per scenario. Scenario IDs for a build are listed in its requirements file (e.g. `SC-DEFAULT`).
- **Riding design temperature** — the frame temperature at which full strength with margin is required while riding (scenario input, e.g. `MAT-HEAT-RIDE-DESIGN-TEMP-REC`). Replaces the looser "design temperature".
- **Survival temperature** — the highest unloaded frame temperature (e.g. in a car) that must cause no permanent damage (`MAT-HEAT-SURVIVAL-TEMP-REC`).
- **Thermal spike** — heating a moisture-laden laminate past its wet Tg; causes permanent damage (`MAT-HEAT-REV-THERMAL-SPIKE`).
- **Solar absorptance** — fraction of incident sunlight absorbed by a surface (0–1); sets how hot a frame gets in sun (`MAT-HEAT-ABSORPTANCE-*`).
- **Matrix retention** — factor (0–1) on resin-dominated properties at temperature and moisture (Chamis); 0 means at or above wet Tg.

## Data status (provenance)

| Status | Meaning |
|---|---|
| `datasheet` | Stated by the manufacturer for this exact product |
| `literature` | Published value for a comparable material or test, not this exact product |
| `estimated` | Calculated by us from other values (method cited) |
| `measured` | Measured by us on our own parts |
| `assumed` | Engineering judgement with no direct source; must be conservative and flagged |

## Bicycle frame terms

- **Front triangle:** head tube, top tube, down tube, seat tube. **Rear triangle:** chainstays, seatstays, seat tube.
- **BB** — bottom bracket shell. **HT** — head tube. **DT** — down tube. **TT** — top tube. **ST** — seat tube. **CS** — chainstay. **SS** — seatstay.
- **Coped joint** — a tube end shaped to fit the curved side of the tube it meets.
- **Lug** — the material wrapped or molded around a joint to transfer load between tubes.
- **Stack / reach** — vertical / horizontal distance from BB centre to top centre of head tube.
