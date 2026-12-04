"""Design files: `builds/<build-id>/designs/<name>.yaml`.

Format (plies listed INSIDE -> OUTSIDE, angle in degrees from the tube axis):

    design_id: DES-G01-EXAMPLE-01
    build: gravel-01
    materials:                       # short names used in ply lists
      TW: {library: MAT-ECTW200, process: ST}     # woven fabric from library/materials
      UD: {library: MAT-TBUD94, process: ST}
      # or explicit properties (validation, other materials):
      # PP: {properties: {E1: .., E2: .., G12: .., nu12: .., t: .., kind: UD, density: ..}}
    scenario_definitions:            # only if the requirements file does not define them
      SC-DEFAULT: {temp_id: MAT-HEAT-RIDE-DESIGN-TEMP-REC, moisture_id: MAT-HEAT-RESIN-MOISTURE-NOMINAL, postcure: PC80}
    tubes:
      DT:
        count: 1                     # 2 for paired stays
        mandrel: {shape: round, od: 38.0}         # or {shape: oval, width: .., height: ..}
        plies:
          - [TW, 0]                  # (0/90)f
          - [TW, 45]                 # (±45)f
          - [UD, 0, 3]               # three UD plies at 0°
          - {material: TW, angle: 0}

A fabric ply at angle a has its warp at a and weft at a + 90.
"""
from __future__ import annotations

from pathlib import Path

import yaml


class DesignError(ValueError):
    pass


def load(path) -> dict:
    d = yaml.safe_load(Path(path).read_text())
    if not isinstance(d, dict) or "tubes" not in d:
        raise DesignError(f"{path}: not a design file (no 'tubes')")
    d.setdefault("materials", {})
    for name, t in d["tubes"].items():
        t["plies_expanded"] = expand_plies(t.get("plies", []), d["materials"], name)
        t.setdefault("count", 1)
        m = t.get("mandrel")
        if not m:
            raise DesignError(f"tube {name}: no mandrel")
        m.setdefault("shape", "round")
    return d


def expand_plies(entries, materials: dict, tube: str = "") -> list:
    out = []
    for e in entries:
        if isinstance(e, dict):
            mat, ang, n = e["material"], e["angle"], int(e.get("n", 1))
        elif isinstance(e, (list, tuple)) and len(e) in (2, 3):
            mat, ang = e[0], e[1]
            n = int(e[2]) if len(e) == 3 else 1
        else:
            raise DesignError(f"tube {tube}: bad ply entry {e!r}")
        if mat not in materials:
            raise DesignError(f"tube {tube}: material {mat!r} not in the design's materials block")
        out.extend([(mat, float(ang))] * n)
    if not out:
        raise DesignError(f"tube {tube}: no plies")
    return out


SUB = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")


def notation(plies_expanded, kinds: dict) -> str:
    """Glossary-style layup string, inside -> outside, e.g. [(0/90)f/(±45)f/0₃/(±45)f/(0/90)f]."""
    def tok(mat, a):
        if kinds.get(mat) == "FABRIC":
            a = ((a + 90) % 180) - 90
            if abs(abs(a) - 45) < 1e-9:
                return "(±45)f"
            b = a + 90 if a <= 0 else a - 90
            lo, hi = sorted([a, b], key=abs)
            return f"({lo:g}/{hi:g})f"
        return f"{a:g}"
    toks = []
    for mat, a in plies_expanded:
        s = tok(mat, a)
        if toks and toks[-1][0] == s and toks[-1][2] == mat:
            toks[-1][1] += 1
        else:
            toks.append([s, 1, mat])
    parts = [s + (str(n).translate(SUB) if n > 1 else "") for s, n, _ in toks]
    return "[" + "/".join(parts) + "]"
