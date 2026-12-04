"""Tests for calcs/compare (docs/comparison-method.md reference implementation).

Hand-checkable cases use a synthetic bundle so the expected values follow from
textbook formulas; library-backed cases use the generated bundle.
"""
import copy
import json
import math
from pathlib import Path

import numpy as np
import pytest
import yaml

from calcs.compare import plyprops as pp
from calcs.compare.engine import DesignError, compare_design, steel_benchmark
from calcs.compare.make_bundle import build_bundle
from calcs.laminate import materials as lm

ROOT = Path(__file__).resolve().parents[3]
REF = {r["id"]: r for r in yaml.safe_load((ROOT / "calcs/laminate/tests/data/reference-cases.yaml").read_text())["records"]}


def rel(a, b):
    return abs(a - b) / abs(b)


def synthetic_bundle(props: dict, length=500.0) -> dict:
    """Minimal bundle with the same explicit ply sets in every case under PC80/RT."""
    full = {m: {"available": True, **p} for m, p in props.items()}
    return {"defaults": {"postcure": "PC80", "condition": "RT", "case": "low", "designFactor": 1.0},
            "postcures": [{"id": "PC80", "available": True}, {"id": "RT-ONLY", "available": False, "reason": "x"}],
            "plyProps": {"PC80": {"RT": {c: full for c in ("low", "nominal", "high")}}},
            "tubes": [{"id": t, "typicalLength": length} for t in ("TT", "DT", "ST", "HT", "CS", "SS")]}


STEEL = dict(E=210000.0, G=81000.0, sy=760.0, rho=7.85e-3)


def iso_props(E, G, sy, t, rho):
    nu = E / (2 * G) - 1
    return {"E1": E, "E2": E, "G12": G, "nu12": nu, "t": t, "rho": rho,
            "eps1t": sy / E, "eps1c": sy / E, "eps2t": sy / E, "eps2c": sy / E, "gamma12": sy / math.sqrt(3) / G}


@pytest.fixture(scope="module")
def bundle():
    return build_bundle("gravel-01")


# ------------------------------------------------------------------ hand-checkable
def test_isotropic_tube_reproduces_textbook_stiffness_and_yield():
    od, wall = 31.7, 0.9
    b = synthetic_bundle({"UD": iso_props(STEEL["E"], STEEL["G"], STEEL["sy"], wall, STEEL["rho"])})
    r = compare_design({"tube": "TT", "mandrelOD": od - 2 * wall, "plies": [{"material": "UD", "angle": 0}]}, b)
    ID = od - 2 * wall
    I = math.pi * (od ** 4 - ID ** 4) / 64
    A = math.pi * (od ** 2 - ID ** 2) / 4
    assert rel(r["laminate"]["Ex"], STEEL["E"]) < 1e-12
    assert rel(r["laminate"]["Gxtheta"], STEEL["G"]) < 1e-12
    assert rel(r["stiffness"]["EI"], STEEL["E"] * I) < 1e-12
    assert rel(r["stiffness"]["GJ"], STEEL["G"] * 2 * I) < 1e-12
    assert rel(r["stiffness"]["EA"], STEEL["E"] * A) < 1e-12
    # thin-wall textbook approximation I ≈ π Rm³ t within 1 %
    assert rel(I, math.pi * ((od - wall) / 2) ** 3 * wall) < 0.01
    # max-strain on an isotropic ply = yield: M = σy I/R, T = τy J/R, N = σy A
    s = steel_benchmark({"od": od, "wall": wall, "E": STEEL["E"], "G": STEEL["G"], "density": STEEL["rho"],
                         "yield": STEEL["sy"]})
    assert rel(r["strength"]["M"], STEEL["sy"] * I / (od / 2)) < 1e-12
    assert rel(r["strength"]["M"], s["My"]) < 1e-12
    assert rel(r["strength"]["T"], s["Ty"]) < 1e-12
    assert rel(r["strength"]["Nt"], s["Ny"]) < 1e-12
    assert rel(r["strength"]["Nc"], s["Ny"]) < 1e-12
    assert rel(r["mass"]["massPerMetre"], s["massPerMetre"]) < 1e-12
    assert r["governing"]["Tcap"]["failureMode"] == "gamma12"
    assert r["governing"]["NcapT"]["failureMode"] == "eps1-tension"


def test_steel_benchmark_textbook_numbers():
    # 1 in x 0.035 in steel tube: textbook I = π(D⁴-d⁴)/64
    od, w = 25.4, 0.889
    s = steel_benchmark({"od": od, "wall": w, "E": 200000, "G": 80000, "density": 7.85e-3, "yield": 400})
    d = od - 2 * w
    assert s["I"] == pytest.approx(math.pi * (od ** 4 - d ** 4) / 64, rel=1e-12)
    assert s["Ty"] / s["My"] == pytest.approx(2 / math.sqrt(3), rel=1e-12)
    assert s["massPerMetre"] == pytest.approx(7.85e-3 * math.pi * (od ** 2 - d ** 2) / 4 * 1000, rel=1e-12)
    n = steel_benchmark({"od": od, "wall": w, "E": 200000, "G": 80000, "density": 7.85e-3, "yield": None})
    assert n["My"] is None and n["EI"] == s["EI"]


def test_zero_degree_tube_bending_capacity_is_eps1_EI_over_R(bundle):
    plies = [{"material": "UD", "angle": 0}] * 6
    r = compare_design({"tube": "DT", "mandrelOD": 35, "plies": plies, "designFactor": 1.0}, bundle)
    p = bundle["plyProps"]["PC80"]["RT"]["low"]["UD"]
    expected = min(p["eps1t"], p["eps1c"]) * r["stiffness"]["EI"] / r["section"]["R"]
    assert rel(r["strength"]["M"], expected) < 1e-12
    g = r["governing"]["Mcap"]
    # [0]n UD: hoop modulus is E2, so local buckling may govern; the strength value is still checked above
    if g["mode"] == "strength":
        assert g["failureMode"] == "eps1-compression" and g["side"] == "compression" and g["ply"] == 1
    assert rel(r["laminate"]["Gxtheta"], p["G12"]) < 1e-12   # skill §7 sanity: [0]n Gxθ = G12


def test_pm45_torque_capacity(bundle):
    plies = [{"material": "UD", "angle": 45}, {"material": "UD", "angle": -45}] * 2
    r = compare_design({"tube": "DT", "mandrelOD": 38, "plies": plies, "designFactor": 1.0}, bundle)
    p = bundle["plyProps"]["PC80"]["RT"]["low"]["UD"]
    gamma_allow = 2 * min(p["eps1t"], p["eps1c"], p["eps2t"], p["eps2c"])
    assert rel(r["strength"]["T"], gamma_allow * r["stiffness"]["GJ"] / r["section"]["R"]) < 1e-12
    # Gxθ of a balanced ±45 laminate = (Q11 + Q22 − 2 Q12)/4
    d = 1 - p["nu12"] ** 2 * p["E2"] / p["E1"]
    Q11, Q22, Q12 = p["E1"] / d, p["E2"] / d, p["nu12"] * p["E2"] / d
    assert rel(r["laminate"]["Gxtheta"], (Q11 + Q22 - 2 * Q12) / 4) < 1e-12
    assert r["laminate"]["balanced"]
    g = r["governing"]["Tcap"]   # thin ±45 UD walls may be governed by torsional buckling (v1.2)
    assert g["mode"] == "torsional-buckling" or g["ply"] == 1


def test_quasi_isotropic_matches_published_invariants():
    ref = REF["REF-TSAI-T300-5208-INVARIANTS"]
    i = ref["inputs"]
    props = {"E1": i["E1"], "E2": i["E2"], "G12": i["G12"], "nu12": i["nu12"], "t": 0.125, "rho": 1.6e-3,
             "eps1t": .01, "eps1c": .01, "eps2t": .01, "eps2c": .01, "gamma12": .01}
    b = synthetic_bundle({"UD": props})
    plies = [{"material": "UD", "angle": a} for a in (0, 45, -45, 90, 90, -45, 45, 0)]
    r = compare_design({"tube": "DT", "mandrelOD": 40, "plies": plies}, b)
    assert r["laminate"]["Ex"] == pytest.approx(ref["expected"]["Ex_quasi_isotropic"], rel=ref["tolerance_rel"])
    assert r["laminate"]["Gxtheta"] == pytest.approx(ref["expected"]["Gxy_quasi_isotropic"], rel=ref["tolerance_rel"])


def test_buckling_formula_by_hand():
    props = iso_props(70000, 26000, 300, 0.1, 2.7e-3)
    b = synthetic_bundle({"UD": props})
    r = compare_design({"tube": "DT", "mandrelOD": 50, "plies": [{"material": "UD", "angle": 0}]}, b)
    t, Rm = 0.1, (50.2 + 50) / 4
    phi = math.sqrt(Rm / t) / 16
    eps_b = (1 - 0.731 * (1 - math.exp(-phi))) * 0.6 * t / Rm
    eps_a = (1 - 0.901 * (1 - math.exp(-phi))) * 0.6 * t / Rm
    assert rel(r["buckling"]["Mcr"], eps_b * r["stiffness"]["EI"] / 25.1) < 1e-12
    assert rel(r["buckling"]["Ncr"], eps_a * r["stiffness"]["EA"]) < 1e-12
    # isotropic thin tube: buckling strain << yield strain, so buckling governs Mcap and NcapC
    assert r["governing"]["Mcap"]["mode"] == "local-buckling"
    assert rel(r["capacities"]["NcapC"], r["buckling"]["Ncr"]) < 1e-12


def test_mass_per_metre_multi_ply(bundle):
    plies = [{"material": "TW", "angle": 0}, {"material": "UD", "angle": 0}, {"material": "TW", "angle": 45}]
    r = compare_design({"tube": "TT", "mandrelOD": 30, "plies": plies, "length": 600}, bundle)
    P = bundle["plyProps"]["PC80"]["RT"]["low"]
    ri, m = 15.0, 0.0
    for p in plies:
        s = P[p["material"]]
        m += s["rho"] * math.pi * ((ri + s["t"]) ** 2 - ri ** 2); ri += s["t"]
    assert rel(r["mass"]["massPerMetre"], 1000 * m) < 1e-12
    assert rel(r["mass"]["mass"], 0.6 * 1000 * m) < 1e-12
    assert rel(r["section"]["OD"], 2 * ri) < 1e-12


def test_unbalanced_layup_coupling_and_sign(bundle):
    plies = [{"material": "UD", "angle": 30}] * 3
    r = compare_design({"tube": "CS", "mandrelOD": 20, "plies": plies}, bundle)
    assert not r["laminate"]["balanced"]
    assert any("unbalanced" in w for w in r["warnings"])
    rb = compare_design({"tube": "CS", "mandrelOD": 20, "plies": [{"material": "UD", "angle": -30}] * 3}, bundle)
    # mirror layup: same stiffness and capacities, opposite torque sign governs
    for k in ("EI", "GJ", "EA"):
        assert rel(r["stiffness"][k], rb["stiffness"][k]) < 1e-12
    assert rel(r["capacities"]["Tcap"], rb["capacities"]["Tcap"]) < 1e-12
    assert r["governing"]["Tcap"]["side"] != rb["governing"]["Tcap"]["side"]


def test_design_factor_divides_capacities(bundle):
    d = {"tube": "ST", "mandrelOD": 28, "plies": [{"material": "TW", "angle": 0}, {"material": "UD", "angle": 0},
                                                   {"material": "TW", "angle": 45}]}
    r1 = compare_design({**d, "designFactor": 1.0}, bundle)
    r2 = compare_design({**d, "designFactor": 2.0}, bundle)
    for k in r1["capacities"]:
        assert rel(r1["capacities"][k], 2 * r2["capacities"][k]) < 1e-12
    assert r1["stiffness"] == r2["stiffness"]


def test_defaults_and_errors(bundle):
    r = compare_design({"tube": "HT", "mandrelOD": 34, "plies": [{"material": "TW", "angle": 0}] * 4}, bundle)
    assert r["inputs"]["postcure"] == "PC80" and r["inputs"]["condition"] == "RT"
    assert r["inputs"]["case"] == "low" and r["inputs"]["designFactor"] == 1.5
    assert r["inputs"]["length"] == {t["id"]: t for t in bundle["tubes"]}["HT"]["typicalLength"]
    base = {"tube": "HT", "mandrelOD": 34, "plies": [{"material": "TW", "angle": 0}]}
    for bad in ({"postcure": "RT-ONLY"}, {"postcure": "PC40", "condition": "HOT"}, {"designFactor": 0.9},
                {"tube": "XX"}, {"plies": []}, {"case": "worst"}):
        with pytest.raises(DesignError):
            compare_design({**base, **bad}, bundle)


# ------------------------------------------------------------------ ply properties
def _rec_value(rec, case):
    if "by_case" in rec:
        return rec["by_case"][{"low": "low_property_case", "nominal": "nominal", "high": "high_property_case"}[case]]
    return rec[case]


@pytest.mark.parametrize("mat", ["TW", "UD"])
@pytest.mark.parametrize("case", ["low", "nominal", "high"])
def test_pc60_rt_reproduces_library_rtd_records(mat, case):
    """VER-007 F1: RT properties must come from the RTD path on the post-cure's own resin
    column. For PC60 this must reproduce MAT-PLY-<mat>-ST-RTD-* (rounded records)."""
    data = yaml.safe_load((ROOT / "library/materials/ply-estimates-wet-layup.yaml").read_text())
    recs = {r["id"]: r for r in data["results"]}
    o = pp.raw_ply_case(mat, "PC60", "RT", case)
    for prop, key, scale in (("E1", "E1", 1), ("E2", "E2", 1), ("G12", "G12", 1), ("NU12", "nu12", 1),
                             ("T-PLY", "t_ply", 1), ("DENSITY", "density", 1), ("XT", "Xt", 1),
                             ("XC", "Xc", 1), ("YT", "Yt", 1), ("YC", "Yc", 1), ("S12", "S12", 1)):
        rv = _rec_value(recs[f"MAT-PLY-{mat}-ST-RTD-{prop}"], case)
        assert o[key] * scale == pytest.approx(rv, rel=5e-3, abs=1e-3), (prop, o[key], rv)


def test_pc80_rt_uses_pc80_column_not_pc60():
    lo80 = pp.raw_ply_case("UD", "PC80", "RT", "low")
    lo60 = pp.raw_ply_case("UD", "PC60", "RT", "low")
    assert lo80["matrix_retention"] == 1.0
    assert lo80["G12"] < lo60["G12"]    # PC80 resin modulus is lower (MAT-LB2-TENSILE-MODULUS-PC80 < -PC60)


@pytest.mark.parametrize("pc", ["PC60", "PC80"])
def test_hot_matches_r008_scenario_path(pc):
    """HOT through this module == calcs/laminate/materials.py scenario path (same column, same retention)."""
    scn = {"temp_id": "MAT-HEAT-RIDE-DESIGN-TEMP-REC", "moisture_id": "MAT-HEAT-RESIN-MOISTURE-NOMINAL", "postcure": pc}
    for mat, lib in pp.MATERIALS.items():
        a = lm.library_ply_props(lib, scn, "low")
        b = pp.raw_ply_case(mat, pc, "HOT", "low")
        for k in ("E1", "E2", "G12", "nu12", "Xt", "Xc", "Yt", "Yc", "S12", "t_ply", "matrix_retention"):
            assert b[k] == pytest.approx(a[k], rel=1e-12), (pc, mat, k)


def test_ply_set_allowables_and_unavailable():
    s = pp.ply_set("TW", "PC80", "RT", "low")
    assert s["eps1t"] == pytest.approx(s["info"]["Xt"] / s["E1"]) and s["eps2t"] == s["eps1t"]
    assert s["E1"] == s["E2"]
    assert pp.ply_set("UD", "PC40", "HOT", "low")["available"] is False


# ------------------------------------------------------------------ bundle and vectors
def test_bundle_shape_size_and_provenance(bundle):
    js = json.dumps(bundle)
    assert len(js.encode()) < 200_000
    ids = {p["id"]: p for p in bundle["postcures"]}
    assert ids["RT-ONLY"]["available"] is False and "reason" in ids["RT-ONLY"]
    assert all(ids[p]["available"] for p in ("PC40", "PC60", "PC80"))
    assert {t["id"] for t in bundle["tubes"]} == {"TT", "DT", "ST", "HT", "CS", "SS"}
    for e in bundle["benchmarks"]:
        assert e["provenance"]["tube"] == e["id"] and e["provenance"]["E"] == "MAT-STEEL-TARGET-E"
        assert e["provenance"]["density"] == "MAT-STEEL-4130-DENSITY-LIT" and e["density"] == 0.0078
        assert e["E"] == 210000 and e["G"] == 81000
        for k in ("EI", "GJ", "EA", "massPerMetre", "My", "Ty", "Ny", "yieldEstimated", "era", "disciplines"):
            assert k in e
        assert set(e["disciplines"]) <= {"road", "mtb", "gravel"} and e["era"] in ("current", "historical")
        assert e["id"].startswith("BM-SRM-")
    for pc in ("PC60", "PC80"):
        for cond in ("RT", "HOT"):
            for case in ("low", "nominal", "high"):
                for m in ("TW", "UD"):
                    s = bundle["plyProps"][pc][cond][case][m]
                    assert s["available"] and s["provenance"]["ids"]
                    assert s["E2"] <= s["E1"]


def test_stored_bundle_and_vectors_are_current(bundle):
    """app/data files must match what the code produces now (rerun the generators if not)."""
    from calcs.compare.make_bundle import _clean
    from calcs.compare.make_vectors import vectors_from_designs, DESIGNS
    stored = json.loads((ROOT / "app/data/bundle.json").read_text())
    assert stored == json.loads(json.dumps(_clean(bundle)))
    tv = json.loads((ROOT / "app/data/test-vectors.json").read_text())
    assert len(tv["vectors"]) >= 40
    fresh = json.loads(json.dumps(_clean(vectors_from_designs(DESIGNS, stored))))
    assert tv["vectors"] == fresh["vectors"]


def test_vectors_cover_v11_features():
    tv = json.loads((ROOT / "app/data/test-vectors.json").read_text())
    V = tv["vectors"]
    assert any(v["expected"]["resolvedInputs"]["damageKnockdown"] < 1 for v in V)
    assert any(v["expected"]["governing"]["Mcap"].get("case") == "high"
               and v["expected"]["resolvedInputs"]["case"] == "low" for v in V)
    assert any(not v["expected"]["laminate"]["balanced"] for v in V)
    assert any(v["otherCondition"]["available"] is False for v in V)
    assert any(v["expected"]["governing"]["Tcap"]["mode"] == "torsional-buckling" for v in V)
    for v in V:
        oc = v["otherCondition"]
        assert oc["condition"] != v["expected"]["resolvedInputs"]["condition"]
        if oc["available"]:
            assert oc["expected"]["resolvedInputs"]["condition"] == oc["condition"]


def test_vectors_have_no_fragile_ties():
    tv = json.loads((ROOT / "app/data/test-vectors.json").read_text())
    for v in tv["vectors"]:
        assert v["fragileTie"] is False, v["id"]


# ------------------------------------------------------------------ v1.1 (D-024)
def test_ply_by_ply_stiffness_two_isotropic_materials_by_hand():
    """Same ν, different E: in-laminate Ex,k = E_k exactly, so EI = Σ E_k I_k (hand formula)."""
    E_a, E_b, nu = 200000.0, 70000.0, 0.3
    a = iso_props(E_a, E_a / (2 * (1 + nu)), 500, 0.5, 7.8e-3)
    b_ = iso_props(E_b, E_b / (2 * (1 + nu)), 300, 1.0, 2.7e-3)
    b = synthetic_bundle({"UD": a, "TW": b_})
    r = compare_design({"tube": "DT", "mandrelOD": 20, "plies": [{"material": "UD", "angle": 0},
                                                                   {"material": "TW", "angle": 0}]}, b)
    ring = lambda di, do: math.pi * (do ** 4 - di ** 4) / 64
    area = lambda di, do: math.pi * (do ** 2 - di ** 2) / 4
    EI = E_a * ring(20, 21) + E_b * ring(21, 23)
    EA = E_a * area(20, 21) + E_b * area(21, 23)
    GJ = 2 * (E_a / 2.6 * ring(20, 21) + E_b / 2.6 * ring(21, 23))
    assert rel(r["stiffness"]["EI"], EI) < 1e-12
    assert rel(r["stiffness"]["EA"], EA) < 1e-12
    assert rel(r["stiffness"]["GJ"], GJ) < 1e-12
    # smeared differs (stiff ply inside): Ex_smeared·I > EI here
    assert r["stiffnessSmeared"]["EI"] > r["stiffness"]["EI"]


def test_ply_by_ply_sums_match_A_matrix(bundle):
    """Σ Ex,k t_k = 1/a11 and Σ G_k t_k = 1/a66 (consistency of the ply moduli with the laminate)."""
    d = {"tube": "TT", "mandrelOD": 30, "plies": P_(("TW", 0), ("UD", 30), ("UD", 0), ("TW", 45))}
    r = compare_design(d, bundle)
    props = bundle["plyProps"]["PC80"]["RT"]["low"]
    ts = [props[p["material"]]["t"] for p in d["plies"]]
    lam = r["laminate"]
    assert rel(sum(e * t for e, t in zip(lam["plyEx"], ts)), lam["Ex"] * lam["t"]) < 1e-10
    assert rel(sum(g * t for g, t in zip(lam["plyG"], ts)), lam["Gxtheta"] * lam["t"]) < 1e-10


def P_(*pairs):
    return [{"material": m, "angle": a} for m, a in pairs]


def test_damage_knockdown_scales_strength_not_buckling(bundle):
    d = {"tube": "DT", "mandrelOD": 38, "plies": P_(("TW", 0), ("UD", 0), ("UD", 45), ("UD", -45), ("TW", 0))}
    r1 = compare_design(d, bundle)
    r2 = compare_design({**d, "damageKnockdown": 0.6}, bundle)
    for k in ("M", "T", "Nc", "Nt"):
        assert rel(r2["strength"][k], 0.6 * r1["strength"][k]) < 1e-12
    assert r2["buckling"]["Mcr"] == r1["buckling"]["Mcr"]
    assert r2["governing"]["Mcap"] == r1["governing"]["Mcap"]
    for bad in (0, -0.1, 1.01, True):
        with pytest.raises(DesignError):
            compare_design({**d, "damageKnockdown": bad}, bundle)


def test_buckling_uses_worst_case(bundle):
    d = {"tube": "DT", "mandrelOD": 70, "plies": P_(("UD", 0))}
    r = compare_design(d, bundle)          # case low selected
    per = {c: compare_design({**d, "case": c}, bundle) for c in ("low", "nominal", "high")}
    own = {c: per[c]["buckling"]["byCase"][c]["Mcr"] for c in per}
    assert r["buckling"]["Mcr"] == min(own.values())
    assert r["buckling"]["McrCase"] == min(own, key=own.get) == "high"
    assert r["governing"]["Mcap"] == {"mode": "local-buckling", "case": "high"}
    # strength still from the selected (low) case
    assert r["strength"] == per["low"]["strength"]



# ------------------------------------------------------------------ v1.2 (D-025)
def test_wall_D_and_torsional_buckling_isotropic_textbook():
    """Isotropic long cylinder: τcr = kT·E/(3√2(1−ν²)^¾)·(t/Rm)^(3/2) (Timoshenko & Gere), D22 = Et³/12(1−ν²)."""
    E, nu, t, ID = 70000.0, 0.3, 0.3, 50.0
    b = synthetic_bundle({"UD": iso_props(E, E / (2 * (1 + nu)), 300, t, 2.7e-3)})
    r = compare_design({"tube": "DT", "mandrelOD": ID, "plies": [{"material": "UD", "angle": 0}]}, b)
    bk = r["buckling"]["byCase"]["low"]
    assert rel(bk["D22"], E * t ** 3 / (12 * (1 - nu ** 2))) < 1e-12
    Rm = (ID + t) / 2
    tau = 0.67 * E / (3 * math.sqrt(2) * (1 - nu ** 2) ** 0.75) * (t / Rm) ** 1.5
    assert rel(r["buckling"]["Tcr"], tau * t * 2 * math.pi * Rm ** 2) < 1e-12


def test_torsional_buckling_worst_case_and_label(bundle):
    d = {"tube": "DT", "mandrelOD": 30, "plies": P_(("UD", 0))}
    r = compare_design(d, bundle)
    tcr = {c: r["buckling"]["byCase"][c]["Tcr"] for c in ("low", "nominal", "high")}
    assert r["buckling"]["Tcr"] == min(tcr.values()) and r["buckling"]["TcrCase"] == min(tcr, key=tcr.get)
    assert r["governing"]["Tcap"] == {"mode": "torsional-buckling", "case": r["buckling"]["TcrCase"]}
    assert rel(r["capacities"]["Tcap"], r["buckling"]["Tcr"] / 1.5) < 1e-12
    # a thick balanced wall stays strength-governed in torsion
    r2 = compare_design({"tube": "DT", "mandrelOD": 38, "plies": P_(("TW", 0), ("UD", 45), ("UD", -45), ("UD", 0),
                                                                     ("UD", 0), ("UD", -45), ("UD", 45), ("TW", 0))},
                        bundle)
    assert r2["governing"]["Tcap"]["mode"] == "strength"


def _bm(bundle, bid):
    return next(e for e in bundle["benchmarks"] if e["id"] == bid)


def test_benchmark_yield_rule_and_sections(bundle):
    from calcs.compare import benchmarks as bmod
    recs = bmod.material_records(yaml.safe_load(bmod.SRM_FILE.read_text()))
    # yield record present
    e = _bm(bundle, "BM-SRM-COL-SLFL11600001")
    assert e["yield"] == recs["MAT-COLUMBUS-OMNICROM-YIELD"]["value"] and e["yieldEstimated"] is False
    # UTS only -> 0.95 x UTS, flagged
    e = _bm(bundle, "BM-SRM-REYNOLDS-531MAG-TT")
    assert e["yield"] == pytest.approx(0.95 * recs["MAT-REYNOLDS-531-UTS-1990"]["value"]) and e["yieldEstimated"]
    # neither -> no strength marks
    e = _bm(bundle, "BM-SRM-KAISEI-RH-SL-TT-254")
    assert e["yield"] is None and e["My"] is None and e["EI"] > 0
    # ref row: dimensions from metal-tubesets.yaml
    e = _bm(bundle, "BM-SRM-VELOSPEC-PRO-TT-318")
    assert (e["od"], e["wall"]) == (31.8, 0.6) and e["provenance"]["dimensions"] == "BM-VELOSPEC-PRO-TT-318x650"
    # OD + ID record
    e = _bm(bundle, "BM-SRM-BFD-CMHT3634-1000")
    assert e["wall"] == pytest.approx(1.2) and e["idMm"] == 34.0
    # tapered rows skipped with a reason; oval rows now included as ellipses
    sk = {s["id"]: s["reason"] for s in bundle["benchmarksSkipped"]}
    assert "tapered" in sk["BM-SRM-COL-CYRT18250"] and "BM-SRM-COL-SLF114OV410" not in sk
    # multi-type tube is listed under both types
    assert _bm(bundle, "BM-SRM-VELOSPEC-ELITE-AH34080508-680")["tubeTypes"] == ["TT", "DT"]


def test_band_rules_synthetic():
    from calcs.compare.benchmarks import compute_bands

    def b(i, disc, era, EI, tt=("DT",)):
        return {"id": i, "tubeTypes": list(tt), "disciplines": disc, "era": era, "EI": EI, "GJ": None, "EA": 1,
                "massPerMetre": 1, "My": None, "Ty": None, "Ny": None}
    bms = [b("r1", ["road"], "current", 10), b("r2", ["road"], "current", 20), b("r3", ["road"], "historical", 1000),
           b("m1", ["mtb"], "current", 40), b("rm", ["road", "mtb"], "current", 30), b("g", ["gravel"], "current", 999),
           b("x", ["mtb"], "current", 100, tt=("TT", "DT"))]
    band = compute_bands(bms)["DT"]["EI"]
    # road current: 10, 20, 30 -> median 20; mtb current: 40, 30, 100 -> median 40
    assert (band["roadMedian"], band["mtbMedian"], band["middle"], band["low"], band["high"]) == (20, 40, 30, 20, 40)
    assert compute_bands(bms)["DT"]["GJ"]["available"] is False          # no values
    assert compute_bands(bms)["TT"]["EI"]["available"] is False          # no road TT
    even = compute_bands([b("a", ["road"], "current", 1), b("b", ["road"], "current", 3),
                          b("c", ["mtb"], "current", 5)])["DT"]["EI"]
    assert even["roadMedian"] == 2 and even["middle"] == 3.5


def test_bundle_bands_match_recomputation(bundle):
    """Independent recomputation of one band from the bundle's benchmark list."""
    import statistics as st
    for tt, m in (("DT", "EI"), ("TT", "My"), ("SS", "Ny")):
        road = [e[m] for e in bundle["benchmarks"] if tt in e["tubeTypes"] and e["era"] == "current"
                and "road" in e["disciplines"] and e[m] is not None]
        mtb = [e[m] for e in bundle["benchmarks"] if tt in e["tubeTypes"] and e["era"] == "current"
               and "mtb" in e["disciplines"] and e[m] is not None]
        assert bundle["bands"][tt][m]["middle"] == pytest.approx((st.median(road) + st.median(mtb)) / 2, rel=1e-12)


def test_band_ratios_in_output(bundle):
    r = compare_design({"tube": "DT", "mandrelOD": 38, "plies": P_(("TW", 0), ("UD", 0), ("TW", 0))}, bundle)
    band = bundle["bands"]["DT"]
    assert rel(r["bandRatios"]["EI"], r["stiffness"]["EI"] / band["EI"]["middle"]) < 1e-12
    assert rel(r["bandRatios"]["Mcap"], r["capacities"]["Mcap"] / band["My"]["middle"]) < 1e-12
    assert rel(r["bandRatios"]["massPerMetre"], r["mass"]["massPerMetre"] / band["massPerMetre"]["middle"]) < 1e-12
    rc = compare_design({"tube": "CS", "mandrelOD": 20, "plies": P_(("TW", 0), ("UD", 0))}, bundle)
    if not bundle["bands"]["CS"]["My"]["available"]:
        assert rc["bandRatios"]["Mcap"] is None


def test_kaisei_discipline_override(bundle):
    """D-025 addendum: Kaisei 'allroad/randonneur' road tags become gravel (marks, not band)."""
    ks = [e for e in bundle["benchmarks"] if e["id"].startswith("BM-SRM-KAISEI-RH-")]
    src_ids = [t["id"] for t in yaml.safe_load((ROOT / "library/benchmarks/steel-road-mtb.yaml").read_text())["tubes"]
               if t["id"].startswith("BM-SRM-KAISEI-RH-")]
    assert len(ks) == len(src_ids) > 0     # 6 in R-009's file (the CTO note said 8)
    for e in ks:
        assert e["disciplines"] == ["gravel"] and e["disciplineOverride"]["from"] == ["road"]
        assert "D-025" in e["disciplineOverride"]["reason"]
    for tt, bands in bundle["bands"].items():
        for m, b in bands.items():
            if b["available"]:
                assert not any(i.startswith("BM-SRM-KAISEI-RH-") for i in b["roadIds"] + b["mtbIds"])
    src = yaml.safe_load((ROOT / "library/benchmarks/steel-road-mtb.yaml").read_text())
    assert all(t["discipline"] == ["road"] for t in src["tubes"] if t["id"].startswith("BM-SRM-KAISEI-RH-"))


# ------------------------------------------------------------------ rework-3 (D-025 addenda 2-3, VER-008)
def test_ellipse_benchmark_reduces_to_round():
    from calcs.compare.benchmarks import ellipse_benchmark
    od, w, E, G, rho, sy = 25.4, 0.7, 210000.0, 81000.0, 7.8e-3, 700.0
    e = ellipse_benchmark(od, od, w, E, G, rho, sy)
    r = steel_benchmark({"od": od, "wall": w, "E": E, "G": G, "density": rho, "yield": sy})
    for k in ("EI", "EA", "massPerMetre", "My", "Ny"):
        assert e[k] == pytest.approx(r[k], rel=1e-5), k
    assert e["EIlateral"] == pytest.approx(e["EI"], rel=1e-6)
    assert e["Am"] == pytest.approx(math.pi * (od / 2 - w / 2) ** 2, rel=1e-12)
    # thin-wall Bredt vs exact round: GJ and Ty within the thin-wall error (~(t/D)²·few)
    assert e["GJ"] == pytest.approx(r["GJ"], rel=2e-3)
    assert e["Ty"] == pytest.approx(r["Ty"], rel=0.03)


def test_oval_stays_in_bundle(bundle):
    from calcs.sections.tube import elliptical_tube
    ov = [e for e in bundle["benchmarks"] if e["section"] == "ellipse"]
    assert {e["id"] for e in ov} >= {"BM-SRM-COL-SLF114OV410", "BM-SRM-COL-SLF114OV450SXDX",
                                      "BM-SRM-BFD-CMCS3018-0906NB", "BM-SRM-COL-SLF114OV425"}
    for e in ov:
        d = e["dims"]
        s = elliptical_tube(width=d["minor"], height=d["major"], wall=d["wall"])
        assert e["od"] is None and d["major"] > d["minor"]
        assert e["EI"] == pytest.approx(e["E"] * max(s.Iy, s.Iz), rel=1e-12)
        assert e["EIlateral"] == pytest.approx(e["E"] * min(s.Iy, s.Iz), rel=1e-12)
        assert e["GJ"] == pytest.approx(e["G"] * s.J, rel=1e-12)
        assert e["massPerMetre"] == pytest.approx(e["density"] * s.A * 1000, rel=1e-12)
        if e["yield"] is not None:
            assert e["My"] == pytest.approx(e["yield"] * max(s.Iy, s.Iz) / (d["major"] / 2), rel=1e-12)
    assert bundle["bands"]["CS"]["EI"]["available"] and bundle["bands"]["CS"]["My"]["available"]
    for e in bundle["benchmarks"]:
        if e["section"] == "round":
            assert e["EIlateral"] == e["EI"] and e["dims"] is None


def test_ver008_overrides_and_flags(bundle):
    e = _bm(bundle, "BM-SRM-BFD-CM4716-1000")
    assert e["disciplines"] == ["mtb"] and "VER-008" in e["disciplineOverride"]["reason"]
    for e in bundle["benchmarks"]:
        src = str(e["provenance"]["source"])
        expect = e["era"] == "current" and ("SRC-BFD-2018" in src or "SRC-CEEWAY-TUBES" in src)
        assert e["availabilityUnconfirmed"] is expect, e["id"]
        assert e["yieldLowConfidence"] is (e["yieldBasis"] == "MAT-STEEL-4130-TUBE-YIELD-LIT"), e["id"]
        assert e["era"] in ("current", "historical")
    assert any(e["availabilityUnconfirmed"] for e in bundle["benchmarks"])
    assert any(e["yieldLowConfidence"] for e in bundle["benchmarks"])


# ------------------------------------------------------------------ rework-4 (D-027): source links
def test_benchmark_links(bundle):
    cur = [e for e in bundle["benchmarks"] if e["era"] == "current"]
    assert cur and all(len(e["links"]) >= 1 for e in cur)
    for e in bundle["benchmarks"]:
        urls = [lk["url"] for lk in e["links"]]
        assert len(urls) == len(set(urls)), e["id"]                       # de-duplicated
        for lk in e["links"]:
            assert lk["url"].startswith("https://") and lk["label"] and " — " in lk["label"]
            assert set(lk) <= {"label", "url", "retrieved"}
        assert "Tube specs" in e["links"][0]["label"]                     # order: specs first
    s = bundle["linksSummary"]
    assert s["withNoLinks"] == [e["id"] for e in bundle["benchmarks"] if not e["links"]]
    # a ref row resolves its dimensions to the Columbus table and its label to the kit page
    e = _bm(bundle, "BM-SRM-COL-SLFI13635001")
    assert [lk["url"] for lk in e["links"]] == ["https://www.columbus1919.com/pages/tube-specifications",
                                                "https://metal-guru.com/products/columbus-life-road-kit",
                                                "https://www.columbus1919.com/wp-content/uploads/2023/06/ColumbusTubesetGuide.pdf"]
    # redirect source: the final URL is used
    e = _bm(bundle, "BM-SRM-BFD-CM28080508-600")
    assert e["links"][0]["url"].startswith("https://static1.squarespace.com/")


def test_url_extraction_rules():
    from calcs.compare.benchmarks import _url_of
    assert _url_of("x https://a.example/p (retrieved 2026-01-01)") == "https://a.example/p"
    assert _url_of("A, https://short.example/x -> https://final.example/y.pdf (retrieved d)") == "https://final.example/y.pdf"
    assert _url_of("printed catalogue, no web copy") is None
    assert _url_of("http://insecure.example/") is None
