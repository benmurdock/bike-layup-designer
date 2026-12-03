---
name: provenance-and-units
description: How to record any number used in bike-layup-designer — units, IDs, source, status and confidence. Use whenever writing or reading material, benchmark, load or requirement data.
---

# Provenance and Units (v0, draft)

## Record shape (YAML)

```yaml
- id: MAT-LB2-TENSILE-MODULUS        # UPPER-KEBAB, prefix by kind (see below), unique repo-wide
  quantity: resin tensile modulus
  value: 3100                        # or use low / nominal / high for ranges
  units: MPa                         # internal units only (see docs/glossary.md)
  status: datasheet                  # datasheet | literature | estimated | measured | assumed
  confidence: high                   # high | medium | low
  conditions: "cured 24 h at 25 °C + post-cure 6 h at 60 °C"   # test or cure conditions if known
  source: "https://... (retrieved 2026-12-02), TDS p.2"         # or calc: calcs/... + input IDs
  notes: "Converted from 450 ksi."
```

Ranges:
```yaml
  low: 95000
  nominal: 110000
  high: 125000
  basis: "Rule of mixtures at Vf = 0.40 / 0.47 / 0.55; see library/materials/METHOD.md"
```

## ID prefixes

`MAT-` material property · `BM-` benchmark tube or frame · `LC-` load case · `GEO-` geometry · `REQ-` requirement · `DES-` design · `TEST-` test · `VER-` verification report · `REV-` review · `D-` decision · `Q-` open question · `R-` run.

## Rules

1. Convert to internal units (N, mm, MPa, N·mm, g, °C) and keep the original value and unit in `notes`.
2. `datasheet` only when the manufacturer states it for this exact product. Typical values for a similar product are `literature`.
3. `estimated` values must cite the method and the input IDs; the calculation must be in code.
4. `assumed` values need a reason and must sit at the conservative end.
5. Never retype another record's number; reference its ID.
6. If two sources disagree, record both and say which is used and why.
7. Record retrieval dates for web sources; save a copy of key PDFs under `library/sources/` when licensing allows, else record the exact page and section.
