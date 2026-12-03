"""Tests for heat-effects records, the R-004 knockdown helpers and the HWR ply case."""
import pytest
import yaml

from calcs.materials import generate_heat_effects as gh
from calcs.materials import knockdowns as kd
from calcs.materials import ply_model as pm


@pytest.fixture(scope="module")
def recs():
    return pm.load_records()


@pytest.fixture(scope="module")
def results():
    return {r["id"]: r for r in yaml.safe_load(gh.HEAT_FILE.read_text())["results"]}


def test_stored_heat_results_match_code():
    stored = yaml.safe_load(gh.HEAT_FILE.read_text())["results"]
    assert stored == gh.build_results()


# ---- knockdown helpers ------------------------------------------------------

def test_moisture_at_rh():
    assert kd.moisture_at_rh(3.0, 1.0) == pytest.approx(3.0)
    assert kd.moisture_at_rh(3.0, 0.85) == pytest.approx(2.55)
    # exponent > 1 gives less moisture at RH < 1
    assert kd.moisture_at_rh(3.0, 0.85, 1.3) < kd.moisture_at_rh(3.0, 0.85, 1.0)
    with pytest.raises(ValueError):
        kd.moisture_at_rh(3.0, 1.2)


def test_temperature_for_retention_inverts_retention():
    t = kd.temperature_for_retention_c(100.0, 3.0, 0.5, 23.0)
    assert kd.chamis_hygrothermal_retention(100.0, 3.0, t, 23.0) == pytest.approx(0.5)
    assert kd.temperature_for_retention_c(100.0, 3.0, 0.0, 23.0) == pytest.approx(kd.chamis_wet_tg_c(100.0, 3.0))


def test_tg_wet_linear():
    assert kd.tg_wet_linear_c(100.0, 3.0, 10.0) == pytest.approx(70.0)


# ---- validation against measured data ---------------------------------------

def test_chamis_matches_gibhardt_measured(recs, results):
    pred = results["MAT-HEAT-CHECK-CHAMIS-GIBHARDT"]["value"]
    meas = recs["MAT-HEAT-TG-WET-GIBHARDT"]
    assert meas["low"] - 2.0 <= pred <= meas["high"] + 2.0


def test_chamis_not_above_linear_slope_cross_check(recs):
    """Chamis wet Tg for LB2 PC80 at design moisture is not above the measured-slope estimate (nominal slope)."""
    tg = pm.val(recs, "MAT-LB2-TG-ONSET-PC80")
    m = pm.val(recs, "MAT-HEAT-RESIN-MOISTURE-DESIGN")
    lin = kd.tg_wet_linear_c(tg, m, recs["MAT-HEAT-TG-SLOPE-LIT"]["nominal"])
    assert kd.chamis_wet_tg_c(tg, m) <= lin + 2.0


def test_e1980_checks_match_published(recs, results):
    assert results["MAT-HEAT-CHECK-E1980-BLACK"]["value"] == pytest.approx(pm.val(recs, "MAT-HEAT-E1980-REF-BLACK-T"), abs=0.05)
    assert results["MAT-HEAT-CHECK-E1980-WHITE"]["value"] == pytest.approx(pm.val(recs, "MAT-HEAT-E1980-REF-WHITE-T"), abs=0.05)


# ---- recommendations are consistent with the calculations ---------------------

def test_design_moisture_is_d014_max(recs, results):
    m85 = max(results[f"MAT-HEAT-M85-{n}"]["value"] for n in ("GIBHARDT", "LEGUEN", "HASSANPOUR"))
    assert pm.val(recs, "MAT-HEAT-RESIN-MOISTURE-DESIGN") >= m85
    assert pm.val(recs, "MAT-HEAT-RESIN-MOISTURE-DESIGN") >= pm.val(recs, "MAT-WL-HOTWET-MOISTURE")
    assert pm.val(recs, "MAT-HEAT-RESIN-MOISTURE-NOMINAL") >= results["MAT-HEAT-M85-GIBHARDT"]["value"]


def test_riding_design_temperature_covers_parked_light(recs, results):
    t = pm.val(recs, "MAT-HEAT-RIDE-DESIGN-TEMP-REC")
    assert t >= results["MAT-HEAT-TUBE-CROWN-LIGHT-PARKED"]["value"]
    assert t >= results["MAT-HEAT-TUBE-CROWN-LIGHT-RIDE"]["value"]
    assert pm.val(recs, "MAT-HEAT-RIDE-DESIGN-TEMP-BLACK") >= results["MAT-HEAT-TUBE-CROWN-BLACK-PARKED"]["value"]


def test_survival_temperature_covers_cabin_air(recs):
    assert pm.val(recs, "MAT-HEAT-SURVIVAL-TEMP-REC") >= recs["MAT-HEAT-CAR-CABIN-AIR"]["high"]
    # below the post-cure temperature and with the required margin to dry Tg
    assert pm.val(recs, "MAT-HEAT-SURVIVAL-TEMP-REC") < 80.0
    assert (pm.val(recs, "MAT-LB2-TG-ONSET-PC80") - pm.val(recs, "MAT-HEAT-SURVIVAL-TEMP-REC")
            >= pm.val(recs, "MAT-HEAT-SURVIVAL-MARGIN-DRY-TG"))


def test_scenario_margin_flags(recs, results):
    """Scenario outputs described in HEAT.md; if inputs change so these no longer hold, revise HEAT.md text."""
    t_ride = pm.val(recs, "MAT-HEAT-RIDE-DESIGN-TEMP-REC")
    assert t_ride > results["MAT-HEAT-LB2-MOL-PC80-DESIGN"]["value"]
    assert results["MAT-HEAT-SURVIVAL-MARGIN-WET-TG-DESIGN"]["value"] < 0.0
    assert results["MAT-HEAT-TUBE-CROWN-BLACK-PARKED"]["value"] > results["MAT-HEAT-LB2-TG-WET-PC80-DESIGN"]["value"]


def test_light_finish_cooler_than_black(results):
    for case in ("PARKED", "RIDE", "RIDE-TYPICAL"):
        assert results[f"MAT-HEAT-TUBE-CROWN-LIGHT-{case}"]["value"] < results[f"MAT-HEAT-TUBE-CROWN-BLACK-{case}"]["value"]


# ---- HWR ply case -----------------------------------------------------------

def test_hwr_uses_pc80_design_moisture_and_riding_temp(recs):
    m = pm.matrix_props(recs, "HWR")
    R = kd.chamis_hygrothermal_retention(pm.val(recs, "MAT-LB2-TG-ONSET-PC80"),
                                         pm.val(recs, "MAT-HEAT-RESIN-MOISTURE-DESIGN"),
                                         pm.val(recs, "MAT-HEAT-RIDE-DESIGN-TEMP-REC"),
                                         pm.val(recs, "MAT-WL-REF-TEMP"))
    assert m["retention"] == pytest.approx(R)
    assert m["Em"] == pytest.approx(pm.val(recs, "MAT-LB2-TENSILE-MODULUS-PC80") * R)
    assert m["Sms"] == pytest.approx(pm.val(recs, "MAT-LB2-SHEAR-STRENGTH-PC80") * R)


def test_hwr_not_above_rtd_or_hw():
    res = pm.all_cases(pm.load_records())
    for fab in pm.FABRICS:
        for proc in pm.PROCESSES:
            for c in pm.CASES:
                for key in ("E2", "G12", "Xc", "Yt", "Yc", "S12"):
                    assert res[(fab, proc, "HWR")][c][key] <= res[(fab, proc, "RTD")][c][key]
                    assert res[(fab, proc, "HWR")][c][key] <= res[(fab, proc, "HW")][c][key]


def test_existing_records_unchanged_by_hwr():
    """R-004 must only add records: RTD/HW records equal a run with HWR removed."""
    stored = {r["id"]: r for r in yaml.safe_load(pm.PLY_FILE.read_text())["results"]}
    hwr = [k for k in stored if "-HWR-" in k]
    assert len(hwr) == 2 * 2 * 13
    recs = pm.load_records()
    for cond in ("RTD", "HW"):
        for fab in pm.FABRICS:
            for proc in pm.PROCESSES:
                fresh = pm.ply_case(recs, fab, proc, "nominal", cond)
                rid = f"MAT-PLY-{fab}-{proc}-{cond}-E2"
                assert stored[rid]["nominal"] == pytest.approx(fresh["E2"], rel=1e-3)


def test_conservative_riding_scenario_covers_h_in_3(recs, results):
    assert pm.val(recs, "MAT-HEAT-RIDE-DESIGN-TEMP-CONSERVATIVE") >= results["MAT-HEAT-TUBE-CROWN-LIGHT-PARKED-HIN3"]["value"]
    assert pm.val(recs, "MAT-HEAT-RIDE-DESIGN-TEMP-CONSERVATIVE") > pm.val(recs, "MAT-HEAT-RIDE-DESIGN-TEMP-REC")
    for fin in ("LIGHT", "BLACK"):
        assert (results[f"MAT-HEAT-TUBE-CROWN-{fin}-PARKED-HINADIABATIC"]["value"]
                > results[f"MAT-HEAT-TUBE-CROWN-{fin}-PARKED-HIN3"]["value"]
                > results[f"MAT-HEAT-TUBE-CROWN-{fin}-PARKED"]["value"])
