"""Integration tests: library records, generated results and sanity limits."""
import pytest
import yaml

from calcs.materials import generate_ply_estimates as gen
from calcs.materials import ply_model as pm

REQUIRED = ("id", "units", "status", "confidence", "source")
STATUSES = {"datasheet", "literature", "estimated", "measured", "assumed"}


@pytest.fixture(scope="module")
def recs():
    return pm.load_records()


@pytest.fixture(scope="module")
def res(recs):
    return pm.all_cases(recs)


def test_every_record_has_provenance():
    for name in pm.INPUT_FILES + ["forged-carbon-notes.yaml"]:
        data = yaml.safe_load((pm.MAT_DIR / name).read_text())
        items = data.get("records", []) + data.get("inputs", []) + data.get("results", [])
        assert items, name
        for r in items:
            for k in REQUIRED:
                assert k in r, f"{name}: {r.get('id')} missing {k}"
            assert r["status"] in STATUSES, r["id"]
            assert r["confidence"] in {"high", "medium", "low"}, r["id"]
            assert ("value" in r) or ("nominal" in r), r["id"]
            assert r["id"].startswith("MAT-"), r["id"]


def test_ids_unique_across_library():
    seen = set()
    for name in pm.INPUT_FILES + ["forged-carbon-notes.yaml"]:
        data = yaml.safe_load((pm.MAT_DIR / name).read_text())
        for r in data.get("records", []) + data.get("inputs", []) + data.get("results", []):
            assert r["id"] not in seen, r["id"]
            seen.add(r["id"])


def test_stored_results_match_code():
    """Reproducibility: the YAML results equal a fresh run of the generator."""
    stored = yaml.safe_load(pm.PLY_FILE.read_text())["results"]
    fresh = gen.build_results()
    assert stored == fresh


@pytest.mark.parametrize("key", ["E1", "E2", "G12", "Xt", "Xc", "Yt", "Yc", "S12"])
def test_cases_ordered(res, key):
    for k, cases in res.items():
        assert cases["low"][key] <= cases["nominal"][key] <= cases["high"][key], (k, key)


@pytest.mark.parametrize("key", ["E2", "G12", "Xc", "Yt", "Yc", "S12"])
def test_hot_wet_not_above_dry(res, key):
    for fab in pm.FABRICS:
        for proc in pm.PROCESSES:
            for c in pm.CASES:
                assert res[(fab, proc, "HW")][c][key] <= res[(fab, proc, "RTD")][c][key]


def test_shrink_tape_not_above_vacuum_nominal(res):
    for fab in pm.FABRICS:
        for key in ("E1", "Xt", "S12"):
            assert res[(fab, "ST", "RTD")]["nominal"][key] <= res[(fab, "VB", "RTD")]["nominal"][key]


def test_sanity_limits(res):
    for (fab, proc, cond), cases in res.items():
        for c, p in cases.items():
            assert p["E2"] <= p["E1"]
            assert p["G12"] < p["E2"] or fab == "TW"
            assert 0.15 < p["vf"] < 0.7
            assert 0.0 < p["nu12"] < 0.5
            assert 1.1 < p["density"] < 1.7
            assert p["Xc"] <= p["Xt"]
            if fab == "UD":
                assert 30000 < p["E1"] < 140000
                assert p["Yt"] < p["S12"] * 3
            else:
                # balanced fabric roughly half a UD ply at the same Vf
                assert 25000 < p["E1"] < 70000
                assert p["E1"] == p["E2"]


def test_twill_close_to_half_ud(recs):
    # twill E1 (before crimp) vs fibre-only rule of mixtures at the same Vf: about half,
    # plus a few % from matrix and the transverse sub-ply
    tw = pm.ply_case(recs, "TW", "ST", "nominal", "RTD")
    E1_ud = tw["vf"] * pm.val(recs, "MAT-ECTW200-FIBER-TENSILE-MODULUS")
    ratio = tw["E1"] / pm.val(recs, "MAT-WL-CRIMP-MODULUS-TW") / E1_ud
    assert 0.48 < ratio < 0.58


def test_hot_wet_uses_pc60_retention(recs, res):
    R = pm.hot_wet_retention(recs, "MAT-LB2-TG-ONSET-PC60")
    assert res[("UD", "ST", "HW")]["nominal"]["matrix_retention"] == pytest.approx(R)
    assert 0.0 < R < 1.0
