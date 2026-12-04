"""R-010: what changed in the vector numbers between two commits.

    python3 runs/R-010/scripts/v11_changes.py                      # v1 (ed1f0bb) -> now, v11-changes.txt
    python3 runs/R-010/scripts/v11_changes.py 0996d66 v12-changes.txt   # v1.1 -> now
Writes runs/R-010/scripts/output/v11-changes.txt. Reads the v1 vectors and bundle from git
(commit ed1f0bb) and the current files; compares vectors with the same id (same design).
"""
import json
import sys
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent / "output"
OLD = sys.argv[1] if len(sys.argv) > 1 else "ed1f0bb"
NAME = sys.argv[2] if len(sys.argv) > 2 else "v11-changes.txt"


def git_json(path):
    return json.loads(subprocess.check_output(["git", "-C", str(ROOT), "show", f"{OLD}:{path}"]))


def main():
    old = {v["id"]: v for v in git_json("app/data/test-vectors.json")["vectors"]}
    new = {v["id"]: v for v in json.loads((ROOT / "app/data/test-vectors.json").read_text())["vectors"]}
    keys = [("stiffness", "EI"), ("stiffness", "GJ"), ("stiffness", "EA"), ("capacities", "Mcap"),
            ("capacities", "Tcap"), ("capacities", "NcapC"), ("capacities", "NcapT")]
    L = [f"Ratio new / old (old = commit {OLD}) for vectors with the same id and design.", "",
         f"{'id':<5}" + "".join(f"{k:>8}" for _, k in keys) + "  governing changes"]
    ranges = {k: [9, 0] for _, k in keys}
    for vid in old:
        if vid not in new:
            continue
        o, n = old[vid]["expected"], new[vid]["expected"]
        row = f"{vid:<5}"
        for grp, k in keys:
            r = n[grp][k] / o[grp][k]
            ranges[k] = [min(ranges[k][0], r), max(ranges[k][1], r)]
            row += f"{r:>8.3f}"
        ch = []
        for k in ("Mcap", "Tcap", "NcapC", "NcapT"):
            go, gn = dict(o["governing"][k]), dict(n["governing"][k])
            if "case" not in go:
                gn.pop("case", None)
            if go != gn:
                ch.append(f"{k}: {go.get('mode')}/{go.get('failureMode', '')} -> {n['governing'][k].get('mode')}"
                          f"/{n['governing'][k].get('failureMode', n['governing'][k].get('case', ''))}")
        L.append(row + "  " + "; ".join(ch))
    L += ["", "Range of ratios: " + ", ".join(f"{k} {a:.3f}-{b:.3f}" for k, (a, b) in ranges.items())]
    if len(sys.argv) > 1:   # benchmark comparison only meaningful for the v1 -> v1.1 run
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / NAME).write_text("\n".join(L) + "\n")
        print("\n".join(L))
        return
    ob = {e["id"]: e for e in git_json("app/data/bundle.json")["benchmarks"]}
    nb = {e["id"]: e for e in json.loads((ROOT / "app/data/bundle.json").read_text())["benchmarks"]}
    rs = {round(nb[i]["massPerMetre"] / ob[i]["massPerMetre"], 4) for i in nb if i in ob}
    same = all(nb[i][k] == ob[i][k] for i in nb if i in ob for k in ("EI", "GJ", "EA", "My", "Ty", "Ny"))
    L += ["", f"Steel benchmarks: mass/m ratio new/old = {sorted(rs)} (density MAT-STEEL-4130-DENSITY-LIT vs 7.85e-3); "
          f"EI/GJ/EA/My/Ty/Ny unchanged: {same}"]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / NAME).write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
