"""Generate the comparison tool's data bundle (app/data/bundle.json).

    python3 -m calcs.compare.make_bundle <build-id> [--out app/data/bundle.json]

Contents (docs/compare-engine.md describes the schema):
- ply property sets per material x post-cure x condition x case (calcs/compare/plyprops.py);
- tube list with typical centre-to-centre lengths from the build's geometry file
  (builds/<build-id>/requirements/placeholder-geometry.yaml via calcs/frame/geometry.py);
- steel benchmark tubes with computed EI, GJ, EA, mass/m, My, Ty, Ny
  (library/benchmarks/steel-road-mtb.yaml if present, else metal-tubesets.yaml).

Frame-agnostic: the build is an argument; no build numbers live here. Project-wide
constants below are decisions or contract defaults, each cited.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np
import yaml

from calcs.compare import plyprops as pp
from calcs.compare.engine import steel_benchmark
from calcs.frame.geometry import frame_points, load_build_geometry

ROOT = Path(__file__).resolve().parents[2]
BENCH_DIR = ROOT / "library" / "benchmarks"
NEW_BENCH = BENCH_DIR / "steel-road-mtb.yaml"
OLD_BENCH = BENCH_DIR / "metal-tubesets.yaml"
GRADES = BENCH_DIR / "metal-grades.yaml"

# D-016 target moduli (decisions/DECISIONS.md). Not yet a library record (escalated, R-010).
STEEL_E = {"value": 210000.0, "id": "D-016", "units": "MPa"}
STEEL_G = {"value": 81000.0, "id": "D-016", "units": "MPa"}
# Contract default steel density (docs/comparison-method.md 'Steel benchmark'), used when the
# tube's grade has no density record.
STEEL_RHO_DEFAULT = {"value": 7.85e-3, "id": "docs/comparison-method.md (default)", "units": "g/mm^3"}

TUBE_LABELS = {"TT": "Top tube", "DT": "Down tube", "ST": "Seat tube", "HT": "Head tube",
               "CS": "Chainstay", "SS": "Seatstay"}
# Columbus family -> yield record. XCR (stainless) excluded: D-016 says stainless grades are not
# characterised and are not used for targets until they are.
FAMILY_YIELD = {"Spirit/Life": "MAT-COLUMBUS-OMNICROM-YIELD", "Zona": "MAT-COLUMBUS-ZONA-YIELD"}
FAMILY_USE = {"Spirit/Life": ["Spirit", "Life"], "Zona": ["Zona"]}
SET_MATERIAL_FAMILY = {"MAT-COLUMBUS-OMNICROM-UTS": "Spirit/Life", "MAT-COLUMBUS-ZONA-UTS": "Zona"}


# ------------------------------------------------------------------ tubes
def typical_lengths(build_id: str) -> list:
    path = ROOT / "builds" / build_id / "requirements" / "placeholder-geometry.yaml"
    g, _, _ = load_build_geometry(path)
    p = frame_points(g).points
    L = lambda a, b: float(np.linalg.norm(p[a] - p[b]))
    rel = str(path.relative_to(ROOT))
    defs = {
        "TT": (L("TT_HT", "TT_ST"), "TT_HT-TT_ST"),
        "DT": (L("DT_HT", "BB"), "DT_HT-BB"),
        "ST": (L("TT_ST", "BB"), "TT_ST-BB"),
        "HT": (L("HT_TOP", "HT_BOT"), "HT_TOP-HT_BOT"),
        "CS": (L("RA_L", "BB_L"), "RA_L-BB_L"),
        "SS": (L("SS_ST", "RA_L"), "SS_ST-RA_L"),
    }
    out = []
    for tid in ("TT", "DT", "ST", "HT", "CS", "SS"):
        v, pts = defs[tid]
        out.append({"id": tid, "label": TUBE_LABELS[tid], "typicalLength": round(v, 1),
                    "lengthNote": f"typical centre-to-centre length ({build_id} working geometry); used for tube mass only",
                    "provenance": {"status": "estimated", "source": f"calc: calcs/compare/make_bundle.py typical_lengths "
                                   f"(calcs/frame/geometry.py frame_points, points {pts}) from {rel} GEO-* records"}})
    return out


# ------------------------------------------------------------------ benchmarks
def _grade_records() -> dict:
    data = yaml.safe_load(GRADES.read_text())
    recs = {}

    def walk(x):
        if isinstance(x, dict):
            if "id" in x and isinstance(x["id"], str) and x["id"].startswith("MAT-"):
                recs[x["id"]] = x
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    walk(data)
    return recs


def _section_od(od):
    """Main OD. Lists = external bulge [main, bulge]; tapered tubes are skipped by caller."""
    return float(od[0]) if isinstance(od, list) else float(od)


def _thinnest_wall(t: dict):
    if t.get("wall_uniform") is not None:
        return float(t["wall_uniform"]), "wall_uniform"
    w = t.get("wall")
    if isinstance(w, list) and all(v is not None for v in w):
        return float(min(w)), "centre/thinnest of wall " + str(w)
    return None, None


def _benchmark_entry(bid, tube_type, od, wall, wall_note, yield_id, grades, discipline, use_stated, source_note,
                     status, confidence, extra=None):
    sy = None
    if yield_id and yield_id in grades:
        r = grades[yield_id]
        sy = r.get("value")
        if sy is None and "low" in r:
            sy = r["low"]
    rec = {"od": od, "wall": wall, "E": STEEL_E["value"], "G": STEEL_G["value"], "density": STEEL_RHO_DEFAULT["value"],
           "yield": sy}
    res = steel_benchmark(rec)
    e = {"id": bid, "tube": tube_type, "discipline": discipline, "useStated": use_stated, "material": "steel",
         "od": od, "wall": wall, "E": rec["E"], "G": rec["G"], "density": rec["density"], "yield": sy,
         "EI": res["EI"], "GJ": res["GJ"], "EA": res["EA"], "massPerMetre": res["massPerMetre"],
         "My": res["My"], "Ty": res["Ty"], "Ny": res["Ny"],
         "provenance": {"tube": bid, "od": bid, "wall": f"{bid} ({wall_note})", "E": STEEL_E["id"], "G": STEEL_G["id"],
                        "density": STEEL_RHO_DEFAULT["id"], "yield": yield_id if sy is not None else None,
                        "status": status, "confidence": confidence, "source": source_note,
                        "computed_by": "calcs/compare/engine.py steel_benchmark"}}
    if sy is None:
        e["yieldNote"] = (f"no yield strength recorded ({yield_id or 'grade unknown'}); yield capacities not computed")
    if extra:
        e.update(extra)
    return e


def benchmarks_from_metal_tubesets(path: Path = OLD_BENCH) -> tuple[list, list]:
    """Steel benchmarks from metal-tubesets.yaml. Returns (entries, skipped[(id, reason)])."""
    data = yaml.safe_load(path.read_text())
    grades = _grade_records()
    fam_use = {}
    for s in data["columbus_tubes"]["family_use_statements"]:
        fam_use[s["family"]] = s["statement"]
    out, skipped, seen = [], [], set()

    for t in data["columbus_tubes"]["tubes"]:
        fam = t["family"]
        if fam not in FAMILY_YIELD:
            skipped.append((t["id"], f"family {fam}: stainless, not characterised for targets (D-016)")); continue
        if "taper" in str(t.get("shape", "")):
            skipped.append((t["id"], "tapered tube: v1 compares round constant-OD sections only")); continue
        wall, note = _thinnest_wall(t)
        od = _section_od(t["od"])
        use = "; ".join(f"Columbus {f}: '{fam_use[f]}'" for f in FAMILY_USE[fam] if f in fam_use)
        extra = {"family": fam}
        if t.get("oval"):
            extra["sectionNote"] = "round section at the listed OD; the ovalised end is not modelled"
        out.append(_benchmark_entry(t["id"], t["type"], od, wall, note, FAMILY_YIELD[fam], grades, None, use,
                                    "SRC-COLUMBUS-TUBESPEC", "datasheet", "high", extra))
        seen.add((t["type"], od, wall))

    for s in data["tubesets"]:
        fam = SET_MATERIAL_FAMILY.get(s.get("material"))
        kaisei = s.get("material") == "MAT-KAISEI-RH-GRADE"
        for t in s.get("tubes", []) or []:
            bid = f"{s['id']}#{t['type']}"
            if not (fam or kaisei):
                skipped.append((bid, f"material {s.get('material')}: not a characterised steel (D-016)")); continue
            if t.get("matches") or t.get("matches_section_of"):
                skipped.append((bid, "same section as an included Columbus row")); continue
            wall, note = _thinnest_wall(t)
            if t.get("od") is None or wall is None or t.get("oval"):
                skipped.append((bid, "OD or wall not stated, or oval without dimensions")); continue
            od = _section_od(t["od"])
            if (t["type"], od, wall) in seen:
                skipped.append((bid, "same section as an included row")); continue
            yid = FAMILY_YIELD.get(fam) if fam else None
            use = s.get("use_stated") or "; ".join(s.get("guidance", []) or [])
            out.append(_benchmark_entry(bid, t["type"], od, wall, note, yid, grades, None, use, s["source"],
                                        s["status"], s["confidence"], {"family": s["name"]}))
            seen.add((t["type"], od, wall))

    for t in data.get("other_tubes", []):
        ttype = str(t["type"]).split()[0]
        disc = "mtb" if "MTB" in str(t["type"]) else None   # only where the record states it
        wall, note = _thinnest_wall(t)
        yid = None   # Tange: grade properties not published; Velospec: UTS only ('up to'), no yield
        out.append(_benchmark_entry(t["id"], ttype, _section_od(t["od"]), wall, note, yid, grades, disc,
                                    t.get("notes", ""), t["source"], t["status"], t["confidence"],
                                    {"family": t.get("maker", "")}))
    skipped += [(t["id"], "titanium: tool targets steel (D-023)") for t in data["titanium_tubes"]["tubes"]]
    return out, skipped


def benchmarks_from_steel_road_mtb(path: Path = NEW_BENCH) -> tuple[list, list]:
    """Adapter for library/benchmarks/steel-road-mtb.yaml (parallel run; schema not yet
    known). Expects a list under 'tubes' or 'records' with id, type|tube, od, wall or
    wall_uniform, discipline, and yield_id (a MAT- ID). Raises if the shape differs, so
    the adapter is updated deliberately rather than guessing."""
    data = yaml.safe_load(path.read_text())
    items = data.get("tubes") or data.get("records")
    if not isinstance(items, list):
        raise ValueError(f"{path.name}: expected a 'tubes' or 'records' list; update the adapter")
    grades = _grade_records()
    out, skipped = [], []
    for t in items:
        missing = [k for k in ("id", "od") if k not in t]
        if missing or ("type" not in t and "tube" not in t):
            raise ValueError(f"{path.name}: record {t.get('id')} lacks {missing or 'type'}; update the adapter")
        wall, note = _thinnest_wall(t)
        if wall is None:
            skipped.append((t["id"], "no wall")); continue
        out.append(_benchmark_entry(t["id"], t.get("type") or t.get("tube"), _section_od(t["od"]), wall, note,
                                    t.get("yield_id"), grades, t.get("discipline"), t.get("use_stated", ""),
                                    t.get("source", path.name), t.get("status", ""), t.get("confidence", "")))
    return out, skipped


def load_benchmarks() -> tuple[list, list, str]:
    if NEW_BENCH.exists():
        e, s = benchmarks_from_steel_road_mtb()
        return e, s, str(NEW_BENCH.relative_to(ROOT))
    e, s = benchmarks_from_metal_tubesets()
    return e, s, str(OLD_BENCH.relative_to(ROOT))


# ------------------------------------------------------------------ ply props
def ply_props_table() -> tuple[dict, list]:
    table, pcs = {}, []
    labels = {"PC40": "+24 h at 40 °C", "PC60": "+8 h at 60 °C", "PC80": "+4 h at 80 °C"}
    for pc in pp.POSTCURES:
        table[pc] = {}
        for cond in pp.CONDITIONS:
            table[pc][cond] = {case: {m: pp.ply_set(m, pc, cond, case) for m in pp.MATERIALS} for case in pp.CASES}
        st = pp.condition_state(pc, "RT")
        hot = pp.condition_state(pc, "HOT")
        note = (f"LB2 Tg onset {st['tgOnsetC']:.0f} °C after {labels[pc]} (MAT-LB2-TG-ONSET-{pc}); "
                f"estimated wet Tg at nominal moisture {hot['tgWetC']:.1f} °C; HOT matrix retention {hot['matrixRetention']:.2f}")
        pcs.append({"id": pc, "label": f"Post-cure {labels[pc]}", "available": True, "tgOnsetC": st["tgOnsetC"],
                    "hotAvailable": hot["matrixRetention"] > 0, "note": note,
                    "provenance": {"ids": [f"MAT-LB2-TG-ONSET-{pc}", "MAT-HEAT-RESIN-MOISTURE-NOMINAL",
                                           "MAT-HEAT-RIDE-DESIGN-TEMP-REC"]}})
    for pc, rid in pp.UNAVAILABLE_POSTCURES.items():
        pcs.append({"id": pc, "label": "Room-temperature cure only (no post-cure)", "available": False,
                    "reason": (f"no datasheet basis: LB2 Tg after room-temperature cure only is not stated ({rid}); "
                               "no ply properties may be used for a part that has not been post-cured"),
                    "provenance": {"ids": [rid]}})
    return table, pcs


def build_bundle(build_id: str) -> dict:
    table, pcs = ply_props_table()
    bms, skipped, bm_src = load_benchmarks()
    conds = []
    for cid, c in pp.CONDITIONS.items():
        st = pp.condition_state("PC80", cid)
        conds.append({"id": cid, "label": c["label"], "tempC": st["tempC"], "moisturePct": st["moisturePct"],
                      "provenance": {"ids": [i for i in (c["temp_id"], c["moisture_id"]) if i]}})
    return {
        "schema": "compare-bundle/1",
        "contract": "docs/comparison-method.md (v1)",
        "generatedBy": f"python3 -m calcs.compare.make_bundle {build_id}",
        "build": build_id,
        "defaults": {"postcure": "PC80", "condition": "RT", "case": "low", "designFactor": 1.5},
        "units": {"length": "mm", "modulus": "MPa", "density": "g/mm^3", "strain": "mm/mm (dimensionless)",
                  "EI": "N*mm^2", "GJ": "N*mm^2", "EA": "N", "massPerMetre": "g/m", "moment": "N*mm", "force": "N"},
        "materials": {m: {"label": "2x2 twill 200 gsm 3k (one fabric ply; angle = warp)" if m == "TW"
                          else "Unidirectional 9 oz (angle = fibre)",
                          "libraryId": lib, "process": pp.PROCESS} for m, lib in pp.MATERIALS.items()},
        "postcures": pcs,
        "conditions": conds,
        "cases": list(pp.CASES),
        "plyProps": table,
        "tubes": typical_lengths(build_id),
        "benchmarkSource": bm_src,
        "benchmarkNote": ("Steel tubes only; centre/thinnest section; E, G per D-016; yield capacities unfactored. "
                          "'discipline' is set only where the record states it."),
        "benchmarks": bms,
        "benchmarksSkipped": [{"id": i, "reason": r} for i, r in skipped],
    }


def _clean(x):
    if isinstance(x, float) and (math.isinf(x) or math.isnan(x)):
        return None
    if isinstance(x, dict):
        return {k: _clean(v) for k, v in x.items()}
    if isinstance(x, list):
        return [_clean(v) for v in x]
    return x


def write_json(obj, path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(_clean(obj), indent=1, ensure_ascii=False) + "\n")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("build_id")
    ap.add_argument("--out", default=str(ROOT / "app" / "data" / "bundle.json"))
    a = ap.parse_args(argv)
    b = build_bundle(a.build_id)
    write_json(b, Path(a.out))
    print(f"wrote {a.out}: {Path(a.out).stat().st_size} bytes, {len(b['benchmarks'])} benchmarks, "
          f"{len(b['benchmarksSkipped'])} skipped")


if __name__ == "__main__":
    main()
