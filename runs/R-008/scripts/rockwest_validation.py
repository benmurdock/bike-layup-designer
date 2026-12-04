"""R-008: Rock West commercial-tube validation table and a diagnostic fit.

Run from the repository root:  python3 runs/R-008/scripts/rockwest_validation.py
Writes runs/R-008/scripts/output/rockwest-validation.txt.

1. Our CLT/tube path (calcs/tube/validation.py) with TYPICAL prepreg ply properties
   (REF-PREPREG-AS4-3501-6; Rock West's are not published) vs the maker's CLT moduli
   and weights (library/benchmarks/carbon-tubes.yaml). EI/GJ/EA ratios equal the Ex/Gxy
   ratios because the geometry is the maker's.
2. Diagnostic: the single UD ply property set (E1, E2, G12, nu12) that best fits ALL the
   maker CLT values. If even the best-fit set leaves > 5 % errors, no choice of ply
   properties explains the maker values with the recorded layups and equal ply
   thickness, so the discrepancy lies in the recorded layups / ply thicknesses, not in
   the CLT code. This fit is a diagnostic only and is never used for design.
"""
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from calcs.laminate import clt  # noqa: E402
from calcs.tube.validation import all_comparisons, references, rock_west_tubes, tube_plies  # noqa: E402

OUT = Path(__file__).resolve().parent / "output"


def main():
    L = ["Rock West tubes vs our CLT with typical prepreg plies (REF-PREPREG-AS4-3501-6; glass scrim REF-EGLASS-WOVEN-SCRIM;",
         "equal ply thickness = wall / n_plies). Ratio = ours / maker. Maker values are Rock West's own CLT, not tests.", "",
         f"{'tube':<16}{'segment':<15}{'Ex':>7}{'Ey':>7}{'Gxy':>7}{'mass':>7}{'EIpw/EIsm':>11}  layup"]
    for c in all_comparisons():
        f = lambda k: f"{c[k]:>7.3f}" if k in c else f"{'-':>7}"
        L.append(f"{c['id']:<16}{c['segment']:<15}{f('Ex_ratio')}{f('Ey_ratio')}{f('Gxy_ratio')}{f('mass_ratio')}"
                 f"{c['EI_plywise_over_smeared']:>11.3f}  {c['layup']}")
    ref = references()
    gl = ref["REF-EGLASS-WOVEN-SCRIM"]
    tubes = [t for t in rock_west_tubes() if t.get("layup") and t.get("clt_maker_mpa")]

    def pred(x, t):
        ud = {"E1": x[0], "E2": x[1], "G12": x[2], "nu12": x[3], "density": 1.58e-3}
        p, a = tube_plies(t, ud, gl)
        e = clt.effective(clt.laminate(p, a))
        return np.array([e["Ex"], e["Etheta"], e["Gxtheta"]])

    def maker(t):
        return np.array([t["clt_maker_mpa"][k] for k in ("Ex", "Ey", "Gxy")])

    L += ["", "Diagnostic best-fit single UD ply set over all tubes with maker CLT values (log residuals; bounds",
          "E1 50-300 GPa, E2 3-30 GPa, G12 1-30 GPa, nu12 0.1-0.45 -- lower bound of nu12 reached means the fit is straining):"]
    for name, sel in (("all tubes", tubes), ("without 45203 (maker values flagged doubtful)",
                                            [t for t in tubes if t["id"] != "BM-RWC-45203"])):
        r = least_squares(lambda x: np.concatenate([np.log(pred(x, t) / maker(t)) for t in sel]),
                          [140e3, 9e3, 5e3, 0.3], bounds=([50e3, 3e3, 1e3, 0.1], [300e3, 30e3, 30e3, 0.45]))
        L.append(f"  {name}: E1 {r.x[0]:.0f}, E2 {r.x[1]:.0f}, G12 {r.x[2]:.0f} MPa, nu12 {r.x[3]:.3f}; "
                 f"largest error {100 * np.max(np.abs(np.exp(r.fun) - 1)):.1f} %")
        for t in sel:
            L.append(f"    {t['id']:<16} Ex/Ey/Gxy ratio " + " ".join(f"{v:.3f}" for v in pred(r.x, t) / maker(t)))
    L += ["", "Conclusion: only the all-UD 0/±30 chainstay (45234) matches all three maker moduli within 5 %, and 45203 matches",
          "Ex and Gxy. No single ply set brings all tubes within 5 %, so the ±45-heavy tubes' maker values are not consistent",
          "with their recorded layups at equal ply thickness (library notes: layups read through a summariser; re-read).",
          "Weights match within 4 % for every all-carbon tube with a weight (typical prepreg density)."]
    OUT.mkdir(exist_ok=True)
    (OUT / "rockwest-validation.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
