---
name: gate-package
description: What a gate package must contain in bike-layup-designer, so the owner and the safety reviewer can approve or reject it. Use when assembling or reviewing any gate (G0–G6).
---

# Gate Package (v0, draft)

A gate package is a pull request plus a summary file `builds/<build-id>/gates/G<n>.md` (or `docs/gates/G0.md` for project-level gates).

## Contents
1. **Plain-language summary** (one paragraph): what is being approved and what it means for the frame.
2. **Claims:** the list of results being approved, each with its ID.
3. **Evidence per claim:** source or calculation, verification report ID and result, review findings addressed.
4. **Provenance summary:** count of inputs by status (datasheet / literature / estimated / measured / assumed); every `assumed` input listed.
5. **Open issues:** anything unverified, discrepancies, open questions, with whether they block this gate.
6. **Decisions requested from the owner:** explicit list.
7. **Recommendation:** CTO's recommendation and the safety reviewer's recommendation, stated separately.

## Approval
The owner approves by merging the pull request (or by stating approval, recorded in `decisions/DECISIONS.md`). Approval with conditions lists each condition as an open question with an ID.
