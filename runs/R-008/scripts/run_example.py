"""R-008: evaluate the example design and write the committed printouts.

Run from the repository root:  python3 runs/R-008/scripts/run_example.py
Outputs (runs/R-008/scripts/output/):
  example-01-SC-DEFAULT.txt / .json   full evaluation, default scenario, envelope of property cases
  example-01-SC-CONS-60.txt           conservative scenario as worded in D-020
  example-01-SC-RT.txt                room temperature (test-lab condition)
  example-01-SC-CONS-65.txt           brief R-007 conservative scenario (no allowable)
  example-01-sensitivity.txt          min margin per tube: scenarios x property cases x load factor {1.0, 1.3}
  example-01-case-ranking.txt         which property case governs each check (low is not always worst)
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from calcs.tube.evaluate import _jsonable, evaluate, format_result, format_sensitivity, sensitivity  # noqa: E402

OUT = Path(__file__).resolve().parent / "output"
OUT.mkdir(exist_ok=True)
BUILD = "gravel-01"
DESIGN = "builds/gravel-01/designs/example-01.yaml"


def main():
    for sc in ("SC-DEFAULT", "SC-CONS-60", "SC-RT", "SC-CONS-65"):
        r = evaluate(BUILD, DESIGN, sc)
        txt = format_result(r)
        (OUT / f"example-01-{sc}.txt").write_text(txt + "\n")
        if sc == "SC-DEFAULT":
            (OUT / f"example-01-{sc}.json").write_text(json.dumps(_jsonable(r), indent=1, ensure_ascii=False) + "\n")
            print(txt)
    rows = sensitivity(BUILD, DESIGN, scenarios=["SC-RT", "SC-DEFAULT", "SC-CONS-60", "SC-65-NOMINAL"])
    (OUT / "example-01-sensitivity.txt").write_text(
        "Minimum margin per tube (all checks) and minimum stiffness / strain margins, by scenario, property case "
        "and load factor (1.3 = sensitivity case of REQ-G01-<tube>-LOAD-GOVERNING notes). SC-CONS-65 has no "
        "allowable and is omitted.\n\n" + format_sensitivity(rows) + "\n")
    # which single case governs each check
    per = {c: evaluate(BUILD, DESIGN, "SC-DEFAULT", {"property_case": c}) for c in ("low", "nominal", "high")}
    lines = ["SC-DEFAULT: margin of each check in each property case; '*' marks the worst (used by the default envelope).",
             f"{'tube':<5}{'check':<20}{'low':>10}{'nominal':>10}{'high':>10}  worst"]
    for n in per["low"]["tubes"]:
        for i, ch in enumerate(per["low"]["tubes"][n]["checks"]):
            if ch["id"].startswith("WALL"):
                continue
            ms = {c: per[c]["tubes"][n]["checks"][i]["margin"] for c in per}
            w = min(ms, key=ms.get)
            lines.append(f"{n:<5}{ch['id']:<20}" + "".join(f"{ms[c]:>10.3g}" for c in per) + f"  {w}{'  <-- not low' if w != 'low' else ''}")
    (OUT / "example-01-case-ranking.txt").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
