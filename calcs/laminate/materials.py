"""Ply properties by library ID, heat scenario and property case.

Frame-agnostic. Material numbers come from library/materials via
calcs/materials/ply_model.py; nothing is hard-coded here.

A *scenario* (D-020) fixes the riding temperature, the resin moisture and the
post-cure column used for the matrix. It is described by record IDs:
    {"temp_id": "MAT-HEAT-RIDE-DESIGN-TEMP-REC",
     "moisture_id": "MAT-HEAT-RESIN-MOISTURE-NOMINAL" | None (dry),
     "postcure": "PC80" | "PC60"}
Scenario definitions belong to a build (requirements or design file), not here.

Implementation note: ply_model.ply_case() reads the hot/wet temperature and moisture
from fixed record IDs. To evaluate an arbitrary scenario without editing that module
(owned by the materials role) or mutating its globals, we pass it a shallow copy of
the record dict in which those two IDs hold the scenario's values. PC80 uses the
'HWR' condition path (LB2 PC80 column), PC60 the 'HW' path (PC60 column).
"""
from __future__ import annotations

from functools import lru_cache

from calcs.laminate.clt import Ply
from calcs.materials import ply_model as pm

# library fabric ID -> ply_model fabric code (ply_model.FABRICS reversed)
LIBRARY_FABRICS = {v: k for k, v in pm.FABRICS.items()}
CASES = pm.CASES


class NoAllowableError(ValueError):
    """Scenario temperature at/above the estimated wet Tg: matrix retention 0."""


@lru_cache(maxsize=1)
def _records():
    return pm.load_records()


def records() -> dict:
    return _records()


def scenario_conditions(scn: dict, recs: dict | None = None) -> dict:
    """Resolve a scenario definition to temperature (°C), moisture (%), post-cure
    and matrix retention."""
    recs = recs or records()
    temp = pm.val(recs, scn["temp_id"])
    mid = scn.get("moisture_id")
    moist = 0.0 if mid in (None, "", "dry") else pm.val(recs, mid)
    pc = scn.get("postcure", "PC80")
    if pc not in ("PC80", "PC60"):
        raise ValueError(f"postcure {pc!r} not supported (PC80 or PC60)")
    tg = pm.val(recs, f"MAT-LB2-TG-ONSET-{pc}")
    ret = pm.kd.chamis_hygrothermal_retention(tg, moist, temp, pm.val(recs, "MAT-WL-REF-TEMP"))
    return {"temp_c": temp, "moisture_pct": moist, "postcure": pc, "matrix_retention": ret}


@lru_cache(maxsize=256)
def _library_ply_cached(fabric_id: str, process: str, case: str, temp_id: str,
                        moisture_id, postcure: str) -> dict:
    recs = records()
    scn = {"temp_id": temp_id, "moisture_id": moisture_id, "postcure": postcure}
    cond = scenario_conditions(scn, recs)
    if cond["matrix_retention"] <= 0.0:
        raise NoAllowableError(
            f"scenario temp {cond['temp_c']} °C with moisture {cond['moisture_pct']} % is at or above the "
            f"estimated wet Tg ({postcure}); matrix retention 0: no properties")
    r = dict(recs)
    if postcure == "PC80":
        r[pm.HWR_TEMP_ID] = {"id": pm.HWR_TEMP_ID, "value": cond["temp_c"]}
        r[pm.HWR_MOISTURE_ID] = {"id": pm.HWR_MOISTURE_ID, "value": cond["moisture_pct"]}
        condition = "HWR"
    else:
        r["MAT-WL-HOTWET-TEMP"] = {"id": "MAT-WL-HOTWET-TEMP", "value": cond["temp_c"]}
        r["MAT-WL-HOTWET-MOISTURE"] = {"id": "MAT-WL-HOTWET-MOISTURE", "value": cond["moisture_pct"]}
        condition = "HW"
    fab = LIBRARY_FABRICS[fabric_id]
    out = pm.ply_case(r, fab, process, case, condition)
    out["condition"] = cond
    return out


def library_ply_props(fabric_id: str, scenario: dict, case: str = "low", process: str = "ST") -> dict:
    """Raw ply_model output dict for a library fabric ID (e.g. 'MAT-ECTW200')."""
    if fabric_id not in LIBRARY_FABRICS:
        raise KeyError(f"unknown library fabric {fabric_id!r}; known: {sorted(LIBRARY_FABRICS)}")
    if case not in CASES:
        raise ValueError(f"case must be one of {CASES}")
    return dict(_library_ply_cached(fabric_id, process, case, scenario["temp_id"],
                                    scenario.get("moisture_id"), scenario.get("postcure", "PC80")))


def library_ply(fabric_id: str, scenario: dict, case: str = "low", process: str = "ST") -> Ply:
    """Ply object (density converted g/cm³ -> g/mm³, consistency finding C-05)."""
    o = library_ply_props(fabric_id, scenario, case, process)
    kind = "FABRIC" if LIBRARY_FABRICS[fabric_id] == "TW" else "UD"
    return Ply(E1=o["E1"], E2=o["E2"], G12=o["G12"], nu12=o["nu12"], t=o["t_ply"], kind=kind,
               density=o["density"] * 1e-3, Xt=o["Xt"], Xc=o["Xc"], Yt=o["Yt"], Yc=o["Yc"], S12=o["S12"],
               name=f"{fabric_id}/{process}/{case}",
               meta={"library_id": fabric_id, "process": process, "case": case, "vf": o["vf"],
                     "void_pct": o["void_pct"], "matrix_retention": o["matrix_retention"],
                     "condition": o["condition"],
                     "source": f"calcs/materials/ply_model.py ply_case('{LIBRARY_FABRICS[fabric_id]}','{process}','{case}',...)"})


def explicit_ply(props: dict, name: str = "") -> Ply:
    """Ply from an explicit property dict (validation cases, other materials).
    Keys: E1, E2, G12, nu12, t, kind, density (g/mm³) and optional strengths."""
    keys = ("E1", "E2", "G12", "nu12", "t", "kind", "density", "Xt", "Xc", "Yt", "Yc", "S12")
    return Ply(**{k: props[k] for k in keys if k in props}, name=name)


def strain_limits(p: Ply, kdam: float, kfat: float, cap: float) -> dict:
    """Design strain limits (µε, ply axes) from a ply's property case.

    Formula of the requirement (TUBE-REQUIREMENTS.md §3.3, REQ-<build>-STRAIN-*):
      ε1 ult = min(cap, KDAM × X/E1) (tension and compression separately)
      γ12 ult = KDAM × S12/G12
      ε2 ult = KDAM × Y/E2 (UD); for fabric ε2 is a fibre direction and uses the ε1 limits
      fatigue = KFAT × ult.
    """
    if p.kind == "ISO" or p.Xt is None:
        raise ValueError("strain limits need a composite ply with strengths")
    lim = {"eps1_t_ult": min(cap, kdam * p.Xt / p.E1 * 1e6),
           "eps1_c_ult": min(cap, kdam * p.Xc / p.E1 * 1e6),
           "gamma12_ult": kdam * p.S12 / p.G12 * 1e6}
    if p.kind == "FABRIC":
        lim["eps2_t_ult"] = lim["eps1_t_ult"]
        lim["eps2_c_ult"] = lim["eps1_c_ult"]
    else:
        lim["eps2_t_ult"] = kdam * p.Yt / p.E2 * 1e6
        lim["eps2_c_ult"] = kdam * p.Yc / p.E2 * 1e6
    for k in list(lim):
        lim[k.replace("_ult", "_fat")] = kfat * lim[k]
    return lim
