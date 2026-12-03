"""R-003 rework-1: compare tube-load tables between two run_build.py outputs.

Usage (repo root):
  git show b86a30a:builds/gravel-01/requirements/loads-method.md > /tmp/old.md
  python runs/R-003/scripts/compare_envelopes.py /tmp/old.md builds/gravel-01/requirements/loads-method.md

Parses every "**<case>**" / "**<case> — ranges**" Markdown table and prints, per case,
tube and quantity, the old value, new value and change. Also prints the governing
(maximum over all cases) value per tube and quantity, old vs new, for the
peak-load tables (static + fatigue peaks + impact) and for fatigue ranges separately.
"""
import re
import sys


def parse(path):
    tables, case, header = {}, None, None
    for line in open(path, encoding="utf-8"):
        line = line.rstrip("\n")
        m = re.match(r"^\*\*(.+)\*\*$", line)
        if m:
            case, header = m.group(1), None
            continue
        if case and line.startswith("| tube"):
            header = [h.strip() for h in line.strip("|").split("|")]
            continue
        if case and header and line.startswith("|") and not line.startswith("|---"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            for h, c in zip(header[1:], cells[1:]):
                try:
                    tables[(case, cells[0], h)] = float(c)
                except ValueError:
                    pass
        elif case and header and not line.startswith("|"):
            case, header = None, None
    return tables


def governing(t, ranges):
    g = {}
    for (case, tube, q), v in t.items():
        if ("ranges" in case) != ranges:
            continue
        key = (tube, q)
        if key not in g or v > g[key][0]:
            g[key] = (v, case)
    return g


def main(old_path, new_path):
    old, new = parse(old_path), parse(new_path)
    print("## Changed or new table entries (|change| > 0.5 %)\n")
    print("| case | tube | quantity | old | new | change |\n|---|---|---|---|---|---|")
    for k in sorted(new):
        o, n = old.get(k), new[k]
        if o is None:
            print(f"| {k[0]} | {k[1]} | {k[2]} | — | {n:.0f} | new |")
        elif o == 0 and n != 0:
            print(f"| {k[0]} | {k[1]} | {k[2]} | 0 | {n:.0f} | from zero |")
        elif abs(n - o) > 0.005 * max(abs(o), 1.0):
            print(f"| {k[0]} | {k[1]} | {k[2]} | {o:.0f} | {n:.0f} | {(n - o) / max(abs(o), 1e-9):+.1%} |")
    for label, rng in (("peak loads", False), ("fatigue ranges", True)):
        go, gn = governing(old, rng), governing(new, rng)
        print(f"\n## Governing {label}: max over all cases, old vs new (old = first file argument)\n")
        print("| tube | quantity | old | old case | new | new case | change |\n|---|---|---|---|---|---|---|")
        for key in sorted(gn):
            o = go.get(key, (0.0, "—"))
            n = gn[key]
            if key[1].startswith("M driver"):
                continue
            ch = "" if o[0] == 0 else f"{(n[0] - o[0]) / o[0]:+.1%}"
            flag = "" if abs(n[0] - o[0]) <= 0.005 * max(o[0], 1.0) else " **changed**"
            print(f"| {key[0]} | {key[1]} | {o[0]:.0f} | {o[1]} | {n[0]:.0f} | {n[1]} | {ch}{flag} |")


if __name__ == "__main__":
    main(*sys.argv[1:3])
