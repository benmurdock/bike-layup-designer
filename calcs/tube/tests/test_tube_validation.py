"""Commercial-tube validation (skill §8): Rock West tubes from library/benchmarks/carbon-tubes.yaml
through our CLT/tube path with TYPICAL prepreg ply properties (theirs are not published).

What this validates: our path against the maker's own CLT numbers and weights where the
recorded layup and an equal-ply-thickness assumption are consistent with them. Cases that
disagree by > 5 % are marked xfail(strict) with the reason; see runs/R-008 report
(escalation) and runs/R-008/scripts/rockwest_validation.py, which also shows that no single
ply property set fits all the maker values, i.e. the disagreement is in the recorded
layups/ply thicknesses, not in the CLT (which reproduces the textbook cases exactly).
"""
import pytest

from calcs.tube.validation import all_comparisons

CMP = {c["id"]: c for c in all_comparisons()}
TOL = 0.05


def test_chainstay_45234_all_moduli_within_5pct():
    c = CMP["BM-RWC-45234"]
    for k in ("Ex", "Ey", "Gxy"):
        assert abs(c[f"{k}_ratio"] - 1) <= TOL, k


def test_downtube_45203_axial_and_shear_within_5pct():
    # Ey is ~18 % high; the library flags this tube's maker values as doubtful (VER-001 F8).
    c = CMP["BM-RWC-45203"]
    assert abs(c["Ex_ratio"] - 1) <= TOL and abs(c["Gxy_ratio"] - 1) <= TOL


@pytest.mark.parametrize("tid", ["BM-RWC-45265", "BM-RWC-45242", "BM-RWC-45274", "BM-RWC-45203",
                                 "BM-RWC-45234", "BM-RWC-45246"])
def test_mass_within_5pct(tid):
    assert abs(CMP[tid]["mass_ratio"] - 1) <= TOL


def test_od_from_id_plus_wall():
    for c in CMP.values():
        assert c["od_calc"] == pytest.approx(c["od_maker"], abs=0.03)  # imperial rounding


@pytest.mark.xfail(strict=True, reason="±45-dominated Rock West tubes: maker Ex 28-48 % below our CLT with any "
                                       "single ply set; recorded layup/ply thickness inconsistent (escalated R-008)")
@pytest.mark.parametrize("tid", ["BM-RWC-45265", "BM-RWC-45242", "BM-RWC-45274", "BM-RWC-45277", "BM-RWC-45276"])
def test_pm45_downtubes_ex_within_5pct(tid):
    assert abs(CMP[tid]["Ex_ratio"] - 1) <= TOL


@pytest.mark.xfail(strict=True, reason="46679 (glass scrim + hoop plies) Ex 11 % low and 45246 (twill outer) Ex 11 % "
                                       "high with typical properties; ply data unknown (escalated R-008)")
@pytest.mark.parametrize("tid", ["BM-RWC-46679", "BM-RWC-45246"])
def test_other_tubes_ex_within_5pct(tid):
    assert abs(CMP[tid]["Ex_ratio"] - 1) <= TOL
