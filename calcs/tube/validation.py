"""Validation helpers: commercial carbon tubes (library/benchmarks/carbon-tubes.yaml)
through our CLT/tube path with typical prepreg ply properties.

Frame-agnostic. Rock West does not publish its ply properties, so a typical
standard-modulus prepreg (reference record in calcs/laminate/tests/data) is used for
every UD ply; plies are given equal thickness = wall / n_plies; a '(0/90)f' twill ply
is modelled as two UD sub-plies at 0 and 90 each of half thickness (skill §1
alternative, no crimp knockdown); an E-glass scrim as an isotropic-in-plane fabric ply.
"""
from __future__ import annotations

from pathlib import Path

import yaml

from calcs.laminate import clt
from calcs.tube.section import build_section

ROOT = Path(__file__).resolve().parents[2]
REF_FILE = ROOT / "calcs" / "laminate" / "tests" / "data" / "reference-cases.yaml"
TUBES_FILE = ROOT / "library" / "benchmarks" / "carbon-tubes.yaml"


def references() -> dict:
    return {r["id"]: r for r in yaml.safe_load(REF_FILE.read_text())["records"]}


def rock_west_tubes() -> list:
    return yaml.safe_load(TUBES_FILE.read_text())["tubes"]


def _ply(rec, t, kind="UD"):
    return clt.Ply(E1=rec["E1"], E2=rec["E2"], G12=rec["G12"], nu12=rec["nu12"], t=t, kind=kind,
                   density=rec["density"])


def tube_plies(tube: dict, ud_ref: dict, glass_ref: dict):
    n = len(tube["layup"])
    t = tube["wall_mm"] / n
    plies, angles = [], []
    for e in tube["layup"]:
        if isinstance(e, (int, float)):
            plies.append(_ply(ud_ref, t)); angles.append(float(e))
        elif "twill" in str(e).lower():
            plies += [_ply(ud_ref, t / 2), _ply(ud_ref, t / 2)]; angles += [0.0, 90.0]
        elif "glass" in str(e).lower():
            plies.append(_ply(glass_ref, t, "FABRIC")); angles.append(0.0)
        else:
            raise ValueError(f"unknown layup entry {e!r}")
    return plies, angles


def compare(tube: dict, ud_ref: dict, glass_ref: dict) -> dict:
    plies, angles = tube_plies(tube, ud_ref, glass_ref)
    s = build_section({"shape": "round", "od": tube["id_mm"]}, plies, angles)
    out = {"id": tube["id"], "segment": tube["segment"], "layup": tube["layup"],
           "od_calc": s.outer["od"], "od_maker": tube["od_mm"],
           "Ex": s.eff["Ex"], "Ey": s.eff["Etheta"], "Gxy": s.eff["Gxtheta"],
           "EI_plywise_over_smeared": s.stiffness_detail["plywise"]["EIy"] / s.stiffness_detail["smeared"]["EIy"],
           "EI": s.EIy, "GJ": s.GJ, "EA": s.EA}
    clt_m = tube.get("clt_maker_mpa") or {}
    if not clt_m and tube.get("maker_tensile_modulus_mpa"):
        clt_m = {"Ex": tube["maker_tensile_modulus_mpa"]}
    for k in ("Ex", "Ey", "Gxy"):
        if k in clt_m:
            out[f"{k}_maker"] = clt_m[k]
            out[f"{k}_ratio"] = out[k] / clt_m[k]
    if tube.get("mass_g"):
        m = s.mass_per_mm * tube["length_mm"]
        out["mass_calc_g"] = m
        out["mass_maker_g"] = tube["mass_g"]
        out["mass_ratio"] = m / tube["mass_g"]
    return out


def all_comparisons() -> list:
    ref = references()
    ud, gl = ref["REF-PREPREG-AS4-3501-6"], ref["REF-EGLASS-WOVEN-SCRIM"]
    return [compare(t, ud, gl) for t in rock_west_tubes() if t.get("layup")]
