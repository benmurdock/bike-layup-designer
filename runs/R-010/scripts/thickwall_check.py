"""R-010 (rework-1): smeared vs ply-by-ply stiffness for every test vector.

    python3 runs/R-010/scripts/thickwall_check.py
Writes runs/R-010/scripts/output/thickwall-check.txt.

Contract v1.1 (D-024) uses ply-by-ply EI/GJ/EA; the engine also reports the v1 smeared
values (stiffnessSmeared). Ratio = smeared / ply-by-ply: > 1 means v1 overstated stiffness.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from calcs.compare.engine import compare_design  # noqa: E402

OUT = Path(__file__).resolve().parent / "output"


def main():
    b = json.loads((ROOT / "app/data/bundle.json").read_text())
    tv = json.loads((ROOT / "app/data/test-vectors.json").read_text())
    L = ["Smeared (contract v1) / ply-by-ply (contract v1.1) stiffness", "",
         f"{'id':<5}{'Rm/t':>7}{'EI':>8}{'GJ':>8}{'EA':>8}  description"]
    worst = (0.0, "")
    for v in tv["vectors"]:
        r = compare_design(v["design"], b)
        rat = {k: r["stiffnessSmeared"][k] / r["stiffness"][k] for k in ("EI", "GJ", "EA")}
        worst = max(worst, (max(abs(x - 1) for x in rat.values()), v["id"]))
        L.append(f"{v['id']:<5}{r['section']['Rm'] / r['laminate']['t']:>7.2f}{rat['EI']:>8.3f}{rat['GJ']:>8.3f}"
                 f"{rat['EA']:>8.3f}  {v['description']}")
    L += ["", f"Largest |ratio - 1|: {worst[0]:.3f} ({worst[1]})"]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "thickwall-check.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
