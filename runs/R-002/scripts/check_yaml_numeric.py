"""R-002 check (VER-001 finding F4): every numeric field in the benchmark YAML files must load as a number.

Asserts that, in all four library/benchmarks/*.yaml data files:
  - every value under a `clt_maker_psi` mapping is an int or float, and
  - every `value`, `low`, `nominal` or `high` field is an int, a float, or null (null = recorded gap).
Run from anywhere: python3 -I runs/R-002/scripts/check_yaml_numeric.py
"""
import pathlib
import sys

import yaml

ROOT = pathlib.Path(__file__).resolve().parents[3]
FILES = ["metal-tubesets.yaml", "metal-grades.yaml", "carbon-tubes.yaml", "frame-stiffness.yaml"]
RANGE_KEYS = {"value", "low", "nominal", "high"}


def is_num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def walk(node, path, errors, counts):
    if isinstance(node, dict):
        for k, v in node.items():
            p = f"{path}.{k}"
            if k == "clt_maker_psi":
                for kk, vv in v.items():
                    counts["clt"] += 1
                    if not is_num(vv):
                        errors.append(f"{p}.{kk} = {vv!r} ({type(vv).__name__})")
            elif k in RANGE_KEYS and not isinstance(v, (dict, list)):
                counts["range"] += 1
                if v is not None and not is_num(v):
                    errors.append(f"{p} = {v!r} ({type(v).__name__})")
            walk(v, p, errors, counts)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            walk(v, f"{path}[{i}]", errors, counts)


def main():
    errors, counts = [], {"clt": 0, "range": 0}
    for name in FILES:
        f = ROOT / "library" / "benchmarks" / name
        walk(yaml.safe_load(f.read_text()), name, errors, counts)
    print(f"checked {counts['clt']} clt_maker_psi values and {counts['range']} value/low/nominal/high fields")
    if errors:
        print("NON-NUMERIC:\n  " + "\n  ".join(errors))
        return 1
    print("OK: all numeric")
    return 0


if __name__ == "__main__":
    sys.exit(main())
