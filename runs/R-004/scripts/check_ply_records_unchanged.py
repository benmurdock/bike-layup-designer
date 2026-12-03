"""R-004 check: every ply result record that existed at the start of R-004 (git HEAD) is unchanged,
and list the HWR records that were added. Run from the repository root:
    python3 runs/R-004/scripts/check_ply_records_unchanged.py
"""
import subprocess
import yaml

PATH = "library/materials/ply-estimates-wet-layup.yaml"
old = {r["id"]: r for r in yaml.safe_load(subprocess.check_output(["git", "show", f"a0e719c:{PATH}"]))["results"]}
new = {r["id"]: r for r in yaml.safe_load(open(PATH))["results"]}
changed = [k for k in old if old[k] != new.get(k)]
added = sorted(set(new) - set(old))
print(f"records before: {len(old)}  after: {len(new)}  changed: {len(changed)}  added: {len(added)}")
assert not changed, changed
assert all("-HWR-" in k for k in added)
for k in added:
    if k.split("-")[-1] in ("XC", "S12", "YT", "E2", "G12") and "-ST-" in k:
        r = new[k]
        print(f"{k}: low {r['low']}  nominal {r['nominal']}  high {r['high']}  {r['units']}")
for k in ("MAT-PLY-TW-ST-RTD-XC", "MAT-PLY-TW-ST-RTD-S12", "MAT-PLY-UD-ST-RTD-XC", "MAT-PLY-TW-ST-HW-XC", "MAT-PLY-UD-ST-HW-XC"):
    print(f"{k}: low {new[k]['low']}  nominal {new[k]['nominal']}")
