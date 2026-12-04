"""Ply properties by library ID / scenario / case reproduce the library records."""
from pathlib import Path

import pytest
import yaml

from calcs.laminate import materials as mats

ROOT = Path(__file__).resolve().parents[3]
PLY = {r["id"]: r for r in yaml.safe_load((ROOT / "library/materials/ply-estimates-wet-layup.yaml").read_text())["results"]}

# Scenario definitions by record ID (the library HWR / RTD conditions); no numbers typed here.
HWR = {"temp_id": "MAT-HEAT-RIDE-DESIGN-TEMP-REC", "moisture_id": "MAT-HEAT-RESIN-MOISTURE-DESIGN", "postcure": "PC80"}
RTD_PC60 = {"temp_id": "MAT-WL-REF-TEMP", "moisture_id": None, "postcure": "PC60"}
PROPS = {"E1": "E1", "E2": "E2", "G12": "G12", "NU12": "nu12", "XT": "Xt", "XC": "Xc", "YT": "Yt", "YC": "Yc", "S12": "S12"}


def _lib(rid, case):
    r = PLY[rid]
    if "by_case" in r:
        return r["by_case"][{"low": "low_property_case", "high": "high_property_case", "nominal": "nominal"}[case]]
    return r[case]


@pytest.mark.parametrize("fab,code", [("MAT-ECTW200", "TW"), ("MAT-TBUD94", "UD")])
@pytest.mark.parametrize("scn,cond", [(HWR, "HWR"), (RTD_PC60, "RTD")])
@pytest.mark.parametrize("case", ["low", "nominal", "high"])
def test_library_records_reproduced(fab, code, scn, cond, case):
    p = mats.library_ply(fab, scn, case)
    for key, attr in PROPS.items():
        lib = _lib(f"MAT-PLY-{code}-ST-{cond}-{key}", case)
        assert getattr(p, attr) == pytest.approx(lib, rel=6e-3, abs=1e-3), key
    assert p.t == pytest.approx(_lib(f"MAT-PLY-{code}-ST-{cond}-T-PLY", case), rel=6e-3)
    # density: library in g/cm³, ply in g/mm³ (consistency finding C-05)
    assert p.density == pytest.approx(_lib(f"MAT-PLY-{code}-ST-{cond}-DENSITY", case) * 1e-3, rel=6e-3)


def test_kinds_and_low_case_is_weakest():
    lo = mats.library_ply("MAT-TBUD94", HWR, "low")
    hi = mats.library_ply("MAT-TBUD94", HWR, "high")
    assert lo.kind == "UD" and mats.library_ply("MAT-ECTW200", HWR, "low").kind == "FABRIC"
    assert lo.E1 < hi.E1 and lo.Xc < hi.Xc and lo.t > hi.t


def test_no_allowable_raises():
    hot = {"temp_id": "MAT-HEAT-RIDE-DESIGN-TEMP-CONSERVATIVE", "moisture_id": "MAT-HEAT-RESIN-MOISTURE-DESIGN", "postcure": "PC80"}
    assert mats.scenario_conditions(hot)["matrix_retention"] == 0.0
    with pytest.raises(mats.NoAllowableError):
        mats.library_ply("MAT-ECTW200", hot, "low")


def test_strain_limit_formula():
    p = mats.library_ply("MAT-TBUD94", HWR, "low")
    lim = mats.strain_limits(p, kdam=0.5, kfat=0.5, cap=3000)
    assert lim["eps1_c_ult"] == pytest.approx(min(3000, 0.5 * p.Xc / p.E1 * 1e6))
    assert lim["eps2_t_ult"] == pytest.approx(0.5 * p.Yt / p.E2 * 1e6)
    assert lim["gamma12_fat"] == pytest.approx(0.25 * p.S12 / p.G12 * 1e6)
    f = mats.library_ply("MAT-ECTW200", HWR, "low")
    lf = mats.strain_limits(f, 0.5, 0.5, 3000)
    assert lf["eps2_c_ult"] == lf["eps1_c_ult"]          # fabric: 2 is a fibre direction
    assert mats.strain_limits(f, 1.0, 1.0, 10.0)["eps1_t_ult"] == 10.0   # cap applies


def test_areal_mass_consistency():
    """Skill §7: ply areal mass (t x density) matches fibre areal weight / fibre mass fraction within 5 %."""
    from calcs.materials import ply_model as pm
    recs = pm.load_records()
    for fab in ("MAT-ECTW200", "MAT-TBUD94"):
        for case in ("low", "nominal", "high"):
            p = mats.library_ply(fab, HWR, case)
            areal = pm.val(recs, f"{fab}-AREAL-WEIGHT") * 1e-6            # g/mm²
            rho_f = recs[f"{fab}-FIBER-DENSITY"]["nominal"] * 1e-3         # g/mm³
            wf = p.meta["vf"] * rho_f / p.density
            assert p.t * p.density == pytest.approx(areal / wf, rel=0.05)
