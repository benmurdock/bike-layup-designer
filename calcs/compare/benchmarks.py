"""Steel benchmark tubes for the comparison tool (contract v1.2, D-023/D-025).

Reads library/benchmarks/steel-road-mtb.yaml (R-009; schema_version 1). Rows with `ref:`
take their dimensions from that row of metal-tubesets.yaml (not retyped). Strength
references resolve against metal-grades.yaml plus the file's own `material_records`.
Frame-agnostic: no build numbers here.

Section rules (docs/compare-engine.md): the centre/thinnest wall (`wall_centre`, else OD/ID
if the record gives an ID, else the thinnest listed wall); main OD for external-bulge tubes;
large-end OD for tapered stays (as recorded); tapered tubes (`shape: tapered`) are skipped.
Oval stays (`oval: [major, minor]`) use the constant-wall ellipse of calcs/sections/tube.py
(D-025 addendum 2): EI and My about the axis giving the LARGER value (oval stood vertically,
D-014), lateral EI stored for display; GJ Bredt-Batho; EA, mass from the true area;
Ty = (σy/√3)·2·Am·t (Bredt shear flow, uniform wall) with Am the mid-wall enclosed area.

Yield rule (v1.2): yield record if present; else σy = 0.95·UTS with yieldEstimated true;
else no strength capacities. Ranged records use the HIGH end (D-014: harder target).
"""
from __future__ import annotations

import math
import re
import statistics
from pathlib import Path

import yaml

from calcs.compare.engine import steel_benchmark
from calcs.sections.tube import ellipse_perimeter, elliptical_tube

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
    ("BM-SRM-BFD-CM4716-1000", ["road", "mtb"], ["mtb"],
     "VER-008 follow-up (CTO, 2026-12-04): the road listing could not be confirmed; MTB only"),
)
# Rows from these sources stay `current` (D-025 addendum 3: current = modern design practice) but
# their present-day availability is not confirmed (VER-008 follow-up).
AVAILABILITY_UNCONFIRMED_SOURCES = ("SRC-CEEWAY-TUBES", "SRC-BFD-2018")
# Yield from the generic 4130 tube record is low confidence (VER-008 follow-up).
LOW_CONFIDENCE_YIELD_IDS = ("MAT-STEEL-4130-TUBE-YIELD-LIT",)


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


def _oval(src: dict):
    ov = src.get("oval")
    if isinstance(ov, list) and len(ov) == 2 and all(isinstance(v, (int, float)) for v in ov):
        return float(max(ov)), float(min(ov))
    return None


def _dims(t: dict, ref: dict | None) -> tuple:
    """(od, wall, idMm, wall_note) or raise ValueError(reason). od is None for ellipse rows."""
    src = {**(ref or {}), **{k: v for k, v in t.items() if v is not None}}
    if "taper" in str(src.get("shape", "")).lower():
        raise ValueError("tapered tube: v1 compares round constant-OD sections only")
    if _oval(src):
        wc = _first(src, "wall_centre", "wall_uniform")
        if not isinstance(wc, (int, float)):
            raise ValueError("oval stay with no wall_centre")
        return None, float(wc), None, "wall_centre (constant-wall ellipse)"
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


# ------------------------------------------------------------------ source links (D-027)
# Short, plain labels: maker/seller + what the page shows. Presentation text only.
SOURCE_LABELS = {
    "SRC-COLUMBUS-TUBESPEC": "Columbus tube specification table",
    "SRC-COLUMBUS-TUBESPEC-R009": "Columbus tube specification table",
    "SRC-COLUMBUS-TUBESET-GUIDE": "Columbus tubeset guide (PDF), steel grades",
    "SRC-MG-LIFE-ROAD": "Metal-Guru, Columbus Life Road kit",
    "SRC-MG-SPIRIT-HSS-ROAD": "Metal-Guru, Columbus Spirit HSS Disc Road kit",
    "SRC-MG-ZONA-ROAD": "Metal-Guru, Columbus Zona Road OS set",
    "SRC-MG-VELOSPEC": "Metal-Guru, Velospec tube listings",
    "SRC-MG-VELOSPEC-R009": "Metal-Guru, Velospec tube listings",
    "SRC-VELOSPEC": "Metal-Guru, Velospec tube listings",
    "SRC-CEEWAY-TUBES": "Ceeway, spare Columbus / Dedacciai / Tange tubes",
    "SRC-BFD-2018": "Bicycle Frame Depot 2018-19 catalogue (PDF)",
    "SRC-TANGE-SPECSHEET": "Tange MTB tubing spec sheet, 1990s (Retrobike archive)",
    "SRC-REYNOLDS-1990": "Reynolds 1990 product range brochure (ebykr archive)",
    "SRC-RH-KAISEI-R002": "Rene Herse, Kaisei tubing page",
    "SRC-MCMASTER-4130": "McMaster-Carr, 4130 steel tube (generic)",
    "SRC-SAE-AMS6374": "SAE AMS 6374, 4130 tube specification (generic)",
}
_URL = re.compile(r"https://[^\s)'\"]+")
_RETRIEVED = re.compile(r"retrieved (\d{4}-\d{2}-\d{2})")
_SRC = re.compile(r"SRC-[A-Z0-9][A-Z0-9-]*[A-Z0-9]")


def source_texts() -> dict:
    """SRC-ID -> source string, from the `sources:` maps of library/benchmarks/*.yaml."""
    out = {}
    for f in sorted(BENCH_DIR.glob("*.yaml")):
        data = yaml.safe_load(f.read_text())
        if isinstance(data, dict) and isinstance(data.get("sources"), dict):
            out.update({k: str(v) for k, v in data["sources"].items()})
    return out


def _url_of(text: str):
    """The https URL of a source string: after the last '->' if the string records a redirect,
    else the first URL. None if there is no https URL."""
    part = text.rsplit("->", 1)[-1] if "->" in text else text
    m = _URL.search(part)
    if not m:
        return None
    return m.group(0).rstrip(".,;:")


def _resolve(ref_text: str, texts: dict) -> list:
    """[(src_id or None, url or None, retrieved or None, label)] for the sources named in a field."""
    out = []
    ids = _SRC.findall(str(ref_text or ""))
    for sid in ids:
        t = texts.get(sid)
        if t is None:
            out.append((sid, None, None, None)); continue
        m = _RETRIEVED.search(t)
        out.append((sid, _url_of(t), m.group(1) if m else None, SOURCE_LABELS.get(sid)))
    if not ids:   # inline URL in the field itself
        u = _url_of(str(ref_text or ""))
        if u:
            out.append((None, u, None, None))
    return out


def _role_discipline(discs: list, overridden: bool) -> str:
    if overridden:
        return "Discipline evidence"
    names = {"road": "Road", "mtb": "MTB", "gravel": "Gravel"}
    return " & ".join(names[d] for d in discs if d in names) + " label"


def benchmark_links(t: dict, ref: dict | None, ref_common_source: str | None, srm_by_id: dict,
                    recs: dict, basis_id: str | None, estimated: bool, overridden: bool, texts: dict):
    """links [{label, url, retrieved?}] in the order specs -> discipline -> strength, de-duplicated by
    URL (roles merged into one label), plus the source IDs that have no https URL."""
    spec_src = t.get("source") or (ref or {}).get("source") or ref_common_source
    ev, seen = t.get("discipline_evidence"), set()
    while ev and not _SRC.search(str(ev)):           # 'as BM-...' / '(see BM-...)' -> follow
        m = re.search(r"BM-SRM-[A-Z0-9-]+", str(ev))
        if not m or m.group(0) in seen or m.group(0) not in srm_by_id:
            break
        seen.add(m.group(0))
        ev = srm_by_id[m.group(0)].get("discipline_evidence")
    disc_src = ev if _SRC.search(str(ev or "")) else spec_src   # evidence quoting the product row itself
    roles = [("Tube specs", spec_src),
             (_role_discipline(t.get("discipline") or [], overridden), disc_src)]
    if basis_id is not None:
        mid = t.get("uts_ref") if estimated else basis_id
        roles.append(("UTS (yield estimated)" if estimated else "Yield", (recs.get(mid) or {}).get("source")))
    links, by_url, missing = [], {}, []
    for role, field in roles:
        for sid, url, retrieved, label in _resolve(field, texts):
            if url is None:
                missing.append(sid or str(field)); continue
            name = label or re.sub(r"^www\.", "", url.split("/")[2])
            if url in by_url:
                lk = by_url[url]
                if role not in lk["_roles"]:
                    lk["_roles"].append(role)
                continue
            lk = {"_roles": [role], "_name": name, "url": url}
            if retrieved:
                lk["retrieved"] = retrieved
            by_url[url] = lk
            links.append(lk)
    out = []
    for lk in links:
        d = {"label": f"{' + '.join(lk['_roles'])} \u2014 {lk['_name']}", "url": lk["url"]}
        if "retrieved" in lk:
            d["retrieved"] = lk["retrieved"]
        out.append(d)
    return out, sorted(set(missing))


def benchmarks_from_srm(path: Path = SRM_FILE) -> tuple[list, list]:
    srm = yaml.safe_load(path.read_text())
    recs = material_records(srm)
    k = steel_constants(recs)
    rows = tubeset_rows()
    texts = source_texts()
    srm_by_id = {t["id"]: t for t in srm["tubes"]}
    ts_data = yaml.safe_load(TUBESETS_FILE.read_text())
    col_common = ts_data["columbus_tubes"]["common"].get("source")
    col_ids = {r["id"] for r in ts_data["columbus_tubes"]["tubes"]}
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
        ov = _oval({**(ref or {}), **t})
        notes = []
        if ov:
            r = ellipse_benchmark(ov[0], ov[1], wall, k["E"], k["G"], k["density"], sy)
            if isinstance(t.get("od"), (int, float)):
                notes.append(f"oval section used; the round parent OD {t['od']} is not modelled")
        else:
            rec = {"od": od, "wall": wall, "E": k["E"], "G": k["G"], "density": k["density"], "yield": sy}
            r = steel_benchmark(rec)
            r.update(section="round", dims=None, EIlateral=r["EI"])
        if t.get("od_2") or (ref and isinstance(ref.get("od"), list)):
            notes.append("main OD used; external bulge / second OD not modelled")
        if t.get("tip_od") or (ref and ref.get("cone_tip_od")):
            notes.append("large-end section of a tapered stay (as recorded)")
        if t.get("shape_caution"):
            notes.append(str(t["shape_caution"]))
        discs, override = apply_discipline_override(
            tid, [d for d in _as_list(t.get("discipline")) if d in ("road", "mtb", "gravel")])
        e = {"id": tid, "tube": types[0], "tubeTypes": types,
             "disciplines": discs,
             "era": t.get("era"), "maker": t.get("maker") or (ref or {}).get("maker") or (ref or {}).get("family"),
             "grade": t.get("grade"), "section": r["section"], "dims": r["dims"],
             "od": od, "wall": wall, "idMm": id_mm,
             "E": k["E"], "G": k["G"], "density": k["density"],
             "yield": sy, "yieldEstimated": est, "yieldBasis": basis,
             "EI": r["EI"], "EIlateral": r["EIlateral"], "GJ": r["GJ"], "EA": r["EA"],
             "massPerMetre": r["massPerMetre"],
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
        src_ids = str(e["provenance"]["source"] or "")
        e["availabilityUnconfirmed"] = bool(e["era"] == "current"
                                            and any(x in src_ids for x in AVAILABILITY_UNCONFIRMED_SOURCES))
        e["yieldLowConfidence"] = bool(basis in LOW_CONFIDENCE_YIELD_IDS)
        e["links"], e["_linkMissing"] = benchmark_links(
            t, ref, col_common if (t.get("ref") in col_ids) else None, srm_by_id, recs,
            basis if sy is not None else None, est, bool(override), texts)
        if sy is None:
            e["yieldNote"] = "no yield or UTS published: stiffness and mass only (no strength marks)"
        out.append(e)
    return out, skipped


def ellipse_benchmark(major: float, minor: float, wall: float, E: float, G: float, density: float,
                      sy: float | None) -> dict:
    """Constant-wall elliptical steel tube (D-025 addendum 2). The oval is stood vertically:
    height = major, so Iy (calcs/sections convention) is the larger second moment."""
    s = elliptical_tube(width=minor, height=major, wall=wall)
    a, b = major / 2, minor / 2
    # Mid-wall enclosed area: parallel (offset) curve of a convex curve at distance d inward:
    # A(d) = A0 - d·P + π d² (Steiner), exact for the constant-wall offset used by elliptical_tube.
    d = wall / 2
    Am = math.pi * a * b - d * ellipse_perimeter(a, b) + math.pi * d * d
    out = {"section": "ellipse", "dims": {"major": major, "minor": minor, "wall": wall},
           "A": s.A, "I": s.Iy, "Ilateral": s.Iz, "J": s.J, "Am": Am,
           "EI": E * s.Iy, "EIlateral": E * s.Iz, "GJ": G * s.J, "EA": E * s.A,
           "massPerMetre": density * s.A * 1000.0, "My": None, "Ty": None, "Ny": None}
    if sy is not None:
        out.update(My=sy * s.Iy / (major / 2), Ty=(sy / math.sqrt(3)) * 2 * Am * wall, Ny=sy * s.A)
    return out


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
