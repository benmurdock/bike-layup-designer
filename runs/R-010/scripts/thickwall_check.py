"""R-010: size of the contract's smeared-wall simplification for thick walls.

    python3 runs/R-010/scripts/thickwall_check.py
Writes runs/R-010/scripts/output/thickwall-check.txt.

For every test vector, compares the contract's EI = Ex·I and GJ = Gxθ·J (smeared wall)
with a ply-by-ply sum EI_pw = Σ E_k·I_k, GJ_pw = Σ G_k·J_k, where E_k, G_k are each ply's
in-laminate axial/shear moduli (calcs/laminate/clt.py ply_axial_shear_moduli, R-008) and
I_k, J_k each ply ring's own section properties. Diagnostic only; not part of the contract.
"""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from calcs.compare.engine import compare_design, resolve_design  # noqa: E402
from calcs.laminate import clt  # noqa: E402

OUT = Path(__file__).resolve().parent / "output"


def main():
    b = json.loads((ROOT / "app/data/bundle.json").read_text())
    tv = json.loads((ROOT / "app/data/test-vectors.json").read_text())
    L = ["Contract smeared EI/GJ vs ply-by-ply EI/GJ (ratio = smeared / ply-by-ply)", "",
         f"{'id':<5}{'Rm/t':>7}{'EI ratio':>10}{'GJ ratio':>10}  description"]
    worst = (0.0, "")
    for v in tv["vectors"]:
        d = resolve_design(v["design"], b)
        r = compare_design(v["design"], b)
        plies = [clt.Ply(E1=d["_props"][p["material"]]["E1"], E2=d["_props"][p["material"]]["E2"],
                         G12=d["_props"][p["material"]]["G12"], nu12=d["_props"][p["material"]]["nu12"],
                         t=d["_props"][p["material"]]["t"]) for p in d["plies"]]
        lam = clt.laminate(plies, [p["angle"] for p in d["plies"]])
        Ek, Gk = clt.ply_axial_shear_moduli(lam)
        ri, EIpw, GJpw = d["mandrelOD"] / 2, 0.0, 0.0
        for p, E, G in zip(plies, Ek, Gk):
            ro = ri + p.t
            I = math.pi * (ro ** 4 - ri ** 4) / 4
            EIpw += E * I; GJpw += G * 2 * I
            ri = ro
        e, g = r["stiffness"]["EI"] / EIpw, r["stiffness"]["GJ"] / GJpw
        rmt = r["section"]["Rm"] / r["laminate"]["t"]
        worst = max(worst, (max(abs(e - 1), abs(g - 1)), v["id"]))
        L.append(f"{v['id']:<5}{rmt:>7.2f}{e:>10.3f}{g:>10.3f}  {v['description']}")
    L += ["", f"Largest |ratio - 1|: {worst[0]:.3f} ({worst[1]})"]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "thickwall-check.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
