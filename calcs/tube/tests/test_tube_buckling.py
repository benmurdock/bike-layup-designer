"""Buckling formulas reduce to the published isotropic results."""
import math

import pytest

from calcs.laminate import clt
from calcs.tube import buckling as bk

E, NU = 70000.0, 0.3
G = E / (2 * (1 + NU))


def _iso_lam(t):
    return clt.laminate([clt.isotropic_ply(E, G, t)], [0.0])


def test_donnell_isotropic_classical():
    R, t, L = 50.0, 0.5, 2000.0
    lam = _iso_lam(t)
    Nx = bk.classical_axial_Nx(lam, R, L)["Nx"]
    classical = E * t ** 2 / (R * math.sqrt(3 * (1 - NU ** 2)))   # Timoshenko & Gere §11.4
    assert Nx == pytest.approx(classical, rel=0.01)
    assert Nx >= classical * (1 - 1e-9)


def test_torsion_long_isotropic():
    R, t = 20.0, 1.0
    tau = bk.torsion_long_Nxt(_iso_lam(t), R) / t
    ref = E / (3 * math.sqrt(2) * (1 - NU ** 2) ** 0.75) * (t / R) ** 1.5   # Timoshenko & Gere §11.12
    assert tau == pytest.approx(ref, rel=1e-12)


def test_brazier_isotropic():
    R, t = 20.0, 1.0
    ref = 2 * math.sqrt(2) / 9 * math.pi * E * R * t ** 2 / math.sqrt(1 - NU ** 2)   # Brazier (1927)
    assert bk.brazier_moment(_iso_lam(t), R) == pytest.approx(ref, rel=1e-12)


def test_sp8007_knockdowns():
    kd = {"axial_c": 0.901, "bending_c": 0.731, "phi_div": 16.0, "torsion": 0.67}
    k = bk.sp8007_knockdowns(100.0, 1.0, kd)
    assert k["phi"] == pytest.approx(10 / 16)
    assert k["axial"] == pytest.approx(1 - 0.901 * (1 - math.exp(-0.625)))
    assert k["bending"] == pytest.approx(1 - 0.731 * (1 - math.exp(-0.625)))
    assert k["torsion"] == 0.67


def test_interaction():
    assert bk.interaction_load_factor(0.5, 0.0, 0.0) == pytest.approx(2.0)
    assert bk.interaction_load_factor(0.0, 0.0, 0.5) == pytest.approx(2.0)
    lam = bk.interaction_load_factor(0.3, 0.2, 0.4)
    assert lam * 0.5 + lam ** 2 * 0.16 == pytest.approx(1.0)
    assert bk.interaction_load_factor(0, 0, 0) == math.inf


def test_euler():
    assert bk.euler_column(1e9, 500.0) == pytest.approx(math.pi ** 2 * 1e9 / 500.0 ** 2)
