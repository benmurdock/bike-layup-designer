"""Tests for calcs/materials/solar_heating.py (published checks and physics limits)."""
import math

import pytest

from calcs.materials import solar_heating as sh


def sutherland_mu(t):  # Pa·s, Sutherland's law for air
    return 1.458e-6 * t ** 1.5 / (t + 110.4)


def sutherland_k(t):  # W/mK, Sutherland form for air conductivity
    return 2.495e-3 * t ** 1.5 / (t + 194.0)


@pytest.mark.parametrize("t", [280.0, 300.0, 330.0, 360.0, 390.0])
def test_air_table_matches_sutherland(t):
    """Independent check of the transcribed Table A.4 values."""
    p = sh.air_props(t)
    rho = 101325.0 / (287.05 * t)
    assert p["nu"] == pytest.approx(sutherland_mu(t) / rho, rel=0.03)
    assert p["k"] == pytest.approx(sutherland_k(t), rel=0.03)
    assert 0.68 < p["Pr"] < 0.73


def test_e1980_reference_black_and_white():
    # Akbari, Levinson & Berdahl (ACEEE 1996): 355.61 K and 317.76 K at E1980 standard conditions
    assert sh.flat_surface_temp_k(0.95, 0.9, 1000, 310, 300, 12) == pytest.approx(355.61, abs=0.05)
    assert sh.flat_surface_temp_k(0.20, 0.9, 1000, 310, 300, 12) == pytest.approx(317.76, abs=0.05)


def test_flat_balance_residual():
    ts = sh.flat_surface_temp_k(0.7, 0.85, 900, 300, 290, 8)
    res = 0.85 * sh.SIGMA * (ts ** 4 - 290 ** 4) + 8 * (ts - 300) - 0.7 * 900
    assert abs(res) < 1e-6


def test_davis_sakata_cross_check():
    # NASA CR-159296: 379 K for a dark painted crown (a 0.8) at 318 K ambient, still air (analysis)
    assert sh.flat_surface_temp_k(0.8, 0.9, 1000, 318, 308, 5) == pytest.approx(379, abs=10)


def test_churchill_bernstein_vs_hilpert():
    pr = 0.707
    for re, (c, m) in ((1.0e4, (0.193, 0.618)), (2.0e3, (0.683, 0.466))):
        assert sh.nu_churchill_bernstein(re, pr) == pytest.approx(c * re ** m * pr ** (1 / 3), rel=0.15)


def test_churchill_chu_vs_morgan():
    pr = 0.707
    for ra in (1e5, 1e6):
        assert sh.nu_churchill_chu_hcyl(ra, pr) == pytest.approx(0.48 * ra ** 0.25, rel=0.15)


def test_h_increases_with_speed():
    hs = [sh.h_cylinder(0.035, v, 330, 310)["h"] for v in (0, 1, 2, 5, 10)]
    assert all(a < b for a, b in zip(hs, hs[1:]))


def _tube(**kw):
    args = dict(d_mm=35, t_mm=1.0, k_hoop=1.0, absorptance=0.95, emittance=0.9, g_beam=900,
                g_diffuse=100, albedo=0.2, ta_c=35, tsky_c=25, v_ms=2.0)
    args.update(kw)
    return sh.tube_temperature(**args)


def test_tube_energy_balance():
    r = _tube()
    assert abs(r["energy_imbalance"]) < 1e-6


def test_tube_crown_bounded_by_flat_plate():
    """No conduction and no bore radiation: the crown is a flat insulated element with the tube's h."""
    r = _tube(k_hoop=0.0, internal_radiation=False, v_ms=0.0)
    # crown sees beam + all diffuse, sky view 1
    flat = sh.flat_surface_temp_k(0.95, 0.9, 1000, sh.c_to_k(35), sh.c_to_k(25), r["h_conv"])
    assert r["crown_c"] == pytest.approx(sh.k_to_c(flat), abs=0.2)
    # spreading heat around the tube lowers the crown
    assert _tube(v_ms=0.0)["crown_c"] < r["crown_c"]


def test_tube_high_conductivity_is_uniform():
    r = _tube(k_hoop=5000.0)
    assert r["crown_c"] - r["min_c"] < 0.5


def test_tube_trends():
    assert _tube(absorptance=0.3)["crown_c"] < _tube()["crown_c"]
    assert _tube(v_ms=5.0)["crown_c"] < _tube(v_ms=1.0)["crown_c"]
    assert _tube(ta_c=40, tsky_c=30)["crown_c"] > _tube()["crown_c"]
    assert _tube()["crown_c"] > _tube()["mean_c"] > 35.0


def test_tube_black_parked_near_d4803():
    """ASTM D4803: max 50 °C rise for an insulated black panel in still air. The tube crown should be
    of the same order (no more than ~20 °C away)."""
    r = _tube(v_ms=0.0, k_hoop=0.5, d_mm=65, t_mm=0.8)
    assert abs((r["crown_c"] - 35.0) - 50.0) < 20.0


def test_time_constant():
    assert sh.lumped_time_constant_s(1400, 950, 1.0, 20.0) == pytest.approx(1400 * 950 * 0.001 / 20.0)


def test_radiative_h():
    assert sh.radiative_h(0.9, 50, 40) == pytest.approx(
        0.9 * sh.SIGMA * (323.15 ** 2 + 313.15 ** 2) * (323.15 + 313.15))
    assert math.isfinite(sh.radiative_h(0.9, 20, 20))


def test_inner_wall_h_in_parameter():
    """R-004 rework-1: h_in controls bore exchange; 0 equals the adiabatic switch; less exchange -> hotter crown."""
    base = _tube(v_ms=0.0)
    assert base["h_in"] == pytest.approx(4 * 0.9 * sh.SIGMA * sh.c_to_k(base["mean_c"]) ** 3, rel=1e-6)
    adiabatic = _tube(v_ms=0.0, h_in=0.0)
    assert adiabatic["crown_c"] == pytest.approx(_tube(v_ms=0.0, internal_radiation=False)["crown_c"], abs=1e-6)
    crowns = [_tube(v_ms=0.0, h_in=h)["crown_c"] for h in (0.0, 3.0, 8.0, 20.0)]
    assert all(a > b for a, b in zip(crowns, crowns[1:]))
    assert abs(_tube(v_ms=0.0, h_in=3.0)["energy_imbalance"]) < 1e-6
