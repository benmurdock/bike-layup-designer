# How the Team Works

## Roles

| Role (file in `.claude/agents/`) | Job | Model |
|---|---|---|
| CTO (main session) | Briefs specialists, integrates work, merges branches, keeps diary and decision log, talks to the owner | session model |
| `chief-engineer` | Glossary, units, per-tube requirements, consistency across roles | inherit |
| `materials-researcher` | Datasheets, ply property estimates with uncertainty ranges | inherit |
| `benchmark-researcher` | Reference metal and carbon tubes, frame stiffness data | inherit |
| `loads-analyst` | Load cases from standards, mapping frame loads to tube loads | inherit |
| `tube-analyst` | Laminate → tube stiffness, strength, buckling; layup proposals | inherit |
| `joints-specialist` | Bonded coped joints and forged-carbon lugs | inherit |
| `test-engineer` | Weight-plate test plans with pass/fail limits | inherit |
| `verifier` | Blind, independent re-derivation of key results | different model from authors |
| `safety-reviewer` | Adversarial review of each gate package | different model from authors |
| `software-architect` | Turns `calcs/` into the designer tool (later phase) | inherit |

Specialists do not talk to each other. All handoffs go through repository files; the CTO coordinates.

## A run

1. CTO writes `runs/R-NNN/brief.md`: objective, input paths, output paths, acceptance criteria, out-of-scope, escalation triggers. Brief is committed before the agent starts.
2. The agent works in an isolated copy of the repository on branch `run/R-NNN-<role>` and commits with the trailers in `CLAUDE.md`.
3. CTO saves the agent's raw final report verbatim to `runs/R-NNN/report.md`, and records the resulting commit in `runs/R-NNN/meta.yaml`.
4. Results that matter go to the verifier as a separate run with a blind brief (inputs and claimed results only, never the derivation).
5. CTO merges passing work to `main`; gate merges are pull requests the owner approves.

## Verification protocol (skill `independent-verification`)

- The verifier gets the inputs and the claimed results, not the method or working.
- It re-derives using a different method where one exists (separate code, hand calculation, published case).
- Agreement tolerances, unless a brief sets tighter ones: source data must match exactly; stiffness within 2 %; strength and margins within 5 %; any difference in pass/fail is a discrepancy regardless of size.
- Discrepancies are written up with both answers. If the CTO cannot resolve one from evidence, it goes to the owner.

## Gates

| Gate | Contents | Approver |
|---|---|---|
| G0 | Rules, glossary, roles, skills, structure | Owner |
| G1 | Material properties, benchmarks, load cases, per-tube requirements | Owner (+ human expert recommended) |
| G2 | Tube layups and diameters | Owner |
| G3 | Joints and lugs | Owner (+ human expert recommended) |
| G4 | Test plan | Owner |
| G5 | Test results vs predictions | Owner |
| G6 | Cleared to ride | Owner |

## Owner's view

- `DIARY.md` — one short timestamped entry per session or step, newest first.
- `decisions/DECISIONS.md` — every decision, who made it, why, and the alternatives.
- `runs/` — the full audit trail of what each agent was asked and what it returned.
- Shared Docs/Sheets/dashboards, when made, are views generated from the repository. Owner comments on them are brought back into the repository by the CTO.
