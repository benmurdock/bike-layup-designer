"""Generate the comparison tool's data bundle (app/data/bundle.json).

    python3 -m calcs.compare.make_bundle <build-id> [--out app/data/bundle.json]

Contents (docs/compare-engine.md describes the schema):
- ply property sets per material x post-cure x condition x case (calcs/compare/plyprops.py);
- tube list with typical centre-to-centre lengths from the build's geometry file
  (builds/<build-id>/requirements/placeholder-geometry.yaml via calcs/frame/geometry.py);
- steel benchmark tubes with computed EI, GJ, EA, mass/m, My, Ty, Ny and the road–MTB
  bands (calcs/compare/benchmarks.py, from library/benchmarks/steel-road-mtb.yaml).

Frame-agnostic: the build is an argument; no build numbers live here. Project-wide
constants below are decisions or contract defaults, each cited.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np

from calcs.compare import plyprops as pp
from calcs.compare import benchmarks as bm
from calcs.frame.geometry import frame_points, load_build_geometry

ROOT = Path(__file__).resolve().parents[2]
TUBE_LABELS = {"TT": "Top tube", "DT": "Down tube", "ST": "Seat tube", "HT": "Head tube",
               "CS": "Chainstay", "SS": "Seatstay"}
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
    bms, skipped = bm.benchmarks_from_srm()
    missing = sorted({m for e in bms for m in e.pop("_linkMissing")})
    links_summary = {"benchmarks": len(bms), "withNoLinks": [e["id"] for e in bms if not e["links"]],
                     "sourcesWithoutHttpsUrl": missing,
                     "note": "links resolved from SRC- IDs in library/benchmarks/*.yaml (D-027); sources with no "
                             "https URL are omitted from links and listed here"}
    conds = []
    for cid, c in pp.CONDITIONS.items():
        st = pp.condition_state("PC80", cid)
        conds.append({"id": cid, "label": c["label"], "tempC": st["tempC"], "moisturePct": st["moisturePct"],
                      "provenance": {"ids": [i for i in (c["temp_id"], c["moisture_id"]) if i]}})
    return {
        "schema": "compare-bundle/1.2",
        "contract": "docs/comparison-method.md (v1.2)",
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
        "benchmarkSource": str(bm.SRM_FILE.relative_to(ROOT)),
        "benchmarkNote": ("Steel tubes; centre/thinnest round section; E, G from MAT-STEEL-TARGET-E/-G (D-016); density "
                          "MAT-STEEL-4130-DENSITY-LIT; yield capacities unfactored; yield = 0.95 x UTS where only UTS "
                          "is published (yieldEstimated). Bands: current era only, road and MTB medians, "
                          "middle = mean of medians (contract v1.2, D-025)."),
        "benchmarks": bms,
        "benchmarksSkipped": skipped,
        "bands": bm.compute_bands(bms),
        "linksSummary": links_summary,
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
