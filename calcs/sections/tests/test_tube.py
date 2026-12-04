import math
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from calcs.sections import tube as t  # noqa: E402


def test_round_tube_hand_values():
    # Do = 40, Di = 36: A = pi(1600-1296)/4, I = pi(2560000-1679616)/64
    s = t.round_tube(40, 2)
    assert s.A == pytest.approx(math.pi * 304 / 4)
    assert s.Iy == pytest.approx(math.pi * 880384 / 64)
    assert s.J == pytest.approx(2 * s.Iy)


def test_round_tube_thin_wall_limit():
    # thin wall: I ~ pi r^3 t
    s = t.round_tube(100.0, 0.1)
    r = (100.0 - 0.1) / 2
    assert s.Iy == pytest.approx(math.pi * r ** 3 * 0.1, rel=1e-5)


def test_ellipse_reduces_to_round():
    e = t.elliptical_tube(30, 30, 1.0)
    r = t.round_tube(30, 1.0)
    assert e.A == pytest.approx(r.A, rel=1e-6)
    assert e.Iy == pytest.approx(r.Iy, rel=1e-6)
    assert e.Iz == pytest.approx(r.Iz, rel=1e-6)
    # Bredt thin-wall J vs exact for t/D = 1/30: within 0.2 %
    assert e.J == pytest.approx(r.J, rel=2e-3)


def test_ellipse_axes_orientation():
    e = t.elliptical_tube(width=17, height=30, wall=0.9)
    assert e.Iy > e.Iz  # tall section is stiffer in the plane of its height


def test_ellipse_thin_wall_numeric_check():
    # numerical thin-wall integral of z^2 t ds around the mid-wall ellipse
    a, b, w = 8.5, 15.0, 0.5
    am, bm = a - w / 2, b - w / 2
    th = np.linspace(0, 2 * np.pi, 200001)
    y, z = am * np.cos(th), bm * np.sin(th)
    ds = np.hypot(np.gradient(y, th), np.gradient(z, th))
    Iy_num = np.trapezoid(z ** 2 * w * ds, th)
    e = t.elliptical_tube(2 * a, 2 * b, w)
    # thin-wall integral omits the wall's own t^3 terms: agree within 0.5 %
    assert e.Iy == pytest.approx(Iy_num, rel=5e-3)
    # constant-wall section is stiffer than the 'semi-axes minus t' inner-ellipse shortcut
    shortcut = math.pi / 4 * (a * b ** 3 - (a - w) * (b - w) ** 3)
    assert e.Iy > shortcut


def test_ellipse_perimeter_circle():
    assert t.ellipse_perimeter(5, 5) == pytest.approx(2 * math.pi * 5)


def test_equivalent_uniform_tube_is_section():
    p = t.uniform_profile(30, 1.0, 500)
    xs, A, I, J = t.section_along(p, n=101)
    for v in t.equivalent_all(xs, 200000 * I).values():
        assert v == pytest.approx(200000 * t.round_tube(30, 1.0).Iy)


def test_equivalent_two_segments_series():
    # half the length stiffness K1, half K2, uniform moment -> harmonic mean
    xs = np.linspace(0, 1, 200001)
    K = np.where(xs < 0.5, 1.0, 3.0)
    keq = t.equivalent_stiffness(xs, K, "uniform")
    assert keq == pytest.approx(2 / (1 / 1.0 + 1 / 3.0), rel=1e-4)


def test_antisymmetric_weights_ends():
    # stiff ends, soft centre: antisymmetric shape gives a higher K_eq than uniform
    p = t.butted_profile(38, [0.7, 0.5, 0.7], [60, 40, 410, 40, 120])
    xs, A, I, J = t.section_along(p)
    eq = t.equivalent_all(xs, I)
    assert eq["antisymmetric"] > eq["uniform"]
    assert t.round_tube(38, 0.5).Iy < eq["uniform"] < t.round_tube(38, 0.7).Iy


def test_butted_profile_length_and_walls():
    p = t.butted_profile(31.7, [0.7, 0.5, 0.7], [55, 40, 350, 40, 165])
    assert p.length == pytest.approx(650)
    od, w = p.at(np.array([10.0, 300.0, 640.0]))
    assert list(w) == pytest.approx([0.7, 0.5, 0.7])


def test_external_butt_keeps_bore():
    p = t.butted_profile(28.6, [0.8, 0.6, 1.0], [170, 40, 305, 40, 80], od_end2=29.4)
    od, w = p.at(np.array([300.0, 630.0]))
    assert list(od - 2 * w) == pytest.approx([27.4, 27.4])


def test_cone():
    p = t.uniform_profile(16, 0.7, 560, cone=(260, 12.5))
    od, _ = p.at(np.array([0.0, 300.0, 430.0, 560.0]))
    assert list(od) == pytest.approx([16, 16, 14.25, 12.5])


def test_single_butted():
    p = t.butted_profile(31.7, [0.7, 0.5], [150, 40, 460])
    assert p.length == pytest.approx(650)


def test_mass_uniform():
    p = t.uniform_profile(30, 1.0, 500)
    xs, A, I, J = t.section_along(p, n=11)
    assert t.mass(xs, A, 0.0078) == pytest.approx(t.round_tube(30, 1).A * 500 * 0.0078)


def test_thin_wall_check():
    assert t.thin_wall_check(42, 1.0) == pytest.approx(20.5)
