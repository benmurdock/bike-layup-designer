"""Tests for the R-006 alternative-resin records and heat checks."""
import pytest
import yaml

from calcs.materials import generate_resin_options as gro
from calcs.materials import knockdowns as kd

REQUIRED = {"id", "quantity", "units", "status", "confidence", "source"}
STATUSES = {"datasheet", "literature", "estimated", "measured", "assumed"}


@pytest.fixture(scope="module")
def data():
    return yaml.safe_load(gro.RESIN_FILE.read_text())


@pytest.fixture(scope="module")
def results(data):
    return {r["id"]: r["result"] for r in data["results"]}


def test_stored_results_match_code(data):
    assert data["results"] == gro.build_results()


def test_record_shape(data):
    ids = set()
    for s in data["systems"]:
        assert {"system_id", "product", "manufacturer", "documents", "records"} <= set(s)
        for r in s["records"]:
            assert REQUIRED <= set(r), r["id"]
            assert r["status"] in STATUSES
            assert "value" in r or "nominal" in r
            assert r["id"] not in ids
            ids.add(r["id"])
            # ranged datasheet values: value is the low end unless notes say otherwise (D-014)
            if "low" in r and "high" in r and isinstance(r["value"], (int, float)):
                assert r["value"] in (r["low"], r["high"])
                assert r["low"] <= r["high"]


def test_no_id_clash_with_library():
    gro.load_all()  # raises on duplicates


def test_lb2_baseline_reproduces_r004(results):
    import calcs.materials.generate_heat_effects as gh
    heat = {r["id"]: r for r in yaml.safe_load(gh.HEAT_FILE.read_text())["results"]}
    b = results["MAT-RESOPT-HEAT-LB2-PC80"]
    assert b["design"]["wet_tg_c"] == heat["MAT-HEAT-LB2-TG-WET-PC80-DESIGN"]["value"]
    assert b["design"]["mol_c"] == heat["MAT-HEAT-LB2-MOL-PC80-DESIGN"]["value"]
    assert b["nominal"]["mol_c"] == heat["MAT-HEAT-LB2-MOL-PC80-NOMINAL"]["value"]


def test_ordering_and_physics(results):
    # Higher dry Tg must give higher wet Tg and MOL at the same moisture.
    order = ["LB2-PC80", "LY5052-PC80-8H", "LY5052-PC100-4H", "HTP286-PC135"]
    mols = [results[f"MAT-RESOPT-HEAT-{c}"]["design"]["mol_c"] for c in order]
    assert mols == sorted(mols)
    for r in results.values():
        assert r["design"]["wet_tg_c"] <= r["nominal"]["wet_tg_c"] <= r["dry_tg_onset_c"]


def test_chamis_hand_check():
    # Independent check of the °F-based Chamis factor at one point.
    tgd_c, m = 118.0, 3.9
    tgd_f = tgd_c * 1.8 + 32
    f = 0.005 * m * m - 0.10 * m + 1
    assert kd.chamis_wet_tg_c(tgd_c, m) == pytest.approx((f * tgd_f - 32) / 1.8)


def test_oven_checks(results):
    assert results["MAT-RESOPT-HEAT-LY5052-PC100-4H"]["checks"]["postcure_fits_polyiso_oven_with_margin"]
    assert not results["MAT-RESOPT-HEAT-HTP286-PC135"]["checks"]["postcure_fits_polyiso_oven_with_margin"]
    assert not results["MAT-RESOPT-HEAT-EL160-PC160"]["checks"]["postcure_fits_polyiso_oven_with_margin"]
