"""Tube evaluator: candidate layups + mandrels -> properties, ratios and pass/fail.

Entry point for the UI and the command line. Frame-agnostic: every factor, limit,
target and load comes from the build's requirements file; every ply property from
library/materials through calcs/laminate/materials.py.

    from calcs.tube.evaluate import evaluate
    res = evaluate("gravel-01", "builds/gravel-01/designs/example-01.yaml",
                   scenario="SC-DEFAULT", overrides={"kdam": 0.6})

CLI (from the repository root):
    python3 -m calcs.tube.evaluate gravel-01 builds/gravel-01/designs/example-01.yaml \
        [--scenario SC-DEFAULT] [--case low] [--set kdam=0.6 --set load_factor=1.3] \
        [--json out.json] [--sensitivity]

Overrides (all optional; defaults from the requirements file, record IDs reported):
  fos_static, fos_impact, fos_fatigue, fos_buckling, kdam, kfat, strain_cap,
  property_case ('envelope' (default) | 'low' | 'nominal' | 'high'), load_factor (e.g. 1.3 sensitivity),
  knockdown (dict axial_c, bending_c, phi_div, torsion), tsai_wu (bool),
  scenario_definition (dict temp_id, moisture_id, postcure).
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path

if __package__ in (None, ""):  # allow `python3 calcs/tube/evaluate.py`
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from calcs.laminate import materials as mats
from calcs.tube import checks as ck
from calcs.tube import design as dsg
from calcs.tube import requirements as rq
from calcs.tube.section import build_section

REPO_ROOT = rq.REPO_ROOT
OVERRIDE_KEYS = {"fos_static", "fos_impact", "fos_fatigue", "fos_buckling", "kdam", "kfat", "strain_cap",
                 "property_case", "load_factor", "knockdown", "tsai_wu", "scenario_definition"}
INF = float("inf")


# ------------------------------------------------------------------ settings
def settings(req: rq.Requirements, overrides: dict | None = None) -> dict:
    s = {"fos_static": req.value("FOS-STATIC"), "fos_impact": req.value("FOS-IMPACT-SCREEN"),
         "fos_fatigue": req.value("FOS-FATIGUE"), "fos_buckling": req.value("FOS-BUCKLING"),
         "kdam": req.value("KDAM"), "kfat": req.value("KFAT"), "strain_cap": req.value("STRAIN-CAP"),
         "knockdown": req.buckling_knockdown(), "property_case": "envelope", "load_factor": 1.0, "tsai_wu": True}
    src = {"fos_static": req.rid("FOS-STATIC"), "fos_impact": req.rid("FOS-IMPACT-SCREEN"),
           "fos_fatigue": req.rid("FOS-FATIGUE"), "fos_buckling": req.rid("FOS-BUCKLING"),
           "kdam": req.rid("KDAM"), "kfat": req.rid("KFAT"), "strain_cap": req.rid("STRAIN-CAP"),
           "knockdown": req.rid("BUCKLING-KNOCKDOWN"),
           "property_case": "default 'envelope' = worst of low/nominal/high per check (D-002, D-014; see docs/tube-evaluator.md)", "load_factor": "default 1.0", "tsai_wu": "D-003"}
    ov = dict(overrides or {})
    bad = set(ov) - OVERRIDE_KEYS
    if bad:
        raise ValueError(f"unknown override(s) {sorted(bad)}; allowed {sorted(OVERRIDE_KEYS)}")
    for k, v in ov.items():
        if k == "scenario_definition":
            continue
        if k == "knockdown":
            s[k] = {**s[k], **v}
        else:
            s[k] = v
        src[k] = "OVERRIDE"
    if s["property_case"] not in mats.CASES + ("envelope",):
        raise ValueError(f"property_case must be one of {mats.CASES + ('envelope',)}")
    s["sources"] = src
    return s


def scenario_definition(req: rq.Requirements, design: dict, scenario: str, overrides: dict | None) -> tuple:
    if overrides and "scenario_definition" in overrides:
        return dict(overrides["scenario_definition"]), "OVERRIDE"
    r = req.scenarios.get(scenario)
    if isinstance(r, dict) and "temp_id" in r:
        return dict(r), str(req.path)
    d = (design.get("scenario_definitions") or {}).get(scenario)
    if d:
        return dict(d), "design file scenario_definitions (requirements file has no machine-readable definition)"
    raise rq.RequirementsGap(f"scenario {scenario!r} has no machine-readable definition in the requirements "
                             f"file or the design file")


# ------------------------------------------------------------------ plies
def make_ply(materials: dict, mat: str, scn: dict, case: str):
    m = materials[mat]
    if "library" in m:
        return mats.library_ply(m["library"], scn, case, m.get("process", "ST"))
    return mats.explicit_ply(m["properties"], name=mat)


def _ply_label(k, mat, ang, kind):
    if kind == "FABRIC":
        a = ((ang + 90) % 180) - 90
        return f"ply {k + 1} {mat} " + ("(±45)f" if abs(abs(a) - 45) < 1e-9 else f"({a:g}/{a + 90:g})f")
    return f"ply {k + 1} {mat} {ang:g}"


def _check(cid, requirement, margin, case="", location="", ply="", detail=""):
    return {"id": cid, "requirement": requirement, "margin": float(margin), "pass": bool(margin >= -1e-12),
            "case": case, "location": location, "ply": ply, "detail": detail}


# ------------------------------------------------------------------ one tube
def evaluate_tube(name: str, treq: rq.TubeReq, tdes: dict, materials: dict, scn: dict, st: dict) -> dict:
    """One tube. property_case 'envelope' evaluates the three self-consistent property
    cases (never mixing cases inside one calculation) and keeps, for every check, the
    case with the lowest margin. Reason: 'low' is not the worst case for everything -
    the low case has the THICKEST plies (lowest Vf), so wall-thickness-driven checks
    (shell buckling, Brazier, some stiffnesses) can be worse in the nominal/high case."""
    if st["property_case"] != "envelope":
        out = _evaluate_tube_case(name, treq, tdes, materials, scn, st)
        for c in out["checks"]:
            c["property_case"] = st["property_case"]
        out["governing"]["property_case"] = st["property_case"]
        return out
    per = {c: _evaluate_tube_case(name, treq, tdes, materials, scn, {**st, "property_case": c}) for c in mats.CASES}
    out = per["low"]
    out["by_case"] = {c: {"stiffness": {k: per[c]["stiffness"][k] for k in ("EA", "EI_in_plane", "EI_lateral", "GJ")},
                          "mass_total_g": per[c]["mass"]["total_g"], "wall_mm": per[c]["geometry"]["wall_mm"],
                          "laminate": {k: per[c]["laminate"][k] for k in ("Ex", "Etheta", "Gxtheta")},
                          "governing": per[c]["governing"]} for c in mats.CASES}
    merged = []
    for i, ch in enumerate(out["checks"]):
        cands = [(per[c]["checks"][i], c) for c in mats.CASES]
        assert all(x["id"] == ch["id"] for x, _ in cands)
        best, bc = min(cands, key=lambda xc: xc[0]["margin"])
        if ch["id"].startswith("WALL-"):
            bc = "geometry"     # wall rules: thinnest-case thickness / ply fractions, case-independent
        merged.append({**best, "property_case": bc})
    out["checks"] = merged
    # stiffness / comparison / mass: worst case (lowest stiffness, highest mass)
    for k in ("EA", "EI_in_plane", "EI_lateral", "GJ"):
        c = min(mats.CASES, key=lambda c: per[c]["stiffness"][k])
        out["stiffness"][k] = per[c]["stiffness"][k]
        cm = per[c]["comparison"][k]
        out["comparison"][k] = {**cm, "property_case": c}
    out["stiffness"]["basis"] = "lower of smeared (Ex·I) and ply-by-ply; lowest of the low/nominal/high property cases"
    cmax = max(mats.CASES, key=lambda c: per[c]["mass"]["total_g"])
    out["mass"] = {**per[cmax]["mass"], "property_case": cmax}
    out["comparison"]["mass"] = {**per[cmax]["comparison"]["mass"], "property_case": cmax}
    out["laminate"]["basis"] = "low property case (other cases under by_case)"
    out["geometry"]["basis"] = "wall/OD from the low property case (thickest plies); see wall_by_case_mm"
    seen = set(out["warnings"])
    for c in ("nominal", "high"):
        for w in per[c]["warnings"]:
            if w not in seen:
                out["warnings"].append(f"[{c}] {w}"); seen.add(w)
    out["pass"] = all(c["pass"] for c in merged) and not any("SANITY" in w for w in out["warnings"])
    gov = min(merged, key=lambda c: c["margin"])
    out["governing"] = {k: gov[k] for k in ("id", "margin", "case", "location", "ply", "property_case")}
    return out


def _evaluate_tube_case(name: str, treq: rq.TubeReq, tdes: dict, materials: dict, scn: dict, st: dict) -> dict:
    case = st["property_case"]
    pe = tdes["plies_expanded"]
    plies = [make_ply(materials, m, scn, case) for m, _ in pe]
    angles = [a for _, a in pe]
    kinds = {m: p.kind for (m, _), p in zip(pe, plies)}
    labels = [_ply_label(k, m, a, kinds[m]) for k, (m, a) in enumerate(pe)]
    sect = build_section(tdes["mandrel"], plies, angles)
    cpl = ck.clt.coupling(sect.lam)
    count = int(tdes.get("count", 1))
    L = float(treq.length)

    # thickness for each property case (wall rule uses the thinnest: conservative)
    t_case = {}
    for c in mats.CASES:
        t_case[c] = sum(make_ply(materials, m, scn, c).t for m, _ in pe)
    t_min = min(t_case.values())

    out = {"name": name, "count": count, "length_mm": L, "layup": dsg.notation(pe, kinds),
           "n_plies": len(plies), "mandrel": dict(tdes["mandrel"]), "warnings": []}
    geo = {"wall_mm": sect.t, "wall_by_case_mm": t_case, "R_over_t": sect.R_over_t, **{k + "_mm": v for k, v in sect.outer.items()}}
    out["geometry"] = geo
    out["laminate"] = {**{k: v for k, v in sect.eff.items() if k != "t"}, "coupling": cpl}
    out["stiffness"] = {"EA": sect.EA, "EI_in_plane": sect.EIy, "EI_lateral": sect.EIz, "GJ": sect.GJ,
                        "smeared": sect.stiffness_detail["smeared"], "plywise": sect.stiffness_detail["plywise"],
                        "basis": "lower of smeared (Ex·I) and ply-by-ply; scenario property case " + case}
    m_tube = sect.mass_per_mm * L
    out["mass"] = {"g_per_m": sect.mass_per_mm * 1000, "per_tube_g": m_tube, "total_g": m_tube * count,
                   "basis": f"c-c length {treq.ids['LENGTH']} x count {count}; property case {case}"}
    if cpl["unbalanced"]:
        out["warnings"].append(f"unbalanced wall (A16/A11 = {cpl['A16_rel']:.2e}): shear-extension coupling included in strains")
    if cpl["unsymmetric"]:
        out["warnings"].append(f"unsymmetric wall (|B|/(A11 t) = {cpl['B_rel']:.2e}): B neglected for a closed tube wall (membrane A only)")
    if treq.mass_ref_pair and count != 2:
        out["warnings"].append("requirement mass reference is for a PAIR but design count != 2")
    for v in ck.sanity(sect):
        out["warnings"].append("SANITY VIOLATION: " + v)

    # ---- comparison with targets and the steel benchmark
    vals = {"EI_in_plane": sect.EIy, "EI_lateral": sect.EIz, "GJ": sect.GJ, "EA": sect.EA}
    targets = {"EI_in_plane": treq.EI["in_plane"], "EI_lateral": treq.EI["lateral"], "GJ": treq.GJ, "EA": treq.EA}
    floors = {"EI_in_plane": treq.floor.get("EI_in_plane"), "EI_lateral": treq.floor.get("EI_lateral"),
              "GJ": treq.floor.get("GJ"), "EA": treq.floor.get("EA")}
    rid = {"EI_in_plane": treq.ids["EI"], "EI_lateral": treq.ids["EI"], "GJ": treq.ids["GJ"], "EA": treq.ids["EA"]}
    comp = {}
    checks = []
    for k in vals:
        comp[k] = {"value": vals[k], "target": targets[k], "ratio_target": vals[k] / targets[k],
                   "floor": floors[k], "ratio_floor": vals[k] / floors[k] if floors[k] else None}
        checks.append(_check(f"STIFF-{k.upper().replace('_', '-')}", rid[k], vals[k] / targets[k] - 1,
                             detail=f"{vals[k]:.3g} vs target {targets[k]:.3g} (benchmark equivalent)"))
        if floors[k]:
            checks.append(_check(f"FLOOR-{k.upper().replace('_', '-')}", treq.ids["STIFFNESS-FLOOR"],
                                 vals[k] / floors[k] - 1, detail=f"{vals[k]:.3g} vs floor {floors[k]:.3g} (benchmark thinnest section)"))
    mref = treq.mass_ref
    comp["mass"] = {"value": m_tube * count, "benchmark_mass": mref,
                    "ratio": (m_tube * count / mref) if mref else None, "requirement": treq.ids["MASS-REF"],
                    "note": "soft reference only; never a limit"}
    comp["benchmark"] = {"name": treq.benchmark_note, "ids": treq.benchmark_ids}
    out["comparison"] = comp

    # ---- strength
    limits = [mats.strain_limits(p, st["kdam"], st["kfat"], st["strain_cap"]) if p.kind != "ISO" else None
              for p in plies]
    lf = st["load_factor"]
    fos_of = {"static": st["fos_static"], "impact": st["fos_impact"], "fatigue": st["fos_fatigue"]}
    bfos_of = {"static": st["fos_buckling"], "impact": st["fos_impact"], "fatigue": st["fos_buckling"]}
    caps = ck.stability_capacities(sect, L, st["knockdown"])
    out["stability_capacities"] = {k: caps[k] for k in ("Ncr", "Mcr", "Tcr", "M_brazier", "P_euler", "R", "R_over_t")}
    out["stability_capacities"]["knockdown"] = caps["knockdown"]
    out["stability_capacities"]["classical_mode"] = caps["classical_mode"]
    per_case = []
    worst = {"STRAIN-ULT": None, "STRAIN-FAT": None, "TSAI-WU": None, "BUCKLING-SHELL": None,
             "BRAZIER": None, "COLUMN": None}

    def upd(key, cand):
        if worst[key] is None or cand["margin"] < worst[key]["margin"]:
            worst[key] = cand

    composite = all(l is not None for l in limits)
    for cname, ld in sorted(treq.loads.items()):
        kind = ld["kind"]
        fos = fos_of[kind] * lf
        row = {"case": cname, "kind": kind, "fos": fos, "load_id": ld["id"],
               "loads": {k: ld.get(k) for k in ("N_tension", "N_compression", "T", "M")}}
        if composite:
            suffix = "fat" if kind == "fatigue" else "ult"
            r = ck.strength(sect, limits, ld, fos, suffix, tsai_wu=st["tsai_wu"])
            s = r["strain"]
            row["strain_margin"] = s["margin"]
            cid = "STRAIN-FAT" if kind == "fatigue" else "STRAIN-ULT"
            if s["margin"] < INF:
                upd(cid, {"margin": s["margin"], "case": cname, "location": s["location"], "ply": labels[s["ply"]],
                          "detail": f"{s['component']} = {s['strain_ue']:.0f} µε vs limit {s['limit_ue']:.0f} µε (_{suffix})"})
            if r["tsai_wu"] and r["tsai_wu"]["margin"] < INF:
                tw = r["tsai_wu"]
                row["tsai_wu_margin"] = tw["margin"]
                upd("TSAI-WU", {"margin": tw["margin"], "case": cname, "location": tw["location"], "ply": labels[tw["ply"]],
                                "detail": f"Tsai-Wu index {tw['index']:.3g} at FoS x load; strength ratio {tw['margin'] + 1:.3g}"})
        stab = ck.stability(caps, ld, bfos_of[kind] * lf)
        row["buckling_margin"] = stab["shell"]["margin"]
        upd("BUCKLING-SHELL", {"margin": stab["shell"]["margin"], "case": cname, "location": "wall",
                               "ply": "", "detail": "N/Ncr {N_ratio:.3g} + M/Mcr {M_ratio:.3g} + (T/Tcr)^2 {t2:.3g}".format(
                                   t2=stab["shell"]["T_ratio"] ** 2, **stab["shell"])})
        upd("BRAZIER", {"margin": stab["brazier"]["margin"], "case": cname, "location": "section", "ply": "",
                        "detail": f"M_brazier (knocked down) {caps['M_brazier']:.3g} N·mm"})
        upd("COLUMN", {"margin": stab["column"]["margin"], "case": cname, "location": "whole tube, pinned ends", "ply": "",
                       "detail": f"Euler {caps['P_euler']:.3g} N (no knockdown; additional check, not in requirements)"})
        per_case.append(row)
    req_of = {"STRAIN-ULT": treq.ids["STRENGTH"], "STRAIN-FAT": treq.ids["STRENGTH"], "TSAI-WU": treq.ids["STRENGTH"],
              "BUCKLING-SHELL": treq.ids["BUCKLING"], "BRAZIER": treq.ids["BUCKLING"], "COLUMN": "(additional)"}
    for key, w in worst.items():
        if w is None:
            continue
        checks.append(_check(key, req_of[key], w["margin"], w["case"], w["location"], w["ply"], w["detail"]))
    if not composite:
        out["warnings"].append("non-composite ply present: strength checks skipped")
    for cid, margin, detail in ck.wall_rules(plies, angles, t_min, treq.wall, sect.R_over_t):
        checks.append(_check(cid, treq.ids["WALL"], margin, detail=detail))
    out["cases"] = per_case
    out["checks"] = checks
    out["pass"] = all(c["pass"] for c in checks) and not any(w.startswith("SANITY") for w in out["warnings"])
    gov = min(checks, key=lambda c: c["margin"])
    out["governing"] = {k: gov[k] for k in ("id", "margin", "case", "location", "ply")}
    return out


# ------------------------------------------------------------------ whole design
def evaluate(build_id: str, design_file, scenario: str = "SC-DEFAULT", overrides: dict | None = None,
             root: Path = REPO_ROOT, tubes: list | None = None) -> dict:
    t0 = time.perf_counter()
    req = rq.load(build_id, root)
    dpath = Path(design_file)
    if not dpath.is_absolute():
        dpath = Path(root) / dpath
    des = dsg.load(dpath)
    st = settings(req, overrides)
    scn, scn_src = scenario_definition(req, des, scenario, overrides)
    cond = mats.scenario_conditions(scn)
    res = {"build": build_id, "design_file": str(dpath.relative_to(root)) if dpath.is_relative_to(root) else str(dpath),
           "design_id": des.get("design_id", ""), "requirements_file": str(req.path.relative_to(root)) if req.path.is_relative_to(root) else str(req.path),
           "scenario": scenario, "scenario_description": req.scenarios.get(scenario, ""),
           "scenario_definition": scn, "scenario_definition_source": scn_src, "scenario_conditions": cond,
           "settings": {k: v for k, v in st.items()}, "warnings": [], "tubes": {}}
    if scenario not in req.scenarios:
        res["warnings"].append(f"scenario {scenario} is not listed in the requirements file")
    names = tubes or list(des["tubes"])
    for n in names:
        if n not in req.tubes:
            res["warnings"].append(f"design tube {n} has no requirements; skipped")
    names = [n for n in names if n in req.tubes]
    missing = [n for n in req.tubes if n not in des["tubes"]]
    if missing and not tubes:
        res["warnings"].append(f"requirements tubes not in the design: {missing}")
    if cond["matrix_retention"] <= 0:
        res["no_allowable"] = True
        res["warnings"].append(f"NO ALLOWABLE in {scenario}: temperature at/above the estimated wet Tg (matrix retention 0); "
                               "every tube FAILS. See the strain-limit records for this scenario.")
        for n in names:
            res["tubes"][n] = {"name": n, "pass": False, "checks": [_check("NO-ALLOWABLE", req.rid(f"STRAIN-{scenario}-TW"), -1.0,
                                                                          detail="matrix retention 0")],
                               "governing": {"id": "NO-ALLOWABLE", "margin": -1.0, "case": "", "location": "", "ply": ""},
                               "warnings": []}
    else:
        for n in names:
            res["tubes"][n] = evaluate_tube(n, req.tubes[n], des["tubes"][n], des["materials"], scn, st)
        res["warnings"] += strain_limit_consistency(req, des, scenario, scn, st)
    res["pass"] = all(t["pass"] for t in res["tubes"].values()) and bool(res["tubes"])
    res["frame_mass_g"] = sum(t.get("mass", {}).get("total_g", 0.0) for t in res["tubes"].values())
    res["elapsed_s"] = time.perf_counter() - t0
    return res


def strain_limit_consistency(req, des, scenario, scn, st) -> list:
    """Default settings must reproduce the requirement's REQ-*-STRAIN-<scenario>-<TW|UD> records."""
    w = []
    defaults = settings(req)
    if any(st[k] != defaults[k] for k in ("kdam", "kfat", "strain_cap")):
        return w
    for mat in des["materials"].values():
        if "library" not in mat:
            continue
        p = mats.library_ply(mat["library"], scn, "low", mat.get("process", "ST"))
        code = mats.LIBRARY_FABRICS[mat["library"]]
        rec = req.strain_record(scenario, code)
        if rec is None:
            continue
        lim = mats.strain_limits(p, st["kdam"], st["kfat"], st["strain_cap"])
        for k, v in rec.items():
            if v and abs(lim[k] / v - 1) > 0.015:
                w.append(f"computed {k} for {code} in {scenario} = {lim[k]:.0f} µε differs from "
                         f"{req.rid(f'STRAIN-{scenario}-{code}')} = {v} µε")
    return w


def sensitivity(build_id: str, design_file, scenarios=None, cases=("low", "nominal", "high"),
                load_factors=(1.0, 1.3), overrides=None, root: Path = REPO_ROOT) -> list:
    """Minimum margin per tube across scenarios x property cases x load factors."""
    req = rq.load(build_id, root)
    scenarios = scenarios or list(req.scenarios)
    rows = []
    for sc in scenarios:
        for c in cases:
            for lf in load_factors:
                ov = {**(overrides or {}), "property_case": c, "load_factor": lf}
                r = evaluate(build_id, design_file, sc, ov, root)
                for n, t in r["tubes"].items():
                    g = t["governing"]
                    stiff = min((ch["margin"] for ch in t["checks"] if ch["id"].startswith(("STIFF", "FLOOR"))), default=None)
                    strength = min((ch["margin"] for ch in t["checks"] if ch["id"] in ("STRAIN-ULT", "STRAIN-FAT")), default=None)
                    rows.append({"scenario": sc, "case": c, "load_factor": lf, "tube": n, "pass": t["pass"],
                                 "min_margin": g["margin"], "governing": g["id"], "governing_case": g["case"],
                                 "stiffness_min_margin": stiff, "strain_min_margin": strength})
    return rows


# ------------------------------------------------------------------ printing
def _f(x, nd=3):
    if x is None:
        return "-"
    if isinstance(x, float) and math.isinf(x):
        return "inf"
    return f"{x:.{nd}g}"


def format_result(res: dict) -> str:
    L = []
    s = res["settings"]
    c = res.get("scenario_conditions", {})
    L.append(f"Design {res['design_id']}  ({res['design_file']})  build {res['build']}")
    L.append(f"Requirements: {res['requirements_file']}")
    L.append(f"Scenario {res['scenario']}: {res['scenario_description']}")
    L.append(f"  -> {c.get('temp_c')} °C, resin moisture {c.get('moisture_pct')} %, {c.get('postcure')}, "
             f"matrix retention {_f(c.get('matrix_retention'))}  [definition from {res['scenario_definition_source']}]")
    L.append(f"Property case: {s['property_case']}   load factor: {s['load_factor']}   "
             f"FoS static/impact/fatigue/buckling: {s['fos_static']}/{s['fos_impact']}/{s['fos_fatigue']}/{s['fos_buckling']}   "
             f"KDAM {s['kdam']}  KFAT {s['kfat']}  strain cap {s['strain_cap']} µε")
    ov = [k for k, v in s["sources"].items() if v == "OVERRIDE"]
    L.append("Overrides: " + (", ".join(ov) if ov else "none (all defaults from the requirements file)"))
    L.append("Margins: MS = allowable / (applied x FoS) - 1; PASS when MS >= 0. 'case' = property case that governs "
             "(envelope: worst of low/nominal/high, each self-consistent).")
    for w in res["warnings"]:
        L.append("WARNING: " + w)
    for n, t in res["tubes"].items():
        L.append("")
        L.append("=" * 100)
        if "geometry" not in t:
            L.append(f"{n}: FAIL ({t['governing']['id']})")
            continue
        g = t["geometry"]
        size = (f"OD {g['od_mm']:.2f}" if "od_mm" in g else f"outer {g['width_mm']:.2f} w x {g['height_mm']:.2f} h")
        md = t["mandrel"]
        mand = f"mandrel OD {md['od']}" if md["shape"] == "round" else f"oval mandrel {md['width']} w x {md['height']} h"
        L.append(f"{n}  x{t['count']}   {t['layup']}  ({t['n_plies']} plies, inside -> outside)   "
                 f"{'PASS' if t['pass'] else 'FAIL'}")
        L.append(f"  {mand} -> wall {g['wall_mm']:.3f} mm (cases low/nom/high: "
                 + "/".join(f"{v:.3f}" for v in g["wall_by_case_mm"].values()) + f"), {size} mm, R/t {g['R_over_t']:.1f}")
        lm = t["laminate"]
        L.append(f"  wall Ex {lm['Ex']:.0f} MPa  Eθ {lm['Etheta']:.0f} MPa  Gxθ {lm['Gxtheta']:.0f} MPa  νxθ {lm['nu_xtheta']:.3f}"
                 f"  balanced {'no' if lm['coupling']['unbalanced'] else 'yes'}  symmetric {'no' if lm['coupling']['unsymmetric'] else 'yes'}")
        m = t["mass"]; cm = t["comparison"]
        L.append(f"  mass {m['g_per_m']:.0f} g/m; {m['per_tube_g']:.0f} g per tube; {m['total_g']:.0f} g total"
                 f"  (benchmark {_f(cm['mass']['benchmark_mass'])} g, ratio {_f(cm['mass']['ratio'])}; soft reference only)")
        L.append(f"  benchmark: {cm['benchmark']['name']} [{', '.join(cm['benchmark']['ids'])}]")
        L.append(f"  {'property':<12}{'value':>12}{'target':>12}{'ratio':>8}{'floor':>12}{'ratio':>8}  case")
        for k in ("EI_in_plane", "EI_lateral", "GJ", "EA"):
            r = cm[k]
            L.append(f"  {k:<12}{r['value']:>12.3e}{r['target']:>12.3e}{r['ratio_target']:>8.2f}"
                     f"{(r['floor'] or 0):>12.3e}{(r['ratio_floor'] or 0):>8.2f}  {r.get('property_case', s['property_case'])}")
        L.append(f"  {'check':<18}{'MS':>9}  {'':4}  {'case':<8}{'governing load':<19}{'ply':<20}location / detail")
        for ch in t["checks"]:
            L.append(f"  {ch['id']:<18}{_f(ch['margin']):>9}  {'PASS' if ch['pass'] else 'FAIL':4}  "
                     f"{ch.get('property_case', ''):<8}{ch['case']:<19}"
                     f"{ch['ply']:<20}{(ch['location'] + '; ' if ch['location'] else '') + ch['detail']}")
        for w in t["warnings"]:
            L.append("  WARNING: " + w)
        gv = t["governing"]
        L.append(f"  Governing: {gv['id']} MS {_f(gv['margin'])} ({gv['case'] or '-'}, property case {gv.get('property_case', '-')})")
    L.append("")
    L.append(f"Frame tube mass (sum of tubes x count): {res['frame_mass_g']:.0f} g.   "
             f"Overall: {'PASS' if res['pass'] else 'FAIL'}.   Evaluated in {res['elapsed_s']:.3f} s.")
    return "\n".join(L)


def format_sensitivity(rows: list) -> str:
    L = [f"{'scenario':<15}{'case':<9}{'LF':>4}  {'tube':<4}{'min MS':>9}  {'governing':<16}{'case':<20}{'stiff MS':>9}{'strain MS':>10}  result"]
    for r in rows:
        L.append(f"{r['scenario']:<15}{r['case']:<9}{r['load_factor']:>4}  {r['tube']:<4}{_f(r['min_margin']):>9}  "
                 f"{r['governing']:<16}{r['governing_case']:<20}{_f(r['stiffness_min_margin']):>9}{_f(r['strain_min_margin']):>10}  "
                 f"{'PASS' if r['pass'] else 'FAIL'}")
    return "\n".join(L)


def _parse_set(items):
    out = {}
    for it in items or []:
        k, v = it.split("=", 1)
        try:
            v = json.loads(v)
        except json.JSONDecodeError:
            pass
        out[k] = v
    return out


def _jsonable(o):
    if isinstance(o, dict):
        return {str(k): _jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_jsonable(v) for v in o]
    if hasattr(o, "item"):
        return o.item()
    if isinstance(o, float) and math.isinf(o):
        return "inf" if o > 0 else "-inf"
    return o


def main(argv=None):
    ap = argparse.ArgumentParser(description="Evaluate a tube design against a build's requirements.")
    ap.add_argument("build_id")
    ap.add_argument("design_file")
    ap.add_argument("--scenario", default="SC-DEFAULT")
    ap.add_argument("--case", default=None, help="property case low|nominal|high (default low)")
    ap.add_argument("--set", action="append", help="override, e.g. --set kdam=0.6 --set load_factor=1.3")
    ap.add_argument("--json", help="write the structured result to this file")
    ap.add_argument("--sensitivity", action="store_true", help="also print min margins over scenarios x cases x {1.0, 1.3}")
    a = ap.parse_args(argv)
    ov = _parse_set(a.set)
    if a.case:
        ov["property_case"] = a.case
    res = evaluate(a.build_id, a.design_file, a.scenario, ov)
    print(format_result(res))
    if a.json:
        Path(a.json).write_text(json.dumps(_jsonable(res), indent=1, ensure_ascii=False))
    if a.sensitivity:
        print("\nSensitivity (min margin per tube):")
        print(format_sensitivity(sensitivity(a.build_id, a.design_file, overrides={k: v for k, v in ov.items() if k not in ("property_case", "load_factor")})))
    return 0 if res["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
