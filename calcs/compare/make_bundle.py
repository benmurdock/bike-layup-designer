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

TARGET_MODULI = BENCH_DIR / "target-moduli.yaml"
# Benchmark (target) moduli: D-016, as library records (D-024 E6).
STEEL_E_ID, STEEL_G_ID = "MAT-STEEL-TARGET-E", "MAT-STEEL-TARGET-G"
# Steel density: the generic 4130 record (D-024 E6 replaces the contract's 7.85e-3 default).
STEEL_RHO_ID = "MAT-STEEL-4130-DENSITY-LIT"


def steel_constants() -> dict:
    recs = {**_grade_records(), **{r["id"]: r for r in yaml.safe_load(TARGET_MODULI.read_text())["records"]}}
    return {"E": float(recs[STEEL_E_ID]["value"]), "G": float(recs[STEEL_G_ID]["value"]),
            "density": float(recs[STEEL_RHO_ID]["value"])}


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
                     status, confidence, extra=None, yield_value=None):
    sy = yield_value
    if sy is None and yield_id and yield_id in grades:
        r = grades[yield_id]
        sy = r.get("value")
        if sy is None and "low" in r:
            sy = r["low"]   # lower end where a range is given (XCR-style records)
    k = steel_constants()
    rec = {"od": od, "wall": wall, "E": k["E"], "G": k["G"], "density": k["density"], "yield": sy}
    res = steel_benchmark(rec)
    e = {"id": bid, "tube": tube_type, "discipline": discipline, "useStated": use_stated, "material": "steel",
         "od": od, "wall": wall, "E": rec["E"], "G": rec["G"], "density": rec["density"], "yield": sy,
         "EI": res["EI"], "GJ": res["GJ"], "EA": res["EA"], "massPerMetre": res["massPerMetre"],
         "My": res["My"], "Ty": res["Ty"], "Ny": res["Ny"],
         "provenance": {"tube": bid, "od": bid, "wall": f"{bid} ({wall_note})", "E": STEEL_E_ID, "G": STEEL_G_ID,
                        "density": STEEL_RHO_ID, "yield": yield_id if sy is not None else None,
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


_TYPE_WORDS = (("top", "TT"), ("down", "DT"), ("head", "HT"), ("chain", "CS"), ("seat stay", "SS"),
               ("seatstay", "SS"), ("seat tube", "ST"), ("seattube", "ST"))
_CONTEXT_KEYS = ("discipline", "use", "category", "material", "material_id", "grade", "family", "source", "status",
                 "confidence", "yield_id", "yield_mpa", "density_id", "maker", "name")


def _first(d, *keys):
    for k in keys:
        if k in d and d[k] is not None:
            return d[k]
    return None


def _norm_type(v):
    if v is None:
        return None
    s = str(v).strip()
    tok = s.split()[0].upper().strip("()")
    if tok in ("TT", "DT", "ST", "HT", "CS", "SS"):
        return tok
    low = s.lower()
    for w, t in _TYPE_WORDS:
        if w in low:
            return t
    return None


def _norm_discipline(v):
    if v is None:
        return None
    s = str(v).lower()
    mtb = "mtb" in s or "mountain" in s
    road = "road" in s
    if mtb and not road:
        return "mtb"
    if road and not mtb:
        return "road"
    return None


def _norm_wall(t):
    w = _first(t, "wall_uniform", "wall_centre", "wall_center", "wall_min", "wall", "wall_mm", "walls")
    if isinstance(w, (int, float)):
        return float(w), "single wall value"
    if isinstance(w, list):
        nums = [float(x) for x in w if isinstance(x, (int, float))]
        if nums and len(nums) == len(w):
            return min(nums), "centre/thinnest of wall " + str(w)
    if isinstance(w, dict):
        nums = [float(x) for x in w.values() if isinstance(x, (int, float))]
        if nums:
            return min(nums), "thinnest of wall " + str(w)
    return None, None


def _walk_tubes(x, ctx, out):
    """Collect tube-like records (dict with an id and an OD), inheriting context fields from parents."""
    if isinstance(x, dict):
        here = {**ctx, **{k: x[k] for k in _CONTEXT_KEYS if k in x and not isinstance(x[k], (dict, list))}}
        if isinstance(x.get("id"), str) and _first(x, "od", "od_mm", "OD", "outer_diameter_mm") is not None:
            out.append((x, here))
        for k, v in x.items():
            if isinstance(v, (dict, list)):
                _walk_tubes(v, here, out)
    elif isinstance(x, list):
        for v in x:
            _walk_tubes(v, ctx, out)


def benchmarks_from_steel_road_mtb(path: Path = NEW_BENCH) -> tuple[list, list]:
    """Tolerant adapter for library/benchmarks/steel-road-mtb.yaml (schema owned by the benchmark
    researcher, not known when written). Any mapping with a string 'id' and an OD key is a tube;
    scalar fields of parent mappings (discipline, material, source, status, yield_id...) are
    inherited. Field aliases are accepted; records that cannot be used are skipped with a reason
    (never guessed). Raises only if no tube-like record is found at all."""
    data = yaml.safe_load(path.read_text())
    found = []
    _walk_tubes(data, {}, found)
    if not found:
        raise ValueError(f"{path.name}: no records with an id and an OD found; adapter needs updating")
    grades = _grade_records()
    local = {}
    _collect = lambda x: (local.update({x["id"]: x}) if isinstance(x, dict) and str(x.get("id", "")).startswith("MAT-")
                          else None)

    def walk_mat(x):
        if isinstance(x, dict):
            _collect(x)
            for v in x.values():
                walk_mat(v)
        elif isinstance(x, list):
            for v in x:
                walk_mat(v)
    walk_mat(data)
    grades = {**grades, **local}
    out, skipped = [], []
    for t, ctx in found:
        tid = t["id"]
        f = {**ctx, **t}
        ttype = _norm_type(_first(f, "type", "tube", "tube_type", "tubeType", "role", "segment"))
        if ttype is None:
            skipped.append((tid, "tube type not recognised")); continue
        mat = " ".join(str(f.get(k, "")) for k in ("material", "material_id", "grade", "family", "name")).lower()
        if any(w in mat for w in ("titan", "ti-3al", "ti3al", "hyperion")):
            skipped.append((tid, "titanium: tool targets steel (D-023)")); continue
        if any(w in mat for w in ("stainless", "xcr")):
            skipped.append((tid, "stainless: not characterised for targets (D-016)")); continue
        if "taper" in str(f.get("shape", "")).lower():
            skipped.append((tid, "tapered tube: v1 compares round constant-OD sections only")); continue
        od_raw = _first(t, "od", "od_mm", "OD", "outer_diameter_mm")
        try:
            od = _section_od(od_raw)
        except (TypeError, ValueError):
            skipped.append((tid, f"OD not numeric: {od_raw!r}")); continue
        wall, note = _norm_wall(t)
        if wall is None or not (0 < wall < od / 2):
            skipped.append((tid, "wall not stated or not usable")); continue
        yid = _first(f, "yield_id", "yield_ref", "material_yield_id")
        yv = _first(t, "yield_mpa", "yield")
        if not isinstance(yv, (int, float)):
            yv = None
        if yid is None and yv is None:
            mid = _first(f, "material", "material_id")
            if isinstance(mid, str) and mid.startswith("MAT-"):
                cand = mid.rsplit("-", 1)[0] + "-YIELD" if mid.endswith(("-UTS", "-GRADE")) else mid
                yid = cand if cand in grades else None
        extra = {"family": str(_first(f, "family", "maker", "name") or "")}
        if f.get("oval"):
            extra["sectionNote"] = "round section at the listed OD; the ovalised part is not modelled"
        e = _benchmark_entry(tid, ttype, od, wall, note, yid, grades,
                             _norm_discipline(_first(f, "discipline", "use", "category")),
                             str(_first(f, "use_stated", "use", "notes") or ""),
                             str(f.get("source", path.name)), str(f.get("status", "")), str(f.get("confidence", "")),
                             extra, yield_value=yv)
        if yv is not None:
            e["provenance"]["yield"] = f"{tid} (yield stated on the tube record)"
        out.append(e)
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
        "schema": "compare-bundle/1.1",
        "contract": "docs/comparison-method.md (v1.1)",
        "generatedBy": f"python3 -m calcs.compare.make_bundle {build_id}",
        "build": build_id,
        "defaults": {"postcure": "PC80", "condition": "RT", "case": "low", "designFactor": 1.5,
                     "damageKnockdown": 1.0},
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
        "benchmarkNote": ("Steel tubes only; centre/thinnest section; E, G from MAT-STEEL-TARGET-E/-G (D-016); density "
                          "MAT-STEEL-4130-DENSITY-LIT; yield capacities unfactored. "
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
