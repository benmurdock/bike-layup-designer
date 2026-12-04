"""R-010: Rock West tubes through the comparison engine (calcs/compare/engine.py).

Run from anywhere:  python3 runs/R-010/scripts/rockwest_validation.py
Writes runs/R-010/scripts/output/rockwest-validation.txt.

Hidden from the tool (D-023): this checks the compare engine's stiffness path against
Rock West's own CLT moduli and weights (library/benchmarks/carbon-tubes.yaml), using
TYPICAL prepreg ply properties (REF-PREPREG-AS4-3501-6; Rock West's are unpublished),
equal ply thickness = wall / n_plies, a '(0/90)f' twill ply as two UD sub-plies at 0
and 90 of half thickness, and the E-glass scrim as REF-EGLASS-WOVEN-SCRIM. The same
ply modelling as R-008 (calcs/tube/validation.py), so the two must agree; the script
asserts that.

Rework-2 (D-025): BM-RWC-45245's layup was found by R-009 and is now included. R-009 also
found that Rock West's published moduli depend on stacking order, so they are not pure
membrane (A-matrix) values; these ratios are a LOOSE SANITY CHECK only, not a validation
target. Contract v1.2 EI/GJ/EA are ply-by-ply.
"""
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from calcs.compare.engine import compare_design  # noqa: E402
from calcs.tube.validation import all_comparisons, references, rock_west_tubes  # noqa: E402

OUT = Path(__file__).resolve().parent / "output"
NO_ALLOW = {"eps1t": 1.0, "eps1c": 1.0, "eps2t": 1.0, "eps2c": 1.0, "gamma12": 1.0}  # stiffness-only run


def mat(rec, t):
    return {"available": True, "E1": rec["E1"], "E2": rec["E2"], "G12": rec["G12"], "nu12": rec["nu12"],
            "t": t, "rho": rec["density"], **NO_ALLOW}


def design_and_bundle(tube, ud, gl):
    n = len(tube["layup"])
    t = tube["wall_mm"] / n
    props = {"UD": mat(ud, t), "UDH": mat(ud, t / 2), "GL": mat(gl, t)}
    plies = []
    for e in tube["layup"]:
        if isinstance(e, (int, float)):
            plies.append({"material": "UD", "angle": float(e)})
        elif "twill" in str(e).lower():
            plies += [{"material": "UDH", "angle": 0.0}, {"material": "UDH", "angle": 90.0}]
        elif "glass" in str(e).lower():
            plies.append({"material": "GL", "angle": 0.0})
        else:
            raise ValueError(e)
    bundle = {"defaults": {}, "postcures": [{"id": "PC80", "available": True}],
              "plyProps": {"PC80": {"RT": {c: props for c in ("low", "nominal", "high")}}},
              "tubes": [{"id": "DT", "typicalLength": tube["length_mm"]}]}
    return {"tube": "DT", "mandrelOD": tube["id_mm"], "plies": plies, "designFactor": 1.0,
            "length": tube["length_mm"]}, bundle


def main():
    ref = references()
    ud, gl = ref["REF-PREPREG-AS4-3501-6"], ref["REF-EGLASS-WOVEN-SCRIM"]
    r008 = {c["id"]: c for c in all_comparisons()}
    L = ["R-010 Rock West validation through calcs/compare/engine.py (contract docs/comparison-method.md).",
         "Ply properties: REF-PREPREG-AS4-3501-6 (typical prepreg; Rock West's unpublished), glass scrim",
         "REF-EGLASS-WOVEN-SCRIM; equal ply thickness = wall / n_plies; twill = UD 0 + UD 90 half plies.",
         "Ratio = ours / maker. Maker values are Rock West's own CLT (units assumed psi), not tests.",
         "D-025: Rock West's values depend on stacking order (not pure membrane values) -> loose sanity check only.",
         "Layups as re-read by R-009 (45245 now has a layup).", "",
         f"{'tube':<16}{'segment':<15}{'Ex':>7}{'Ey':>7}{'Gxy':>7}{'mass':>7}{'OD':>8}"
         f"{'EI N*m2':>10}{'GJ N*m2':>10}{'EA kN':>9}  layup   (EI/GJ/EA ply-by-ply, contract v1.2)"]
    for tube in rock_west_tubes():
        if not tube.get("layup"):
            L.append(f"{tube['id']:<16}{tube['segment']:<15}  no layup recorded; skipped")
            continue
        d, b = design_and_bundle(tube, ud, gl)
        r = compare_design(d, b)
        lam = r["laminate"]
        maker = tube.get("clt_maker_mpa") or ({"Ex": tube["maker_tensile_modulus_mpa"]}
                                              if tube.get("maker_tensile_modulus_mpa") else {})
        ours = {"Ex": lam["Ex"], "Ey": lam["Etheta"], "Gxy": lam["Gxtheta"]}
        f = lambda k: f"{ours[k] / maker[k]:>7.3f}" if k in maker else f"{'-':>7}"
        m = f"{r['mass']['mass'] / tube['mass_g']:>7.3f}" if tube.get("mass_g") else f"{'-':>7}"
        # Cross-check against the R-008 path (same CLT, same ply modelling)
        c = r008[tube["id"]]
        for k, ck in (("Ex", "Ex"), ("Ey", "Ey"), ("Gxy", "Gxy")):
            assert math.isclose(ours[k], c[ck], rel_tol=1e-9), (tube["id"], k)
        s = r["stiffness"]
        L.append(f"{tube['id']:<16}{tube['segment']:<15}{f('Ex')}{f('Ey')}{f('Gxy')}{m}{r['section']['OD']:>8.2f}"
                 f"{s['EI'] / 1e6:>10.1f}{s['GJ'] / 1e6:>10.1f}{s['EA'] / 1e3:>9.1f}  {tube['layup']}")
    L += ["", "Cross-check: Ex, Ey, Gxy equal the R-008 calcs/tube/validation.py values to 1e-9 for every tube (asserted).",
          "Reading (from the table): the 0-dominated tubes 45234, 45203 and 45245 (layup now known) have Ex ratios",
          "0.99-1.09, while the ±45-heavy down/top tubes have 1.38-1.48; Ey/Gxy scatter up to 1.37 (45245 Ey).",
          "Consistent with D-025: the maker's numbers are not pure membrane values. No engine change indicated."]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "rockwest-validation.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
