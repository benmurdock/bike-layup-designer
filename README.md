# bike-layup-designer

**→ Catching up? Read the [Build Diary](DIARY.md) first.**

**→ The tool:** [Tube Layup Designer](https://claude.ai/artifact/VVGC2RjT5HeVVqkKbkhfWm) (source in `app/`, method in `docs/comparison-method.md`).

A tool for designing carbon fiber tube layups for bicycle frames that are safe to ride, built by a small team of AI specialists who check each other's work, with the project owner approving every gate.

It is meant to be reused: each frame is a separate *build* (`builds/<build-id>/`) with its own rider, geometry, use case and materials, while materials data, benchmarks, load standards and the calculation code are shared across builds.

## Current build

`builds/gravel-01` — gravel bike, 165 lb rider, coped and bonded tubes over-molded with forged-carbon lugs. Materials: Easy Composites LB2 epoxy bio resin, Easy Composites 200 g 2x2 twill 3k cloth, TotalBoat 9.4 oz unidirectional carbon.

## Where things are

| You want… | Look in |
|---|---|
| What's happening and why, in plain language | [DIARY.md](DIARY.md) |
| Decisions and who made them | [decisions/DECISIONS.md](decisions/DECISIONS.md) |
| The rules every agent follows | [CLAUDE.md](CLAUDE.md) |
| Shared vocabulary and units | [docs/glossary.md](docs/glossary.md) |
| The team, gates and verification process | [docs/process.md](docs/process.md) |
| Unanswered questions for a build | `builds/<build-id>/open-questions.md` |
| Exactly what each agent was asked and what it said | `runs/` |

## Gates

G0 project setup · G1 materials, loads and tube requirements · G2 tube layups · G3 joints and lugs · G4 test plan · G5 test results · G6 cleared to ride. The owner approves each gate.
