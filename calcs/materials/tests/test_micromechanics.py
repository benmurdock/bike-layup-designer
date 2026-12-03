"""Tests for calcs/materials/micromechanics.py, including published worked examples."""
import math

import pytest

from calcs.materials import micromechanics as mm

# ---------------------------------------------------------------------------
# Published reference example 1: Kaw, Mechanics of Composite Materials, 2nd ed.
# (Taylor & Francis 2006), Chapter 3, Examples 3.3-3.8. Glass/epoxy,
# Ef = 85 GPa, νf = 0.2, Em = 3.4 GPa, νm = 0.3, Vf = 0.7.
# Results as printed: E1 60.52 GPa, E2 10.37 GPa, ν12 0.2300, G12 4.014 GPa,
# Halpin-Tsai E2 (ξ=2) 20.20 GPa, G12 (ξ=1) 6.169 GPa, G12 (Hewitt-Malherbe
# ξ=2.130) 8.130 GPa.
# Source read 2026-12-02 from
# https://structures.dhu.edu.cn/_upload/article/files/e1/14/edc3035b487bb31641b4cc33e84d/476bb6fd-bcf2-49fd-b0a9-fd9d24d3c317.pdf
# ---------------------------------------------------------------------------
KAW = dict(Ef=85000.0, nuf=0.2, Em=3400.0, num=0.3, vf=0.7)


def kaw_G():
    return (mm.shear_modulus_isotropic(KAW["Ef"], KAW["nuf"]),
            mm.shear_modulus_isotropic(KAW["Em"], KAW["num"]))


def test_kaw_shear_moduli_of_constituents():
    Gf, Gm = kaw_G()
    assert Gf == pytest.approx(35420, abs=5)
    assert Gm == pytest.approx(1308, abs=1)


def test_kaw_ex33_E1():
    assert mm.rule_of_mixtures(KAW["Ef"], KAW["Em"], KAW["vf"]) == pytest.approx(60520, abs=5)


def test_kaw_ex34_E2_inverse_rom():
    assert mm.inverse_rule_of_mixtures(KAW["Ef"], KAW["Em"], KAW["vf"]) == pytest.approx(10370, abs=5)


def test_kaw_ex35_nu12():
    assert mm.rule_of_mixtures(KAW["nuf"], KAW["num"], KAW["vf"]) == pytest.approx(0.2300, abs=1e-4)


def test_kaw_ex36_G12_inverse_rom():
    Gf, Gm = kaw_G()
    assert mm.inverse_rule_of_mixtures(Gf, Gm, KAW["vf"]) == pytest.approx(4014, abs=2)


def test_kaw_ex37_halpin_tsai_E2():
    assert mm.halpin_tsai(KAW["Ef"], KAW["Em"], KAW["vf"], 2.0) == pytest.approx(20200, abs=10)


def test_kaw_ex38_halpin_tsai_G12():
    Gf, Gm = kaw_G()
    assert mm.halpin_tsai(Gf, Gm, KAW["vf"], 1.0) == pytest.approx(6169, abs=3)
    xi = mm.hewitt_malherbe_xi(KAW["vf"], 1.0)
    assert xi == pytest.approx(2.130, abs=1e-3)
    assert mm.halpin_tsai(Gf, Gm, KAW["vf"], xi) == pytest.approx(8130, abs=5)


# ---------------------------------------------------------------------------
# Published reference example 2: Tufts EMEC-0656 lecture notes W8, section 3.3.4
# 'Example: find E1, E2, G12 and ν12 by the three approaches' (graphite/epoxy,
# EfL 345 GPa, EfT 9.66 GPa, GfLT 2.07 GPa, νfL 0.2, Em 3.45 GPa, Gm 1.28 GPa,
# νm 0.35, Vf 0.6). Printed results: E1 208.38 GPa, E2 5.6163 GPa, G12 1.6602 GPa,
# ν12 0.26000; Halpin-Tsai (Hewitt-Malherbe ξ) E2 6.4988 GPa, G12 1.7070 GPa.
# https://gennonotes.github.io/EMEC-0656/CompMat-W8.pdf (retrieved 2026-12-02)
# ---------------------------------------------------------------------------
def test_emec_example():
    vf = 0.6
    assert mm.rule_of_mixtures(345000, 3450, vf) == pytest.approx(208380, abs=1)
    assert mm.inverse_rule_of_mixtures(9660, 3450, vf) == pytest.approx(5616.3, abs=0.5)
    assert mm.inverse_rule_of_mixtures(2070, 1280, vf) == pytest.approx(1660.2, abs=0.5)
    assert mm.rule_of_mixtures(0.2, 0.35, vf) == pytest.approx(0.26, abs=1e-6)
    assert mm.hewitt_malherbe_xi(vf, 2.0) == pytest.approx(2.2419, abs=1e-4)
    assert mm.halpin_tsai(9660, 3450, vf, mm.hewitt_malherbe_xi(vf, 2.0)) == pytest.approx(6498.8, abs=0.5)
    assert mm.halpin_tsai(2070, 1280, vf, mm.hewitt_malherbe_xi(vf, 1.0)) == pytest.approx(1707.0, abs=0.5)


# ---------------------------------------------------------------------------
# Chamis equations: limits and bounds (no published numeric example was
# retrievable in this run; see METHOD.md)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("fn", [mm.chamis_transverse_modulus, mm.chamis_shear_modulus])
def test_chamis_limits(fn):
    assert fn(18400, 3230, 0.0) == pytest.approx(3230)
    assert fn(18400, 3230, 1.0) == pytest.approx(18400)


def test_chamis_between_reuss_and_voigt():
    for vf in (0.3, 0.4, 0.5, 0.6):
        c = mm.chamis_transverse_modulus(18400, 3230, vf)
        assert mm.inverse_rule_of_mixtures(18400, 3230, vf) <= c <= mm.rule_of_mixtures(18400, 3230, vf)


def test_chamis_strength_factor_limits():
    assert mm.chamis_matrix_strength_factor(18400, 3230, 0.0) == pytest.approx(1.0)
    assert mm.chamis_matrix_strength_factor(18400, 3230, 1.0) == pytest.approx(1.0)
    assert mm.chamis_matrix_strength_factor(18400, 3230, 0.4) < 1.0


# ---------------------------------------------------------------------------
# Geometry, density, conversions
# ---------------------------------------------------------------------------
def test_ply_thickness_and_inverse():
    t = mm.ply_thickness(200.0, 1.78, 0.40)
    assert t == pytest.approx(200.0 / (1.78e3 * 0.40))
    assert mm.vf_from_thickness(200.0, 1.78, t) == pytest.approx(0.40)


def test_ply_density():
    assert mm.ply_density(0.5, 0.0, 1.8, 1.2) == pytest.approx(1.5)
    assert mm.ply_density(0.5, 0.05, 1.8, 1.2) == pytest.approx(1.44)


def test_oz_conversion():
    # 1 oz/yd² = 33.906 g/m² (glossary rounds to 33.9)
    assert mm.oz_per_sqyd_to_gsm(1.0) == pytest.approx(33.906, abs=1e-3)
    assert mm.oz_per_sqyd_to_gsm(9.4) == pytest.approx(318.7, abs=0.05)


def test_tow_tex_3k_twill():
    # 200 g/m², 5 ends + 5 picks per cm -> 200 tex (Toray T300 3K = 198 tex)
    assert mm.tow_linear_density_tex(200.0, 5.0, 5.0) == pytest.approx(200.0)


# ---------------------------------------------------------------------------
# Kink band and cross-ply
# ---------------------------------------------------------------------------
def test_kink_band_rosen_limit():
    assert mm.kink_band_compressive_strength(3000.0, 40.0, 0.0) == pytest.approx(3000.0)


def test_kink_band_decreases_with_misalignment():
    a = mm.kink_band_compressive_strength(3000.0, 40.0, 2.0)
    b = mm.kink_band_compressive_strength(3000.0, 40.0, 4.0)
    assert b < a < 3000.0
    assert a == pytest.approx(40.0 / (40.0 / 3000.0 + math.radians(2.0)))


def test_crossply_isotropic_check():
    # isotropic 'ply' -> cross-ply equals the material itself
    E, nu = 70000.0, 0.3
    cp = mm.crossply_inplane(E, E, E / (2 * (1 + nu)), nu)
    assert cp["E"] == pytest.approx(E)
    assert cp["nu"] == pytest.approx(nu)


def test_crossply_against_independent_clt():
    """Independent check: build Q for 0 and 90 plies, average, invert A (numpy)."""
    import numpy as np
    E1, E2, G12, nu12 = 140000.0, 10000.0, 5000.0, 0.3
    nu21 = nu12 * E2 / E1
    d = 1 - nu12 * nu21
    Q0 = np.array([[E1 / d, nu12 * E2 / d, 0], [nu12 * E2 / d, E2 / d, 0], [0, 0, G12]])
    Q90 = Q0[[1, 0, 2]][:, [1, 0, 2]]
    a = np.linalg.inv(0.5 * (Q0 + Q90))
    cp = mm.crossply_inplane(E1, E2, G12, nu12)
    assert cp["E"] == pytest.approx(1 / a[0, 0], rel=1e-9)
    assert cp["nu"] == pytest.approx(-a[0, 1] / a[0, 0], rel=1e-9)
    assert cp["G"] == pytest.approx(1 / a[2, 2], rel=1e-9)
    # Poisson constraint lifts Ex slightly above the simple average
    assert (E1 + E2) / 2 < cp["E"] < (E1 + E2) / 2 * 1.01
