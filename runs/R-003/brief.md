# Brief R-003 — Load cases for a gravel frame

- **Role:** loads-analyst
- **Gate:** G1
- **Build context:** gravel-01 — gravel bike, rider 74.8 kg (165 lb). Geometry not yet supplied (Q-01); luggage use unknown (Q-05).
- **Branch:** your isolated branch; commit with trailers `Agent-Role: loads-analyst`, `Run: R-003`, `Gate: G1`

## Objective
Define the load cases a gravel frame must survive, with sourced magnitudes, and specify how frame loads will be mapped to tube loads.

## Required content
1. **Standards selection:** Which test regimes are used for gravel frames in practice (ISO 4210-6 categories, EN 17406 use categories, ASTM F2711 and F2043 conditions, test-lab practice such as EFBe/Zedler)? Recommend which category/condition to design to, and a more severe one as a sensitivity case. Explain the reasoning.
2. **Frame load cases:** For the recommended regimes, record each frame test: load type (pedalling fatigue, horizontal fatigue, vertical fatigue, falling mass, falling frame, brake mount), magnitudes, directions, points of application, cycle counts, and fixture/boundary conditions. ISO and ASTM documents are paywalled: use public sources (papers, test-lab publications, theses) and cite each number's exact source. If a number cannot be found publicly, mark it as missing — do not estimate it from memory.
3. **Riding load cases:** Published measurements of real riding loads (out-of-saddle sprint pedal forces, handlebar forces, hard braking, rough-surface impacts at saddle and front axle), with the rider mass in each study so they can be scaled to 74.8 kg.
4. **Mapping method:** Specify how frame loads will be converted to axial force, bending moments and torque in each tube — e.g. a 3D beam/frame model with joints treated as rigid. Implement a frame-agnostic, tested model in `calcs/frame/` if you can do so properly within this run; otherwise write a detailed specification and leave implementation for the next run. Geometry inputs must come from a build file, never hard-coded.
5. **Placeholder geometry:** Propose a representative gravel geometry (medium size) from a published production frame, sourced, in `builds/gravel-01/requirements/placeholder-geometry.yaml`, clearly marked as a placeholder until the owner supplies Q-01.

## Required outputs
- `library/standards/load-cases.yaml` — IDs `LC-...`, with provenance.
- `library/standards/README.md` — standards landscape and the recommendation.
- `builds/gravel-01/requirements/loads-method.md` — mapping method and how the build's rider and use case enter.
- `builds/gravel-01/requirements/placeholder-geometry.yaml`
- Optional: `calcs/frame/` code with pytest tests (include a hand-checkable test, e.g. a simple triangle truss).

Follow skill `provenance-and-units`.

## Acceptance criteria
- Every magnitude has a source; missing values listed as missing.
- The recommendation states what is conservative about it and what isn't.
- Any code is frame-agnostic and tested.

## Escalate
- Standards conflict on a magnitude by more than 20 %.
- Evidence that gravel use needs loads beyond the common road-bike test categories.
