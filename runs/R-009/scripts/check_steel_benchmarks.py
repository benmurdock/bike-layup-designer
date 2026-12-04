"""R-009: validate library/benchmarks/steel-road-mtb.yaml and print the coverage table.
- every tube has required fields (directly or via `ref` into metal-tubesets.yaml)
- ids unique; refs and MAT refs resolve
- butt_profile sums to length where both exist
- coverage counts: tube type x discipline (all eras, and current-only)
Usage: python3 -I check_steel_benchmarks.py <repo root>"""
import sys, collections, yaml
root = sys.argv[1]
srm = yaml.safe_load(open(f"{root}/library/benchmarks/steel-road-mtb.yaml"))
mt = yaml.safe_load(open(f"{root}/library/benchmarks/metal-tubesets.yaml"))
mg = yaml.safe_load(open(f"{root}/library/benchmarks/metal-grades.yaml"))

existing = {}
for sec in ("columbus_tubes",):
    for t in mt[sec]["tubes"]:
        existing[t["id"]] = t
for t in mt["other_tubes"]:
    existing[t["id"]] = t
mat_ids = {r["id"] for g in mg["grades"] for r in g["records"]}
mat_ids |= {r["id"] for r in srm["material_records"]}

errors, ids = [], set()
for t in srm["tubes"]:
    if t["id"] in ids: errors.append(f"duplicate id {t['id']}")
    ids.add(t["id"])
    for f in ("tube_type", "discipline", "discipline_evidence", "era"):
        if f not in t: errors.append(f"{t['id']} missing {f}")
    if not set(t["discipline"]) <= {"road", "mtb", "gravel"}: errors.append(f"{t['id']} bad discipline")
    row = dict(t)
    if "ref" in t:
        if t["ref"] not in existing: errors.append(f"{t['id']} ref {t['ref']} unresolved"); continue
        row = {**existing[t["ref"]], **t}
    else:
        for f in ("maker", "od", "length", "source", "status", "confidence"):
            if f not in t: errors.append(f"{t['id']} missing {f}")
    for f in ("uts_ref", "yield_ref", "grade_ref"):
        if t.get(f) and t[f] not in mat_ids: errors.append(f"{t['id']} {f} {t[f]} unresolved")
    bp, L = row.get("butt_profile"), row.get("length")
    if bp and L and sum(bp) != L: errors.append(f"{t['id']} butt_profile sums {sum(bp)} != {L}")
print("errors:", errors or "none")

types = ["TT", "DT", "ST", "HT", "CS", "SS"]
def table(filter_era=None):
    c = collections.Counter()
    for t in srm["tubes"]:
        if filter_era and t["era"] != filter_era: continue
        for tt in t["tube_type"]:
            for d in t["discipline"]:
                c[(tt, d)] += 1
    print(f"\n| Tube | road | mtb | gravel |  ({'all eras' if not filter_era else filter_era + ' only'})")
    print("|---|---|---|---|")
    for tt in types:
        print(f"| {tt} | {c[(tt,'road')]} | {c[(tt,'mtb')]} | {c[(tt,'gravel')]} |")
table(); table("current")
noyield = [t["id"] for t in srm["tubes"] if not t.get("yield_ref")]
print(f"\ntubes: {len(srm['tubes'])}; without yield_ref: {len(noyield)}")
for i in noyield: print("  ", i)
