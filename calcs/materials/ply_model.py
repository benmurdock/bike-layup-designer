"""Assemble wet-layup ply property estimates from library records.

Reads records by ID from library/materials/*.yaml; never hard-codes material
numbers. Used by generate_ply_estimates.py and the tests.
"""
from __future__ import annotations

from pathlib import Path

import yaml

from calcs.materials import knockdowns as kd
from calcs.materials import micromechanics as mm

REPO_ROOT = Path(__file__).resolve().parents[2]
MAT_DIR = REPO_ROOT / "library" / "materials"
INPUT_FILES = ["lb2-resin.yaml", "ec-twill-200-3k.yaml", "totalboat-ud-9oz.yaml",
               "ply-estimates-wet-layup.yaml", "heat-effects.yaml"]
PLY_FILE = MAT_DIR / "ply-estimates-wet-layup.yaml"

CASES = ("low", "nominal", "high")
FABRICS = {"TW": "MAT-ECTW200", "UD": "MAT-TBUD94"}
PROCESSES = {"ST": ("MAT-WL-VF-SHRINK", "MAT-WL-VOID-SHRINK"),
             "VB": ("MAT-WL-VF-VACUUM", "MAT-WL-VOID-VACUUM")}
CONDITIONS = ("RTD", "HW", "HWR")
# HWR (added R-004): hot/wet at the recommended riding design temperature
# MAT-HEAT-RIDE-DESIGN-TEMP-REC with design moisture MAT-HEAT-RESIN-MOISTURE-DESIGN,
# using the LB2 PC80 column (the post-cure made mandatory by D-017).
HWR_TEMP_ID = "MAT-HEAT-RIDE-DESIGN-TEMP-REC"
HWR_MOISTURE_ID = "MAT-HEAT-RESIN-MOISTURE-DESIGN"


def load_records(mat_dir: Path = MAT_DIR) -> dict:
    recs: dict = {}
    for name in INPUT_FILES:
        data = yaml.safe_load((mat_dir / name).read_text())
        items = data.get("records", []) if name != "ply-estimates-wet-layup.yaml" else data.get("inputs", [])
        # heat-effects.yaml: only hand-entered 'records' are inputs; its 'results' are outputs.
        for r in items:
            if r["id"] in recs:
                raise ValueError(f"duplicate id {r['id']}")
            recs[r["id"]] = r
    return recs


def val(recs: dict, rid: str):
    r = recs[rid]
    return r["value"] if "value" in r else r["nominal"]


def pick(recs: dict, rid: str, case: str, favourable: str = "high") -> float:
    """Value of a ranged input for a property case.

    favourable='high' means a larger input gives larger properties, so the low
    property case takes the record's 'low'. favourable='low' reverses that
    (e.g. voids, misalignment, weft fraction).
    """
    r = recs[rid]
    if "low" not in r:
        return r["value"]
    if case == "nominal":
        return r["nominal"]
    if favourable == "high":
        return r[case]
    return r["high"] if case == "low" else r["low"]


def matrix_props(recs: dict, condition: str) -> dict:
    """LB2 matrix properties for the chosen post-cure column and condition."""
    pc = "PC80" if condition == "HWR" else "PC60"
    Em = val(recs, f"MAT-LB2-TENSILE-MODULUS-{pc}")
    num = recs["MAT-LB2-POISSON"]["nominal"]
    R = 1.0
    if condition == "HW":
        R = hot_wet_retention(recs, "MAT-LB2-TG-ONSET-PC60")
    elif condition == "HWR":
        R = kd.chamis_hygrothermal_retention(
            val(recs, "MAT-LB2-TG-ONSET-PC80"), val(recs, HWR_MOISTURE_ID),
            val(recs, HWR_TEMP_ID), val(recs, "MAT-WL-REF-TEMP"))
    return {
        "Em": Em * R,
        "num": num,
        "Gm": mm.shear_modulus_isotropic(Em, num) * R,
        "Smt": val(recs, f"MAT-LB2-TENSILE-STRENGTH-{pc}") * R,
        "Smc": val(recs, f"MAT-LB2-COMP-STRENGTH-{pc}") * R,
        "Sms": val(recs, f"MAT-LB2-SHEAR-STRENGTH-{pc}") * R,
        "retention": R,
    }


def hot_wet_retention(recs: dict, tg_id: str, temp_c: float | None = None) -> float:
    t = val(recs, "MAT-WL-HOTWET-TEMP") if temp_c is None else temp_c
    return kd.chamis_hygrothermal_retention(
        val(recs, tg_id), val(recs, "MAT-WL-HOTWET-MOISTURE"), t, val(recs, "MAT-WL-REF-TEMP"))


def ply_case(recs: dict, fabric: str, process: str, case: str, condition: str) -> dict:
    """All ply properties for one fabric / process / case / condition."""
    p = FABRICS[fabric]
    vf_id, void_id = PROCESSES[process]
    m = matrix_props(recs, condition)

    vf = pick(recs, vf_id, case, "high")
    void_pct = pick(recs, void_id, case, "low")
    vm = 1.0 - vf - void_pct / 100.0

    Ef1 = val(recs, f"{p}-FIBER-TENSILE-MODULUS") * pick(recs, "MAT-WL-FIBER-MODULUS-FACTOR", case)
    sfac_id = "MAT-WL-FIBER-STRENGTH-FACTOR-TW" if fabric == "TW" else "MAT-WL-FIBER-STRENGTH-FACTOR-UD"
    Xf = val(recs, f"{p}-FIBER-TENSILE-STRENGTH") * pick(recs, sfac_id, case)
    Ef2 = val(recs, f"{p}-FIBER-TRANSVERSE-MODULUS")
    Gf12 = val(recs, f"{p}-FIBER-SHEAR-MODULUS")
    nuf = val(recs, f"{p}-FIBER-POISSON")
    rho_f = recs[f"{p}-FIBER-DENSITY"]["nominal"]
    # D-014: heavier resin for the low case (conservative mass), lighter for high.
    rho_m = pick(recs, "MAT-LB2-DENSITY-CURED", case, "low")
    areal = val(recs, f"{p}-AREAL-WEIGHT")

    if fabric == "UD":
        w = pick(recs, "MAT-WL-UD-OFFAXIS-FRACTION", case, "low")
        effE = pick(recs, "MAT-WL-E1-EFFICIENCY-UD", case)
        phi0 = pick(recs, "MAT-WL-MISALIGNMENT-UD", case, "low")
    else:
        w = 0.0
        effE = 1.0
        phi0 = pick(recs, "MAT-WL-MISALIGNMENT-TW", case, "low")

    # --- UD (sub-)ply stiffness -------------------------------------------
    E1 = effE * (vf * (1.0 - w) * Ef1 + vm * m["Em"])
    vmod = kd.void_modulus_factor(void_pct, val(recs, "MAT-WL-VOID-MODULUS-COEFF"))
    E2_ch = mm.chamis_transverse_modulus(Ef2, m["Em"], vf)
    E2_ht = mm.halpin_tsai(Ef2, m["Em"], vf, mm.hewitt_malherbe_xi(vf, 2.0))
    G12_ch = mm.chamis_shear_modulus(Gf12, m["Gm"], vf)
    G12_ht = mm.halpin_tsai(Gf12, m["Gm"], vf, mm.hewitt_malherbe_xi(vf, 1.0))
    # D-014: the lower of the two published models.
    E2 = min(E2_ch, E2_ht) * vmod
    G12 = min(G12_ch, G12_ht) * vmod
    nu12 = mm.rule_of_mixtures(nuf, m["num"], vf)

    # --- UD (sub-)ply strength --------------------------------------------
    rate = val(recs, "MAT-WL-VOID-STRENGTH-RATE")
    jw = kd.judd_wright_factor(void_pct, rate)
    jw_f = kd.judd_wright_factor(void_pct, rate, scale=val(recs, "MAT-WL-VOID-FIBER-STRENGTH-RATE-FACTOR"))
    model = pick(recs, "MAT-WL-MATRIX-STRENGTH-MODEL-FACTOR", case)
    S12 = mm.chamis_matrix_strength_factor(Gf12, m["Gm"], vf) * m["Sms"] * model * jw
    Yt = mm.chamis_matrix_strength_factor(Ef2, m["Em"], vf) * m["Smt"] * model * jw
    Yc = mm.chamis_matrix_strength_factor(Ef2, m["Em"], vf) * m["Smc"] * model * jw
    kt = pick(recs, "MAT-WL-XT-EFFICIENCY", case)
    Xt = kt * vf * (1.0 - w) * Xf * jw_f
    Xc_kink = mm.kink_band_compressive_strength(G12, S12, phi0) if S12 > 0 else 0.0
    Xc = min(Xc_kink, Xt)  # D-014: never take compression above tension

    out = {"vf": vf, "void_pct": void_pct, "matrix_retention": m["retention"],
           "E2_chamis": E2_ch * vmod, "E2_halpin_tsai": E2_ht * vmod,
           "G12_chamis": G12_ch * vmod, "G12_halpin_tsai": G12_ht * vmod}

    if fabric == "UD":
        out.update(E1=E1, E2=E2, G12=G12, nu12=nu12, Xt=Xt, Xc=Xc, Yt=Yt, Yc=Yc, S12=S12)
    else:
        cp = mm.crossply_inplane(E1, E2, G12, nu12)
        kE = pick(recs, "MAT-WL-CRIMP-MODULUS-TW", case)
        kT = pick(recs, "MAT-WL-CRIMP-TENSION-TW", case)
        kC = pick(recs, "MAT-WL-CRIMP-COMPRESSION-TW", case)
        Ef = cp["E"] * kE
        Xt_f = cp["E"] * (Xt / E1) * kT
        Xc_f = cp["E"] * (Xc / E1) * kC
        out.update(E1=Ef, E2=Ef, G12=G12, nu12=cp["nu"], Xt=Xt_f, Xc=Xc_f,
                   Yt=Xt_f, Yc=Xc_f, S12=S12)

    out["t_ply"] = mm.ply_thickness(areal, rho_f, vf)
    out["density"] = mm.ply_density(vf, void_pct / 100.0, rho_f, rho_m)
    out["eps1t_ue"] = out["Xt"] / out["E1"] * 1e6
    out["eps1c_ue"] = out["Xc"] / out["E1"] * 1e6
    return out


def all_cases(recs: dict) -> dict:
    res = {}
    for fab in FABRICS:
        for proc in PROCESSES:
            for cond in CONDITIONS:
                res[(fab, proc, cond)] = {c: ply_case(recs, fab, proc, c, cond) for c in CASES}
    return res
