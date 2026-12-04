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
    """Minimal bundle with explicit ply sets under PC80/RT/low."""
    full = {m: {"available": True, **p} for m, p in props.items()}
    return {"defaults": {"postcure": "PC80", "condition": "RT", "case": "low", "designFactor": 1.0},
            "postcures": [{"id": "PC80", "available": True}, {"id": "RT-ONLY", "available": False, "reason": "x"}],
            "plyProps": {"PC80": {"RT": {"low": full}}},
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
    assert r["laminate"]["balanced"] and r["governing"]["Tcap"]["ply"] == 1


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
        assert e["provenance"]["tube"] == e["id"] and e["provenance"]["E"] == "D-016"
        for k in ("EI", "GJ", "EA", "massPerMetre", "My", "Ty", "Ny"):
            assert k in e
        assert e["discipline"] in (None, "road", "mtb")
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


def test_vectors_have_no_fragile_ties():
    tv = json.loads((ROOT / "app/data/test-vectors.json").read_text())
    for v in tv["vectors"]:
        assert v["fragileTie"] is False, v["id"]
