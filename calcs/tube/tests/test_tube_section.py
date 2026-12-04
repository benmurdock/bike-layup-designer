"""Tube section: isotropic path reproduces calcs/sections; ply-position effects; oval; strains."""
import math

import numpy as np
import pytest

from calcs.laminate import clt
from calcs.sections import tube as sec
from calcs.tube import checks as ck
from calcs.tube.section import build_section

E, G = 200000.0, 77000.0
RHO = 7.85e-3


def _iso(t):
    return clt.isotropic_ply(E, G, t, density=RHO)


@pytest.mark.parametrize("n", [1, 5])
def test_isotropic_round_reproduces_sections(n):
    od, wall = 31.7, 0.5
    s = build_section({"shape": "round", "od": od - 2 * wall}, [_iso(wall / n)] * n, [0.0] * n)
    ref = sec.round_tube(od, wall)
    assert s.outer["od"] == pytest.approx(od)
    assert s.EIy == pytest.approx(E * ref.Iy, rel=1e-12)
    assert s.GJ == pytest.approx(G * ref.J, rel=1e-12)
    assert s.EA == pytest.approx(E * ref.A, rel=1e-12)
    for k in ("EA", "EIy", "GJ"):
        assert s.stiffness_detail["smeared"][k] == pytest.approx(s.stiffness_detail["plywise"][k], rel=1e-12)
    assert s.mass_per_mm == pytest.approx(RHO * ref.A)


def test_isotropic_oval_reproduces_sections():
    w, h, wall = 17.0, 30.0, 0.9
    s = build_section({"shape": "oval", "width": w - 2 * wall, "height": h - 2 * wall}, [_iso(wall)], [0.0])
    ref = sec.elliptical_tube(w, h, wall)
    # mandrel ellipse offset outward vs outer ellipse offset inward: same wall, slightly different
    # inner curve; agreement within 1 % for this mild oval
    assert s.EIy == pytest.approx(E * ref.Iy, rel=0.01)
    assert s.EIz == pytest.approx(E * ref.Iz, rel=0.01)
    assert s.GJ == pytest.approx(G * ref.J, rel=0.02)
    assert s.EIy > s.EIz


def test_outer_zero_plies_give_more_EI_and_min_is_used():
    p = clt.Ply(E1=60000, E2=4000, G12=2000, nu12=0.3, t=0.5, density=1.4e-3)
    inner0 = build_section({"shape": "round", "od": 20}, [p] * 4, [0, 0, 45, -45])
    outer0 = build_section({"shape": "round", "od": 20}, [p] * 4, [45, -45, 0, 0])
    assert outer0.stiffness_detail["plywise"]["EIy"] > inner0.stiffness_detail["plywise"]["EIy"]
    assert inner0.stiffness_detail["smeared"]["EIy"] == pytest.approx(outer0.stiffness_detail["smeared"]["EIy"])
    for s in (inner0, outer0):
        assert s.EIy == min(s.stiffness_detail["smeared"]["EIy"], s.stiffness_detail["plywise"]["EIy"])


def test_strains_by_hand_isotropic():
    """Pure M: εx = M r_out / EI on the outer ply; pure T: γ = T r_out / GJ; Poisson hoop strain."""
    s = build_section({"shape": "round", "od": 30.0}, [_iso(1.0)], [0.0])
    r = 16.0
    M, T = 2.0e5, 1.0e5
    st, labels = ck.ply_states(s, {"M": M}, 1.0)
    assert np.max(st[0]["ex"]) == pytest.approx(M * r / s.EIy)
    assert np.min(st[0]["et"]) == pytest.approx(-(E / (2 * G) - 1) * M * r / s.EIy)
    st, _ = ck.ply_states(s, {"T": T}, 1.5)
    assert np.max(st[0]["gxt"]) == pytest.approx(1.5 * T * r / s.GJ)
    st, _ = ck.ply_states(s, {"N_compression": 1000.0}, 1.0)
    assert np.min(st[0]["ex"]) == pytest.approx(-1000.0 / s.EA)


def test_strength_margin_scales_with_fos():
    p = clt.Ply(E1=60000, E2=4000, G12=2000, nu12=0.3, t=0.5, density=1.4e-3,
                Xt=600, Xc=300, Yt=20, Yc=80, S12=30)
    s = build_section({"shape": "round", "od": 25}, [p] * 4, [45, 0, 0, -45])
    lim = [{"eps1_t_ult": 3000, "eps1_c_ult": 2000, "eps2_t_ult": 2000, "eps2_c_ult": 5000, "gamma12_ult": 6000}] * 4
    load = {"N_tension": 100, "N_compression": 500, "T": 5e4, "M": 1e5}
    a = ck.strength(s, lim, load, 1.0, "ult")
    b = ck.strength(s, lim, load, 2.0, "ult")
    assert (b["strain"]["margin"] + 1) == pytest.approx((a["strain"]["margin"] + 1) / 2)
    assert (b["tsai_wu"]["margin"] + 1) == pytest.approx((a["tsai_wu"]["margin"] + 1) / 2)


def test_direction_fractions_fabric_halves():
    fab = clt.Ply(E1=30000, E2=30000, G12=1500, nu12=0.04, t=0.4, kind="FABRIC")
    ud = clt.Ply(E1=60000, E2=4000, G12=1500, nu12=0.3, t=0.6)
    fr = ck.direction_fractions([fab, fab, ud], [0, 45, 0])
    assert fr["0"] == pytest.approx((0.2 + 0.6) / 1.4)
    assert fr["90"] == pytest.approx(0.2 / 1.4)
    assert fr["+45"] == pytest.approx(0.2 / 1.4) and fr["-45"] == pytest.approx(0.2 / 1.4)
