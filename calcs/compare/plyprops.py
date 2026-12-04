"""Ply property sets for the comparison tool (docs/comparison-method.md, "Ply properties").

One set per material (TW, UD) x post-cure (PC40, PC60, PC80) x condition (RT, HOT) x
case (low, nominal, high). Frame-agnostic: every number comes from library records
via calcs/materials/ply_model.py (owned by the materials role, not edited here).

Post-cure column (resolves G1 open item 11, and VER-007 F1)
------------------------------------------------------------
`ply_model.matrix_props()` hard-wires the LB2 resin column to the condition:
RTD and HW use the PC60 column, HWR uses the PC80 column. Running RT through the HWR
path with retention 1.0 therefore gives RT properties on the PC80 column (Em 3050 MPa
instead of 3230 MPa), which is why the R-008 SC-RT ply had G12 and E2 about 5 % below
the library RTD records: not a retention effect, a resin-column effect.

Here every post-cure uses ITS OWN column through the RTD (RT) or HW (HOT) path. To do
that without editing ply_model, we pass ply_case() a shallow copy of the record dict
in which the PC60-column IDs it reads (MAT-LB2-{TENSILE-MODULUS, TENSILE-STRENGTH,
COMP-STRENGTH, SHEAR-STRENGTH, TG-ONSET}-PC60) hold the chosen post-cure's records,
and, for HOT, MAT-WL-HOTWET-TEMP / -MOISTURE hold the HOT condition's records. For PC60
RT this is the identity, so the result reproduces the MAT-PLY-*-ST-RTD-* records
(tested).
"""
from __future__ import annotations

from functools import lru_cache

from calcs.materials import knockdowns as kd
from calcs.materials import ply_model as pm

MATERIALS = {"TW": "MAT-ECTW200", "UD": "MAT-TBUD94"}   # == ply_model.FABRICS
PROCESS = "ST"   # heat-shrink tape compaction, the owner's process (D-009)
POSTCURES = ("PC40", "PC60", "PC80")
UNAVAILABLE_POSTCURES = {"RT-ONLY": "MAT-LB2-TG-ONSET-RT-ONLY"}
CASES = pm.CASES
# Condition definitions by record ID (contract: HOT = 60 °C frame, nominal moisture, R-004 model).
CONDITIONS = {
    "RT": {"label": "Room temperature, dry", "ply_model_condition": "RTD",
           "temp_id": "MAT-WL-REF-TEMP", "moisture_id": None},
    "HOT": {"label": "Hot day: frame at riding design temperature, nominal moisture",
            "ply_model_condition": "HW",
            "temp_id": "MAT-HEAT-RIDE-DESIGN-TEMP-REC", "moisture_id": "MAT-HEAT-RESIN-MOISTURE-NOMINAL"},
}
_COLUMN_QUANTITIES = ("TENSILE-MODULUS", "TENSILE-STRENGTH", "COMP-STRENGTH", "SHEAR-STRENGTH", "TG-ONSET")


@lru_cache(maxsize=1)
def records() -> dict:
    return pm.load_records()


def condition_state(postcure: str, condition: str) -> dict:
    """Temperature, moisture, Tg and Chamis matrix retention for a post-cure/condition."""
    recs = records()
    c = CONDITIONS[condition]
    temp = pm.val(recs, c["temp_id"])
    moist = 0.0 if c["moisture_id"] is None else pm.val(recs, c["moisture_id"])
    tg_id = f"MAT-LB2-TG-ONSET-{postcure}"
    tg = pm.val(recs, tg_id)
    ret = 1.0 if condition == "RT" else kd.chamis_hygrothermal_retention(tg, moist, temp, pm.val(recs, "MAT-WL-REF-TEMP"))
    return {"tempC": temp, "moisturePct": moist, "tgOnsetC": tg, "tgWetC": kd.chamis_wet_tg_c(tg, moist),
            "matrixRetention": ret, "ids": [c["temp_id"], c["moisture_id"], tg_id, "MAT-WL-REF-TEMP"]}


def _aliased_records(postcure: str, condition: str) -> dict:
    recs = records()
    r = dict(recs)
    for q in _COLUMN_QUANTITIES:
        src = recs[f"MAT-LB2-{q}-{postcure}"]
        r[f"MAT-LB2-{q}-PC60"] = {**src, "id": f"MAT-LB2-{q}-PC60", "aliased_from": src["id"]}
    if condition == "HOT":
        c = CONDITIONS[condition]
        r["MAT-WL-HOTWET-TEMP"] = {"id": "MAT-WL-HOTWET-TEMP", "value": pm.val(recs, c["temp_id"])}
        r["MAT-WL-HOTWET-MOISTURE"] = {"id": "MAT-WL-HOTWET-MOISTURE", "value": pm.val(recs, c["moisture_id"])}
    return r


def raw_ply_case(material: str, postcure: str, condition: str, case: str) -> dict:
    """ply_model.ply_case output for this post-cure column and condition (no checks)."""
    r = _aliased_records(postcure, condition)
    return pm.ply_case(r, material, PROCESS, case, CONDITIONS[condition]["ply_model_condition"])


def ply_set(material: str, postcure: str, condition: str, case: str) -> dict:
    """Contract ply property set: E1, E2, G12 (MPa), nu12, t (mm), rho (g/mm³), and
    allowable strains eps1t, eps1c, eps2t, eps2c, gamma12 (dimensionless, = strength ÷
    modulus). Returns {'available': False, 'reason': ...} if the matrix has no
    retention (condition at or above the estimated wet Tg)."""
    if material not in MATERIALS:
        raise KeyError(material)
    st = condition_state(postcure, condition)
    if st["matrixRetention"] <= 0.0:
        return {"available": False,
                "reason": (f"{condition} ({st['tempC']} °C, {st['moisturePct']} % resin moisture) is at or above the "
                           f"estimated wet Tg ({st['tgWetC']:.1f} °C) of LB2 after {postcure}: the resin has no "
                           f"usable stiffness or strength in this model")}
    o = raw_ply_case(material, postcure, condition, case)
    lib = MATERIALS[material]
    resin_ids = [f"MAT-LB2-{q}-{postcure}" for q in _COLUMN_QUANTITIES]
    return {
        "available": True,
        "E1": o["E1"], "E2": o["E2"], "G12": o["G12"], "nu12": o["nu12"],
        "t": o["t_ply"], "rho": o["density"] * 1e-3,  # g/cm³ -> g/mm³
        "eps1t": o["Xt"] / o["E1"], "eps1c": o["Xc"] / o["E1"],
        "eps2t": o["Yt"] / o["E2"], "eps2c": o["Yc"] / o["E2"],
        "gamma12": o["S12"] / o["G12"],
        "info": {"Xt": o["Xt"], "Xc": o["Xc"], "Yt": o["Yt"], "Yc": o["Yc"], "S12": o["S12"],
                 "vf": o["vf"], "voidPct": o["void_pct"], "matrixRetention": o["matrix_retention"]},
        "provenance": {
            "status": "estimated", "confidence": "low",
            "source": (f"calc: calcs/compare/plyprops.py -> calcs/materials/ply_model.py ply_case('{material}','{PROCESS}',"
                       f"'{case}','{CONDITIONS[condition]['ply_model_condition']}') on the LB2 {postcure} resin column"),
            "ids": list(dict.fromkeys([lib, f"{lib}-*", "MAT-WL-VF-SHRINK", "MAT-WL-VOID-SHRINK"] + resin_ids
                                      + [i for i in st["ids"] if i])),
        },
    }
