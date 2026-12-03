"""Regenerate the 'results' section of library/materials/ply-estimates-wet-layup.yaml.

Usage (from repository root):  python3 calcs/materials/generate_ply_estimates.py
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import yaml

from calcs.materials import knockdowns as kd
from calcs.materials import micromechanics as mm
from calcs.materials import ply_model as pm

SCRIPT = "calcs/materials/generate_ply_estimates.py"

PROPS = [
    # key, quantity, units, sig figs
    ("E1", "ply modulus, fibre (1) direction", "MPa", 4),
    ("E2", "ply modulus, transverse (2) direction", "MPa", 4),
    ("G12", "ply in-plane shear modulus", "MPa", 4),
    ("nu12", "ply major Poisson's ratio", "-", 3),
    ("t_ply", "cured ply thickness", "mm", 3),
    ("density", "cured ply density", "g/cm³", 3),
    ("Xt", "tensile strength, 1 direction", "MPa", 3),
    ("Xc", "compressive strength, 1 direction", "MPa", 3),
    ("Yt", "tensile strength, 2 direction", "MPa", 3),
    ("Yc", "compressive strength, 2 direction", "MPa", 3),
    ("S12", "in-plane shear strength", "MPa", 3),
    ("eps1t_ue", "failure strain, 1-direction tension (Xt/E1)", "µε", 3),
    ("eps1c_ue", "failure strain, 1-direction compression (Xc/E1)", "µε", 3),
]
PROP_ID = {"E1": "E1", "E2": "E2", "G12": "G12", "nu12": "NU12", "t_ply": "T-PLY",
           "density": "DENSITY", "Xt": "XT", "Xc": "XC", "Yt": "YT", "Yc": "YC",
           "S12": "S12", "eps1t_ue": "EPS1T", "eps1c_ue": "EPS1C"}
STIFFNESS = {"E1", "E2", "G12", "nu12", "t_ply", "density"}

FABRIC_TEXT = {"TW": "2x2 twill fabric ply (MAT-ECTW200-*), modelled as one balanced fabric ply",
               "UD": "UD ply (MAT-TBUD94-*)"}
PROCESS_TEXT = {"ST": "wet layup, heat-shrink tape compaction (NOMINAL PROCESS)",
                "VB": "wet layup, vacuum bag (SECONDARY COMPARISON ONLY - not the owner's process)"}
COND_TEXT = {"RTD": "room temperature, dry (reference MAT-WL-REF-TEMP)",
             "HW": "hot/wet: MAT-WL-HOTWET-TEMP with MAT-WL-HOTWET-MOISTURE resin moisture",
             "HWR": ("hot/wet riding case (R-004): MAT-HEAT-RIDE-DESIGN-TEMP-REC with MAT-HEAT-RESIN-MOISTURE-DESIGN "
                     "resin moisture")}


def sig(x: float, n: int) -> float:
    if x == 0 or not math.isfinite(x):
        return float(x)
    d = n - int(math.floor(math.log10(abs(x)))) - 1
    return float(round(x, d))


def ply_records(res: dict) -> list:
    out = []
    for (fab, proc, cond), cases in res.items():
        vf_id, void_id = pm.PROCESSES[proc]
        for key, qty, units, n in PROPS:
            vals = {c: sig(cases[c][key], n) for c in pm.CASES}
            ordered = vals["low"] <= vals["nominal"] <= vals["high"]
            rec = {
                "id": f"MAT-PLY-{fab}-{proc}-{cond}-{PROP_ID[key]}",
                "quantity": f"{qty}; {FABRIC_TEXT[fab]}; {PROCESS_TEXT[proc]}",
            }
            if ordered:
                rec.update(low=vals["low"], nominal=vals["nominal"], high=vals["high"])
            else:
                rec.update(low=min(vals.values()), nominal=vals["nominal"], high=max(vals.values()),
                           by_case={"low_property_case": vals["low"], "nominal": vals["nominal"],
                                    "high_property_case": vals["high"]})
            conf = "low"
            if key in STIFFNESS and proc == "VB":
                conf = "medium"
            rec.update({
                "units": units,
                "status": "estimated",
                "confidence": conf,
                "conditions": (f"{COND_TEXT[cond]}; post-cure basis MAT-WL-RESIN-BASIS" if cond != "HWR" else
                               f"{COND_TEXT[cond]}; post-cure basis LB2 PC80 (MAT-LB2-*-PC80, Tg MAT-LB2-TG-ONSET-PC80), per D-017"),
                "source": f"calc: {SCRIPT} -> calcs/materials/ply_model.py ply_case('{fab}','{proc}',case,'{cond}')",
                "basis": (f"Vf {vf_id} and voids {void_id} "
                          f"(Vf used low/nom/high = {sig(cases['low']['vf'],3)}/{sig(cases['nominal']['vf'],3)}/{sig(cases['high']['vf'],3)}; "
                          f"voids % = {sig(cases['low']['void_pct'],3)}/{sig(cases['nominal']['void_pct'],3)}/{sig(cases['high']['void_pct'],3)}); "
                          "see METHOD.md section for this property"),
            })
            if key in ("E2", "G12"):
                rec["notes"] = ("D-014: lower of Chamis and Halpin-Tsai (Hewitt-Malherbe ξ). Nominal-case values: "
                                f"Chamis {sig(cases['nominal'][key + '_chamis'], 4)}, "
                                f"Halpin-Tsai {sig(cases['nominal'][key + '_halpin_tsai'], 4)} MPa.")
                if fab == "TW" and key == "E2":
                    rec["notes"] += " For the twill the E2 record equals E1 (balanced fabric); the sub-ply E2 enters through the cross-ply calculation."
            if key in ("t_ply", "density", "nu12") or not ordered:
                rec.setdefault("notes", "")
                rec["notes"] = (rec["notes"] + " Use by_case values together with the other properties of the same case; "
                                "low Vf gives a thicker, lighter ply.").strip() if not ordered else rec["notes"]
            if cond == "HW":
                rec.setdefault("notes", "")
                rec["notes"] = (rec["notes"] + f" Matrix retention factor applied: {sig(cases['nominal']['matrix_retention'], 3)} "
                                "(MAT-LB2-HW-RETENTION-PC60).").strip()
            if cond == "HWR":
                rec.setdefault("notes", "")
                rec["notes"] = (rec["notes"] + f" Matrix retention factor applied: {sig(cases['nominal']['matrix_retention'], 3)} "
                                "(MAT-HEAT-LB2-RETENTION-RIDE-PC80-DESIGN). The riding temperature is ABOVE the material operating "
                                "limit MAT-HEAT-LB2-MOL-PC80-DESIGN, so the Chamis retention is an extrapolation; "
                                "see library/materials/HEAT.md (scenario output, D-020).").strip()
            out.append(rec)
    return out


def check_records(recs: dict) -> list:
    out = []
    p = "MAT-ECTW200"
    tex = mm.tow_linear_density_tex(pm.val(recs, f"{p}-AREAL-WEIGHT"), pm.val(recs, f"{p}-ENDS"), pm.val(recs, f"{p}-PICKS"))
    out.append({"id": "MAT-ECTW200-TOW-TEX-IMPLIED", "quantity": "tow linear density implied by areal weight and ends/picks",
                "value": sig(tex, 3), "units": "tex (g/km)", "status": "estimated", "confidence": "high",
                "source": f"calc: {SCRIPT} using MAT-ECTW200-AREAL-WEIGHT, -ENDS, -PICKS",
                "notes": "Consistent with a 3k standard-modulus tow (Toray T300 3K is 198 tex), which supports reading 'Ends 5 cm' as 5 per cm."})
    rho = recs[f"{p}-FIBER-DENSITY"]
    vfs = [mm.vf_from_thickness(pm.val(recs, f"{p}-AREAL-WEIGHT"), rho[k], pm.val(recs, f"{p}-THICKNESS")) for k in ("high", "nominal", "low")]
    out.append({"id": "MAT-ECTW200-VF-IMPLIED-BY-THICKNESS", "quantity": "Vf implied if MAT-ECTW200-THICKNESS were a cured ply thickness",
                "low": sig(vfs[0], 3), "nominal": sig(vfs[1], 3), "high": sig(vfs[2], 3), "units": "-",
                "status": "estimated", "confidence": "low",
                "source": f"calc: {SCRIPT} micromechanics.vf_from_thickness with MAT-ECTW200-AREAL-WEIGHT, -FIBER-DENSITY, -THICKNESS",
                "notes": "Cross-check only. The basis of the supplier's thickness is unknown."})
    a_pp = pm.val(recs, "MAT-LIT-T300-2500-XT") / (pm.val(recs, "MAT-LIT-T300-2500-VF") * pm.val(recs, "MAT-LIT-T300-FIBER-STRENGTH"))
    a_wl = pm.val(recs, "MAT-LIT-ABDUROHMAN-VB-XT") / (pm.val(recs, "MAT-LIT-ABDUROHMAN-VB-VF") * pm.val(recs, "MAT-LIT-T300-FIBER-STRENGTH"))
    out.append({"id": "MAT-WL-XT-EFFICIENCY-ANCHOR-PREPREG", "quantity": "Xt translation efficiency of Toray T300/#2500 prepreg",
                "value": sig(a_pp, 3), "units": "-", "status": "estimated", "confidence": "high",
                "source": f"calc: {SCRIPT} from MAT-LIT-T300-2500-XT, -VF, MAT-LIT-T300-FIBER-STRENGTH"})
    out.append({"id": "MAT-WL-XT-EFFICIENCY-ANCHOR-WETLAYUP", "quantity": "Xt translation efficiency of wet-layup vacuum-bag T300 UD (Abdurohman et al. 2026)",
                "value": sig(a_wl, 3), "units": "-", "status": "estimated", "confidence": "medium",
                "source": f"calc: {SCRIPT} from MAT-LIT-ABDUROHMAN-VB-XT, -VF, MAT-LIT-T300-FIBER-STRENGTH",
                "notes": "Assumes the paper's 'T300' fibre has the Toray T300 strength."})
    rom = pm.val(recs, "MAT-LIT-T300-2500-E1") / (pm.val(recs, "MAT-LIT-T300-2500-VF") * pm.val(recs, "MAT-LIT-T300-FIBER-MODULUS"))
    out.append({"id": "MAT-WL-E1-ROM-CHECK-PREPREG", "quantity": "Toray T300/#2500 measured E1 divided by fibre-only rule of mixtures",
                "value": sig(rom, 3), "units": "-", "status": "estimated", "confidence": "high",
                "source": f"calc: {SCRIPT} from MAT-LIT-T300-2500-E1, -VF, MAT-LIT-T300-FIBER-MODULUS",
                "notes": "Matrix adds about 1 %. Confirms the rule of mixtures for well-aligned fibre."})

    M = pm.val(recs, "MAT-WL-HOTWET-MOISTURE")
    T = pm.val(recs, "MAT-WL-HOTWET-TEMP")
    for pc in ("PC40", "PC60", "PC80"):
        tg = pm.val(recs, f"MAT-LB2-TG-ONSET-{pc}")
        tgw = kd.chamis_wet_tg_c(tg, M)
        out.append({"id": f"MAT-LB2-TG-WET-{pc}", "quantity": f"estimated wet Tg onset, LB2 post-cure {pc}",
                    "value": sig(tgw, 3), "units": "°C", "status": "estimated", "confidence": "low",
                    "conditions": "resin moisture MAT-WL-HOTWET-MOISTURE",
                    "source": f"calc: {SCRIPT} knockdowns.chamis_wet_tg_c(MAT-LB2-TG-ONSET-{pc}, MAT-WL-HOTWET-MOISTURE)",
                    "notes": "Chamis wet-Tg formula (evaluated in °F). No LB2 moisture data."})
        out.append({"id": f"MAT-LB2-MOL-{pc}", "quantity": f"material operating limit (wet Tg - 28 °C), LB2 post-cure {pc}",
                    "value": sig(kd.material_operating_limit_c(tgw), 3), "units": "°C", "status": "estimated", "confidence": "low",
                    "source": f"calc: {SCRIPT} from MAT-LB2-TG-WET-{pc}; 28 °C margin per CompositesWorld 'Environmental testing of composites' (https://compositesworld.com/articles/environmental-testing-of-composites, retrieved 2026-12-02)",
                    "notes": "Compare with MAT-WL-HOTWET-TEMP and with the sun/car temperatures in its source. ESCALATION."})
        table = {f"{t:.0f} °C": sig(kd.chamis_hygrothermal_retention(tg, M, t, pm.val(recs, 'MAT-WL-REF-TEMP')), 3)
                 for t in (40.0, 50.0, 60.0, 70.0, 80.0)}
        out.append({"id": f"MAT-LB2-HW-RETENTION-{pc}",
                    "quantity": f"matrix property retention factor at MAT-WL-HOTWET-TEMP, LB2 post-cure {pc}",
                    "value": sig(kd.chamis_hygrothermal_retention(tg, M, T, pm.val(recs, 'MAT-WL-REF-TEMP')), 3),
                    "units": "-", "status": "estimated", "confidence": "low",
                    "source": f"calc: {SCRIPT} knockdowns.chamis_hygrothermal_retention(MAT-LB2-TG-ONSET-{pc}, MAT-WL-HOTWET-MOISTURE, MAT-WL-HOTWET-TEMP, MAT-WL-REF-TEMP)",
                    "retention_by_temperature": table,
                    "notes": "Applied to resin modulus and strengths before micromechanics. 0 means at or above the estimated wet Tg."})

    F = pm.val(recs, "MAT-LIT-HISHRINK-FORCE")
    n = pm.val(recs, "MAT-WL-SHRINK-TAPE-LAYERS")
    patm = pm.val(recs, "MAT-LIT-ATMOSPHERIC-PRESSURE")
    for r in pm.val(recs, "MAT-WL-SHRINK-ILLUSTRATIVE-RADII"):
        p = kd.shrink_tape_pressure(F, n, r)
        out.append({"id": f"MAT-WL-SHRINK-PRESSURE-R{int(r)}",
                    "quantity": f"upper-bound shrink-tape consolidation pressure at outer radius {r:g} mm",
                    "value": sig(p, 3), "units": "MPa", "status": "estimated", "confidence": "low",
                    "source": f"calc: {SCRIPT} knockdowns.shrink_tape_pressure(MAT-LIT-HISHRINK-FORCE, MAT-WL-SHRINK-TAPE-LAYERS, radius)",
                    "notes": f"{sig(p / patm, 3)} x one atmosphere (MAT-LIT-ATMOSPHERIC-PRESSURE). Uses the tape's MAXIMUM shrink force, which needs full shrink temperature. Pressure from hand winding tension alone is not known."})
    return out


def build_results() -> list:
    recs = pm.load_records()
    return check_records(recs) + ply_records(pm.all_cases(recs))


def main() -> None:
    data = yaml.safe_load(pm.PLY_FILE.read_text())
    data["results_note"] = ("Generated. Do not edit by hand; change an input record and rerun the generator. "
                            "IDs: MAT-PLY-<TW|UD>-<ST|VB>-<RTD|HW>-<PROPERTY>. ST = shrink tape (nominal process), "
                            "VB = vacuum bag (secondary comparison only). Design checks use the LOW value of ST records "
                            "(owner rule D-014; CLAUDE.md safety stance).")
    data["results"] = build_results()
    pm.PLY_FILE.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True, width=120))
    print(f"wrote {len(data['results'])} result records to {pm.PLY_FILE}")


if __name__ == "__main__":
    main()
