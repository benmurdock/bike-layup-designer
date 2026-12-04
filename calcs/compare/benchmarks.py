"""Steel benchmark tubes for the comparison tool (contract v1.2, D-023/D-025).

Reads library/benchmarks/steel-road-mtb.yaml (R-009; schema_version 1). Rows with `ref:`
take their dimensions from that row of metal-tubesets.yaml (not retyped). Strength
references resolve against metal-grades.yaml plus the file's own `material_records`.
Frame-agnostic: no build numbers here.

Section rules (docs/compare-engine.md): round sections only; the centre/thinnest wall
(`wall_centre`, else OD/ID if the record gives an ID, else the thinnest listed wall); main
OD for external-bulge tubes; large-end OD for tapered stays (as recorded); tapered tubes
(`shape: tapered`) and oval stays without a round OD are skipped with a reason.

Yield rule (v1.2): yield record if present; else σy = 0.95·UTS with yieldEstimated true;
else no strength capacities. Ranged records use the HIGH end (D-014: harder target).
"""
from __future__ import annotations

import statistics
from pathlib import Path

import yaml

from calcs.compare.engine import steel_benchmark

ROOT = Path(__file__).resolve().parents[2]
BENCH_DIR = ROOT / "library" / "benchmarks"
SRM_FILE = BENCH_DIR / "steel-road-mtb.yaml"
TUBESETS_FILE = BENCH_DIR / "metal-tubesets.yaml"
GRADES_FILE = BENCH_DIR / "metal-grades.yaml"
TARGET_MODULI_FILE = BENCH_DIR / "target-moduli.yaml"

STEEL_E_ID, STEEL_G_ID = "MAT-STEEL-TARGET-E", "MAT-STEEL-TARGET-G"   # D-016 via D-024 E6
STEEL_RHO_ID = "MAT-STEEL-4130-DENSITY-LIT"                           # D-024 E6
YIELD_FROM_UTS = 0.95          # contract v1.2 (D-025): σy = 0.95·UTS when only UTS is known
TUBE_TYPES = ("TT", "DT", "ST", "HT", "CS", "SS")
BAND_METRICS = ("EI", "GJ", "EA", "massPerMetre", "My", "Ty", "Ny")
# Discipline overrides applied by the bundle generator (the library file is R-009's and is not edited).
# Each: (id prefix, from-discipline list, to-discipline list, reason).
DISCIPLINE_OVERRIDES = (
    ("BM-SRM-KAISEI-RH-", ["road"], ["gravel"],
     "D-025 addendum (CTO, 2026-12-04): Rene Herse x Kaisei 'modern allroad and randonneur bikes' is an inference, "
     "not a maker road label; shown as gravel marks, outside the road-MTB band"),
)


def apply_discipline_override(tid: str, disciplines: list) -> tuple[list, dict | None]:
    for prefix, frm, to, reason in DISCIPLINE_OVERRIDES:
        if tid.startswith(prefix) and sorted(disciplines) == sorted(frm):
            return list(to), {"from": list(disciplines), "to": list(to), "reason": reason}
    return disciplines, None


def _walk_ids(x, out: dict):
    if isinstance(x, dict):
        if isinstance(x.get("id"), str) and x["id"].startswith("MAT-"):
            out[x["id"]] = x
        for v in x.values():
            _walk_ids(v, out)
    elif isinstance(x, list):
        for v in x:
            _walk_ids(v, out)
    return out


def material_records(srm: dict | None = None) -> dict:
    recs = _walk_ids(yaml.safe_load(GRADES_FILE.read_text()), {})
    recs.update({r["id"]: r for r in yaml.safe_load(TARGET_MODULI_FILE.read_text())["records"]})
    if srm is not None:
        recs.update({r["id"]: r for r in srm.get("material_records", [])})
    return recs


def steel_constants(recs: dict | None = None) -> dict:
    recs = recs or material_records()
    return {"E": float(recs[STEEL_E_ID]["value"]), "G": float(recs[STEEL_G_ID]["value"]),
            "density": float(recs[STEEL_RHO_ID]["value"])}


def _num(rec):
    """Single value of a strength record; ranges use the high end (D-014). None if unpublished."""
    if rec is None:
        return None
    for k in ("value", "high", "nominal"):
        v = rec.get(k)
        if isinstance(v, (int, float)):
            return float(v)
    return None


def tubeset_rows() -> dict:
    data = yaml.safe_load(TUBESETS_FILE.read_text())
    rows = {}
    for t in data["columbus_tubes"]["tubes"] + data["titanium_tubes"]["tubes"] + data.get("other_tubes", []):
        rows[t["id"]] = t
    return rows


def _first(d, *keys):
    for k in keys:
        if d.get(k) is not None:
            return d[k]
    return None


def _as_list(v):
    if v is None:
        return []
    return list(v) if isinstance(v, (list, tuple)) else [v]


def _dims(t: dict, ref: dict | None) -> tuple:
    """(od, wall, idMm, wall_note) or raise ValueError(reason)."""
    src = {**(ref or {}), **{k: v for k, v in t.items() if v is not None}}
    if "taper" in str(src.get("shape", "")).lower():
        raise ValueError("tapered tube: v1 compares round constant-OD sections only")
    od = src.get("od")
    if isinstance(od, list):          # metal-tubesets.yaml bulge/taper lists: main (first) OD
        od = od[0]
    if not isinstance(od, (int, float)):
        if src.get("oval"):
            raise ValueError("oval stay with no round OD recorded: v1 compares round sections only")
        raise ValueError("no OD")
    od = float(od)
    id_mm = src.get("id_mm")
    wc = _first(src, "wall_centre", "wall_uniform")
    if isinstance(wc, (int, float)):
        return od, float(wc), None, "wall_centre" if "wall_centre" in src else "wall_uniform"
    if isinstance(id_mm, (int, float)):
        return od, (od - float(id_mm)) / 2, float(id_mm), "from OD and ID (record gives ID, not wall)"
    walls = [v for v in _as_list(src.get("wall")) + [src.get("wall_end1"), src.get("wall_end2")]
             if isinstance(v, (int, float))]
    if walls:
        return od, float(min(walls)), None, f"thinnest of listed walls {walls}"
    raise ValueError("no wall recorded")


def benchmarks_from_srm(path: Path = SRM_FILE) -> tuple[list, list]:
    srm = yaml.safe_load(path.read_text())
    recs = material_records(srm)
    k = steel_constants(recs)
    rows = tubeset_rows()
    out, skipped = [], []
    for t in srm["tubes"]:
        tid = t["id"]
        ref = rows.get(t["ref"]) if t.get("ref") else None
        if t.get("ref") and ref is None:
            skipped.append({"id": tid, "reason": f"ref {t['ref']} not found in metal-tubesets.yaml"}); continue
        types = [x for x in _as_list(_first(t, "tube_type", "type")) if x in TUBE_TYPES]
        if not types:
            skipped.append({"id": tid, "reason": "no recognised tube type"}); continue
        try:
            od, wall, id_mm, wall_note = _dims(t, ref)
        except ValueError as e:
            skipped.append({"id": tid, "reason": str(e)}); continue
        y_id, u_id = t.get("yield_ref"), t.get("uts_ref")
        sy, est, basis = _num(recs.get(y_id)) if y_id else None, False, None
        if sy is not None:
            basis = y_id
        else:
            uts = _num(recs.get(u_id)) if u_id else None
            if uts is not None:
                sy, est, basis = YIELD_FROM_UTS * uts, True, f"{YIELD_FROM_UTS} x {u_id} (contract v1.2, D-025)"
        rec = {"od": od, "wall": wall, "E": k["E"], "G": k["G"], "density": k["density"], "yield": sy}
        r = steel_benchmark(rec)
        notes = []
        if t.get("od_2") or (ref and isinstance(ref.get("od"), list)):
            notes.append("main OD used; external bulge / second OD not modelled")
        if t.get("oval"):
            notes.append("round section at the listed OD; ovalised part not modelled")
        if t.get("tip_od") or (ref and ref.get("cone_tip_od")):
            notes.append("large-end section of a tapered stay (as recorded)")
        if t.get("shape_caution"):
            notes.append(str(t["shape_caution"]))
        discs, override = apply_discipline_override(
            tid, [d for d in _as_list(t.get("discipline")) if d in ("road", "mtb", "gravel")])
        e = {"id": tid, "tube": types[0], "tubeTypes": types,
             "disciplines": discs,
             "era": t.get("era"), "maker": t.get("maker") or (ref or {}).get("maker") or (ref or {}).get("family"),
             "grade": t.get("grade"), "od": od, "wall": wall, "idMm": id_mm,
             "E": k["E"], "G": k["G"], "density": k["density"],
             "yield": sy, "yieldEstimated": est, "yieldBasis": basis,
             "EI": r["EI"], "GJ": r["GJ"], "EA": r["EA"], "massPerMetre": r["massPerMetre"],
             "My": r["My"], "Ty": r["Ty"], "Ny": r["Ny"],
             "sectionNotes": notes,
             "provenance": {"tube": tid, "dimensions": t.get("ref") or tid, "wall": wall_note,
                            "E": STEEL_E_ID, "G": STEEL_G_ID, "density": STEEL_RHO_ID,
                            "yieldRef": y_id, "utsRef": u_id, "gradeRef": t.get("grade_ref"),
                            "source": t.get("source") or (ref or {}).get("source"),
                            "status": t.get("status") or (ref or {}).get("status"),
                            "confidence": t.get("confidence") or (ref or {}).get("confidence"),
                            "disciplineEvidence": t.get("discipline_evidence"),
                            "file": str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else path.name,
                            "computedBy": "calcs/compare/engine.py steel_benchmark"}}
        if override:
            e["disciplineOverride"] = override
        if sy is None:
            e["yieldNote"] = "no yield or UTS published: stiffness and mass only (no strength marks)"
        out.append(e)
    return out, skipped


def compute_bands(benchmarks: list) -> dict:
    """Road–MTB band per tube type and metric (contract v1.2, D-025).

    Current-era tubes only; a tube tagged both road and MTB counts in both; tubes tagged
    with several tube types count for each. Median of an even count = mean of the two
    middle values. middle = mean of the two medians; low/high = the smaller/larger median.
    None (with a reason) if either discipline has no current tube with the metric."""
    bands = {}
    for tt in TUBE_TYPES:
        bands[tt] = {}
        for m in BAND_METRICS:
            vals = {"road": [], "mtb": []}
            ids = {"road": [], "mtb": []}
            for b in benchmarks:
                if tt not in b["tubeTypes"] or b["era"] != "current" or b.get(m) is None:
                    continue
                for d in ("road", "mtb"):
                    if d in b["disciplines"]:
                        vals[d].append(b[m]); ids[d].append(b["id"])
            if not vals["road"] or not vals["mtb"]:
                missing = [d for d in ("road", "mtb") if not vals[d]]
                bands[tt][m] = {"available": False, "reason": f"no current {' or '.join(missing)} tube with {m}",
                                "nRoad": len(vals["road"]), "nMtb": len(vals["mtb"])}
                continue
            rm, mm = statistics.median(vals["road"]), statistics.median(vals["mtb"])
            bands[tt][m] = {"available": True, "roadMedian": rm, "mtbMedian": mm, "middle": (rm + mm) / 2,
                            "low": min(rm, mm), "high": max(rm, mm), "nRoad": len(vals["road"]),
                            "nMtb": len(vals["mtb"]), "roadIds": ids["road"], "mtbIds": ids["mtb"]}
    return bands
