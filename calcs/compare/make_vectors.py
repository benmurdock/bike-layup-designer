"""Generate app/data/test-vectors.json: designs with full expected outputs from the
Python reference (calcs/compare/engine.py) and the bundle (app/data/bundle.json).

    python3 -m calcs.compare.make_vectors [--bundle app/data/bundle.json] [--out app/data/test-vectors.json]

The JS engine is checked against these to 0.1 % on every number and exactly on every
governing label. Designs deliberately span tubes, angles, unbalanced and unsymmetric
layups, both materials, every available post-cure, both conditions, all property
cases and several design factors; some omit optional inputs to test the defaults.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from calcs.compare.engine import DesignError, compare_design
from calcs.compare.make_bundle import ROOT, write_json


def P(*spec):
    """P('TW0', 'UD0', 'UD45') -> ply list; material + angle."""
    out = []
    for s in spec:
        out.append({"material": s[:2], "angle": float(s[2:])})
    return out


SYM_DT = P("TW0", "UD45", "UD-45", "UD0", "UD0", "UD0", "UD0", "UD-45", "UD45", "TW0")
DESIGNS = [
    # --- defaults (postcure/condition/case/designFactor/length omitted) ---
    ("V01", "TT twill-only, all defaults", {"tube": "TT", "mandrelOD": 30, "plies": P("TW0", "TW0", "TW0", "TW0")}),
    ("V02", "DT single UD 0 ply (thin, buckling)", {"tube": "DT", "mandrelOD": 40, "plies": P("UD0")}),
    ("V03", "ST twill 45 only", {"tube": "ST", "mandrelOD": 28, "plies": P("TW45", "TW45", "TW45")}),
    ("V04", "HT thick twill", {"tube": "HT", "mandrelOD": 34, "plies": P(*["TW0"] * 6)}),
    ("V05", "CS UD 0 with twill skins", {"tube": "CS", "mandrelOD": 18, "plies": P("TW0", "UD0", "UD0", "TW0")}),
    ("V06", "SS small, twill + UD", {"tube": "SS", "mandrelOD": 14, "plies": P("TW0", "UD0", "TW0")}),
    # --- symmetric balanced, explicit everything ---
    ("V07", "DT symmetric balanced, PC80 RT low, DF 1.5",
     {"tube": "DT", "mandrelOD": 38, "plies": SYM_DT, "postcure": "PC80", "condition": "RT", "case": "low",
      "designFactor": 1.5, "length": 650}),
    ("V08", "same as V07, nominal", {"tube": "DT", "mandrelOD": 38, "plies": SYM_DT, "case": "nominal"}),
    ("V09", "same as V07, high", {"tube": "DT", "mandrelOD": 38, "plies": SYM_DT, "case": "high"}),
    ("V10", "same as V07, HOT", {"tube": "DT", "mandrelOD": 38, "plies": SYM_DT, "condition": "HOT"}),
    ("V11", "same as V07, PC60 RT", {"tube": "DT", "mandrelOD": 38, "plies": SYM_DT, "postcure": "PC60"}),
    ("V12", "same as V07, PC60 HOT", {"tube": "DT", "mandrelOD": 38, "plies": SYM_DT, "postcure": "PC60",
                                       "condition": "HOT"}),
    ("V13", "same as V07, PC40 RT", {"tube": "DT", "mandrelOD": 38, "plies": SYM_DT, "postcure": "PC40"}),
    ("V14", "same as V07, PC40 RT high", {"tube": "DT", "mandrelOD": 38, "plies": SYM_DT, "postcure": "PC40",
                                           "case": "high"}),
    ("V15", "same as V07, DF 1.0", {"tube": "DT", "mandrelOD": 38, "plies": SYM_DT, "designFactor": 1.0}),
    ("V16", "same as V07, DF 2.5", {"tube": "DT", "mandrelOD": 38, "plies": SYM_DT, "designFactor": 2.5}),
    ("V17", "PC80 HOT high", {"tube": "DT", "mandrelOD": 38, "plies": SYM_DT, "condition": "HOT", "case": "high"}),
    ("V18", "PC60 HOT nominal", {"tube": "DT", "mandrelOD": 38, "plies": SYM_DT, "postcure": "PC60",
                                  "condition": "HOT", "case": "nominal"}),
    # --- angles ---
    ("V19", "TT [±15]2 UD", {"tube": "TT", "mandrelOD": 30, "plies": P("UD15", "UD-15", "UD15", "UD-15")}),
    ("V20", "TT [±30]2 UD", {"tube": "TT", "mandrelOD": 30, "plies": P("UD30", "UD-30", "UD-30", "UD30")}),
    ("V21", "DT [±60] UD", {"tube": "DT", "mandrelOD": 40, "plies": P("UD60", "UD-60", "UD-60", "UD60")}),
    ("V22", "DT hoop-heavy [90/0/90]", {"tube": "DT", "mandrelOD": 40, "plies": P("UD90", "UD0", "UD0", "UD90")}),
    ("V23", "ST [±45]2 UD (torsion tube)", {"tube": "ST", "mandrelOD": 30, "plies": P("UD45", "UD-45", "UD-45", "UD45")}),
    ("V24", "HT twill 30 warp", {"tube": "HT", "mandrelOD": 34, "plies": P("TW30", "TW-30", "TW30", "TW-30")}),
    ("V25", "CS [0/±10] UD", {"tube": "CS", "mandrelOD": 18, "plies": P("TW0", "UD10", "UD-10", "UD0", "TW0"),
                               "condition": "HOT"}),
    ("V26", "SS UD 75 / -75", {"tube": "SS", "mandrelOD": 14, "plies": P("UD75", "UD-75", "UD0", "UD0")}),
    # --- unbalanced / unsymmetric ---
    ("V27", "TT unbalanced [+30]3", {"tube": "TT", "mandrelOD": 30, "plies": P("UD30", "UD30", "UD30")}),
    ("V28", "TT unbalanced [-30]3", {"tube": "TT", "mandrelOD": 30, "plies": P("UD-30", "UD-30", "UD-30")}),
    ("V29", "DT unbalanced [+45/0/0/+20]", {"tube": "DT", "mandrelOD": 38, "plies": P("UD45", "UD0", "UD0", "UD20"),
                                              "case": "nominal"}),
    ("V30", "DT unsymmetric [TW0/UD0/UD0/UD90]", {"tube": "DT", "mandrelOD": 38, "plies": P("TW0", "UD0", "UD0", "UD90")}),
    ("V31", "CS unbalanced twill 20", {"tube": "CS", "mandrelOD": 20, "plies": P("TW20", "TW20", "UD0", "UD0")}),
    ("V32", "SS unbalanced UD 60 + 0", {"tube": "SS", "mandrelOD": 15, "plies": P("UD60", "UD0", "UD0"),
                                         "postcure": "PC60", "condition": "HOT"}),
    # --- design factors, lengths, other combos ---
    ("V33", "TT DF 1.25, explicit length", {"tube": "TT", "mandrelOD": 28.6, "plies": P("TW0", "UD0", "UD0", "UD45", "UD-45", "TW0"),
                                            "designFactor": 1.25, "length": 570}),
    ("V34", "ST DF 3, PC40 nominal", {"tube": "ST", "mandrelOD": 31.6, "plies": P("TW0", "UD0", "UD0", "TW45"),
                                       "designFactor": 3, "postcure": "PC40", "case": "nominal"}),
    ("V35", "HT 1-1/8 steerer, thick UD+TW, HOT low", {"tube": "HT", "mandrelOD": 44, "plies": P("TW0", "UD0", "UD90", "UD0", "UD90", "TW45"),
                                                        "condition": "HOT"}),
    ("V36", "DT big thin twill (buckling)", {"tube": "DT", "mandrelOD": 50, "plies": P("TW0", "TW45")}),
    ("V37", "TT thick, Rm/t < 10 warning", {"tube": "TT", "mandrelOD": 10, "plies": P("TW0", "UD0", "UD0", "UD0", "TW0")}),
    ("V38", "CS high case, PC60 RT", {"tube": "CS", "mandrelOD": 20, "plies": P("TW45", "UD0", "UD0", "UD0", "TW45"),
                                       "postcure": "PC60", "case": "high"}),
    ("V39", "SS nominal PC80 HOT DF 2", {"tube": "SS", "mandrelOD": 14, "plies": P("TW0", "UD0", "UD0", "TW0"),
                                          "condition": "HOT", "case": "nominal", "designFactor": 2}),
    ("V40", "ST twill-UD mix, PC40 RT low DF 1", {"tube": "ST", "mandrelOD": 28, "plies": P("TW0", "UD0", "UD-45", "UD45", "UD0", "TW0"),
                                                   "postcure": "PC40", "designFactor": 1}),
    ("V41", "DT fractional angles", {"tube": "DT", "mandrelOD": 41.3, "plies": P("TW7.5", "UD22.5", "UD-22.5", "UD0", "TW-7.5")}),
    ("V42", "TT single UD 90 (hoop only)", {"tube": "TT", "mandrelOD": 30, "plies": P("UD90", "UD90")}),
    ("V43", "HT PC60 RT nominal DF 1.5 twill/UD", {"tube": "HT", "mandrelOD": 34, "plies": P("TW0", "UD0", "UD0", "TW0"),
                                                    "postcure": "PC60", "case": "nominal", "length": 150}),
    ("V45", "large thin UD 0 (local buckling governs bending and compression)",
     {"tube": "DT", "mandrelOD": 80, "plies": P("UD0")}),
    ("V46", "large thin twill, high case, HOT (buckling)", {"tube": "DT", "mandrelOD": 90, "plies": P("TW0"),
                                                           "case": "high", "condition": "HOT", "designFactor": 1.2}),
    # --- v1.1: damage knock-down, buckling from another case, unbalanced ---
    ("V47", "V07 layup with damageKnockdown 0.7", {"tube": "DT", "mandrelOD": 38, "plies": SYM_DT, "damageKnockdown": 0.7}),
    ("V48", "V07 layup, HOT, damageKnockdown 0.5, DF 1.2",
     {"tube": "DT", "mandrelOD": 38, "plies": SYM_DT, "condition": "HOT", "damageKnockdown": 0.5, "designFactor": 1.2}),
    ("V49", "single twill DT 70: compression governed by buckling (high case), bending by strength",
     {"tube": "DT", "mandrelOD": 70, "plies": P("TW0")}),
    ("V50", "single UD 0 DT 60, knock-down 0.7: buckling from the high case still governs (knock-down does not "
            "change buckling)", {"tube": "DT", "mandrelOD": 60, "plies": P("UD0"), "damageKnockdown": 0.7}),
    ("V54", "single UD 0 DT 70 HOT: buckling (high case) governs at HOT too",
     {"tube": "DT", "mandrelOD": 70, "plies": P("UD0"), "condition": "HOT"}),
    ("V51", "unbalanced [+20/0/0/+20] TT, nominal, knock-down 0.6",
     {"tube": "TT", "mandrelOD": 30, "plies": P("UD20", "UD0", "UD0", "UD20"), "case": "nominal",
      "damageKnockdown": 0.6}),
    ("V52", "unbalanced twill -15 + UD, PC60 HOT high", {"tube": "ST", "mandrelOD": 30,
                                                       "plies": P("TW-15", "UD0", "UD-15", "TW-15"),
                                                       "postcure": "PC60", "condition": "HOT", "case": "high"}),
    ("V53", "PC40 RT selected (HOT unavailable for the other-condition output)",
     {"tube": "SS", "mandrelOD": 14, "plies": P("TW0", "UD0", "TW0"), "postcure": "PC40"}),
    # --- v1.2: torsional buckling, bands ---
    ("V55", "single UD 0 DT 30: torque capacity set by torsional buckling (high case)",
     {"tube": "DT", "mandrelOD": 30, "plies": P("UD0")}),
    ("V56", "thin twill ±45 TT, HOT: torsional buckling governs a shear-dominated wall",
     {"tube": "TT", "mandrelOD": 30, "plies": P("TW45", "TW-45"), "condition": "HOT"}),
    ("V57", "single twill DT 50, knock-down 0.8: torsional and local buckling",
     {"tube": "DT", "mandrelOD": 50, "plies": P("TW0"), "damageKnockdown": 0.8}),
    ("V58", "CS: no road-MTB band for any metric (no current road CS after the D-025 Kaisei override); ratios null",
     {"tube": "CS", "mandrelOD": 20, "plies": P("TW0", "UD0", "UD0", "TW45")}),
    ("V59", "HT realistic 1-1/8 head tube, PC80 RT nominal", {"tube": "HT", "mandrelOD": 34,
                                                             "plies": P("TW0", "UD0", "UD45", "UD-45", "TW0"),
                                                             "case": "nominal"}),
    ("V44", "CS PC80 HOT high, unbalanced", {"tube": "CS", "mandrelOD": 18, "plies": P("UD15", "UD0", "UD0"),
                                              "condition": "HOT", "case": "high"}),
]


def expected(r: dict) -> dict:
    lam = {k: r["laminate"][k] for k in ("t", "Ex", "Etheta", "Gxtheta", "nuxtheta", "balanced", "symmetric")}
    bk = r["buckling"]
    return {"resolvedInputs": {k: r["inputs"][k] for k in ("postcure", "condition", "case", "designFactor",
                                                           "damageKnockdown", "length")},
            "laminate": lam,
            "section": {k: r["section"][k] for k in ("ID", "OD", "R", "Rm")},
            "stiffness": r["stiffness"], "mass": r["mass"], "strength": r["strength"],
            "buckling": {"Mcr": bk["Mcr"], "McrCase": bk["McrCase"], "Ncr": bk["Ncr"], "NcrCase": bk["NcrCase"],
                         "Tcr": bk["Tcr"], "TcrCase": bk["TcrCase"],
                         "byCase": {c: {k: v[k] for k in ("epsCrAxial", "epsCrBending", "Mcr", "Ncr", "D22", "Tcr")}
                                    for c, v in bk["byCase"].items()}},
            "capacities": r["capacities"], "governing": r["governing"], "bandRatios": r["bandRatios"]}


def vectors_from_designs(designs, bundle) -> dict:
    out = []
    for vid, desc, d in designs:
        r = compare_design(d, bundle)
        other_c = "HOT" if r["inputs"]["condition"] == "RT" else "RT"
        try:
            ro = compare_design({**d, "condition": other_c}, bundle)
            other = {"condition": other_c, "available": True, "expected": expected(ro)}
            frag_o = ro["diagnostics"]["fragileTie"]
        except DesignError as ex:
            other = {"condition": other_c, "available": False, "reason": str(ex)}
            frag_o = False
        out.append({"id": vid, "description": desc, "design": d, "expected": expected(r), "otherCondition": other,
                    "warnings": r["warnings"], "fragileTie": bool(r["diagnostics"]["fragileTie"] or frag_o)})
    return {"schema": "compare-test-vectors/1.2", "contract": "docs/comparison-method.md (v1.2)",
            "generatedBy": "python3 -m calcs.compare.make_vectors (reference: calcs/compare/engine.py)",
            "bundle": "app/data/bundle.json",
            "tolerance": {"numbersRel": 1e-3, "labels": "exact (ply number, material, angle, mode, failureMode, side)"},
            "notes": ("Booleans, case names and governing labels must match exactly. warnings are informative only. "
                      "Ply numbers are 1-based from the inside. Infinite values are written as null. "
                      "otherCondition = the same design evaluated at the other condition (UI shows both, D-024); "
                      "if that condition is unavailable, available=false and the engine must raise/report it. "
                      "bandRatios = carbon / road-MTB band middle from bundle.bands (null where no band)."),
            "vectors": out}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--bundle", default=str(ROOT / "app/data/bundle.json"))
    ap.add_argument("--out", default=str(ROOT / "app/data/test-vectors.json"))
    a = ap.parse_args(argv)
    bundle = json.loads(Path(a.bundle).read_text())
    v = vectors_from_designs(DESIGNS, bundle)
    fragile = [x["id"] for x in v["vectors"] if x["fragileTie"]]
    if fragile:
        raise SystemExit(f"fragile ties in {fragile}: change those designs")
    write_json(v, Path(a.out))
    print(f"wrote {a.out}: {len(v['vectors'])} vectors, {Path(a.out).stat().st_size} bytes")


if __name__ == "__main__":
    main()
