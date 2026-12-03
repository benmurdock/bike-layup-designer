"""Tests for calcs/materials/knockdowns.py."""
import pytest

from calcs.materials import knockdowns as kd


def test_judd_wright_rate():
    assert kd.judd_wright_factor(0.0) == 1.0
    assert kd.judd_wright_factor(1.0) == pytest.approx(0.93)
    assert kd.judd_wright_factor(4.0) == pytest.approx(0.72)
    # half rate beyond the 4 % knee (assumption)
    assert kd.judd_wright_factor(6.0) == pytest.approx(0.72 - 2 * 0.035)
    assert kd.judd_wright_factor(1.0, scale=0.5) == pytest.approx(0.965)
    assert kd.judd_wright_factor(100.0) == 0.0


def test_void_modulus_factor():
    assert kd.void_modulus_factor(5.0, 2.0) == pytest.approx(0.9)


def test_temperature_conversion_roundtrip():
    assert kd.f_to_c(kd.c_to_f(37.0)) == pytest.approx(37.0)


def test_chamis_wet_tg_published_example():
    # Chamis & Smith, NASA TM-82882 (1982) appendix: Tgd = 430 °F, m = 0.7 %
    # gives Tgw of about 402 °F. With a = 0.005 the formula gives 401 °F.
    tgw_c = kd.chamis_wet_tg_c(kd.f_to_c(430.0), 0.7)
    assert kd.c_to_f(tgw_c) == pytest.approx(402.0, abs=2.0)


def test_chamis_wet_tg_dry_is_unchanged():
    assert kd.chamis_wet_tg_c(90.0, 0.0) == pytest.approx(90.0)


def test_d014_coefficient_choice_is_lower():
    # D-014: a = 0.005 gives a lower wet Tg than a = 0.01
    assert kd.chamis_wet_tg_c(90.0, 1.5, a=0.005) < kd.chamis_wet_tg_c(90.0, 1.5, a=0.01)


def test_hygrothermal_retention():
    # at the reference temperature and dry: no loss
    assert kd.chamis_hygrothermal_retention(90.0, 0.0, 23.0, 23.0) == pytest.approx(1.0)
    # monotonic decrease with temperature, zero at/above wet Tg
    r = [kd.chamis_hygrothermal_retention(90.0, 1.5, t, 23.0) for t in (30, 40, 50, 60, 70)]
    assert all(a > b for a, b in zip(r, r[1:]))
    tgw = kd.chamis_wet_tg_c(90.0, 1.5)
    assert kd.chamis_hygrothermal_retention(90.0, 1.5, tgw + 1.0, 23.0) == 0.0
    # hand check: sqrt((Tgw - T)/(Tgd - T0))
    assert kd.chamis_hygrothermal_retention(90.0, 1.5, 60.0, 23.0) == pytest.approx(((tgw - 60.0) / 67.0) ** 0.5)


def test_mol():
    assert kd.material_operating_limit_c(75.0) == pytest.approx(47.0)


def test_shrink_pressure():
    # 1.5 N/mm tape, 2 layers, R = 15 mm -> 0.2 MPa
    assert kd.shrink_tape_pressure(1.5, 2, 15.0) == pytest.approx(0.2)
