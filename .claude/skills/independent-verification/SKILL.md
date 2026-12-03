---
name: independent-verification
description: Blind re-check protocol for bike-layup-designer — what the verifier may see, how to re-derive, tolerances, and the report format. Use for every verification run.
---

# Independent Verification (v0, draft)

## Independence
- You get: the input IDs/files and the claimed results. You do **not** get the author's method, scripts or reasoning.
- Do not open other branches, `runs/` folders other than your own, or method notes unless your brief releases them **after** you record your own numbers.
- Use a different route where possible: your own code written from scratch, a spreadsheet with visible formulas, a published worked example, or an independent source.

## What to check
1. **Source data:** go to the original source; confirm value, units, conditions and that it applies to this exact product.
2. **Estimates:** recompute from the stated inputs with your own implementation.
3. **Reasonableness:** compare against independent published ranges for similar materials or structures.
4. **Status labels:** is anything marked `datasheet` actually `literature` or `estimated`? Is any `assumed` value non-conservative?

## Tolerances (unless the brief is tighter)
- Source data: exact match (after unit conversion).
- Stiffness and estimates of moduli: within 2 %.
- Strengths, loads and margins: within 5 %.
- Any disagreement in pass/fail or status label is a DISCREPANCY regardless of size.

## Report: `VER-NNN.md`

| Item ID | Claimed | Verifier | Diff | Tolerance | Result | Notes |
|---|---|---|---|---|---|---|

Then: overall result (PASS / PASS WITH NOTES / FAIL), list of discrepancies with both values and your best explanation, and anything you could not check and why.
