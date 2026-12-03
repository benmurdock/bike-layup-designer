"""Hand-checkable tests of the 3D frame solver (calcs/frame/beam3d.py)."""
import math

import numpy as np
import pytest

from frame.beam3d import Frame, Section, equilibrium_residual

E, G = 200000.0, 80000.0  # generic test material (steel-like), MPa


def tube():
    return Section.round_tube(30.0, 2.0, E, G)


def test_round_tube_section_properties():
    s = Section.round_tube(30.0, 2.0, E, G)
    di = 26.0
    I = math.pi * (30**4 - di**4) / 64
    assert s.EIy == pytest.approx(E * I)
    assert s.GJ == pytest.approx(G * 2 * I)
    assert s.EA == pytest.approx(E * math.pi * (30**2 - di**2) / 4)


@pytest.mark.parametrize("axis", ["y", "z"])
def test_cantilever_tip_load(axis):
    """Tip deflection P L^3 / 3EI and root moment P L (hand formulae)."""
    L, P = 500.0, 100.0
    fr = Frame()
    fr.add_node("A", (0, 0, 0))
    fr.add_node("B", (L, 0, 0))
    fr.add_member("M", "A", "B", tube())
    fr.fix("A", ("ux", "uy", "uz", "rx", "ry", "rz"))
    f = (0, P, 0) if axis == "y" else (0, 0, P)
    fr.add_load("B", f)
    r = fr.solve()
    k = 1 if axis == "y" else 2
    assert r.displacements["B"][k] == pytest.approx(P * L**3 / (3 * tube().EIy), rel=1e-9)
    assert r.member_forces["M"].M_max == pytest.approx(P * L, rel=1e-9)
    assert np.allclose(equilibrium_residual(fr, r), 0, atol=1e-6)


def test_cantilever_torsion_and_axial():
    L, T, N = 400.0, 5.0e4, 2000.0
    fr = Frame()
    fr.add_node("A", (0, 0, 0))
    fr.add_node("B", (0, 0, L))  # vertical member exercises the alternate reference axis
    fr.add_member("M", "A", "B", tube())
    fr.fix("A", ("ux", "uy", "uz", "rx", "ry", "rz"))
    fr.add_load("B", (0, 0, N), (0, 0, T))
    r = fr.solve()
    assert r.displacements["B"][5] == pytest.approx(T * L / tube().GJ, rel=1e-9)
    assert r.displacements["B"][2] == pytest.approx(N * L / tube().EA, rel=1e-9)
    mf = r.member_forces["M"]
    assert mf.N == pytest.approx(N)          # tension positive
    assert abs(mf.T) == pytest.approx(T)


def _triangle(kind):
    """Pin-jointed triangle: base 2a, apex height h, vertical load P at apex.
    Hand solution (truss): each inclined member force = -P / (2 sin(theta)) (compression),
    base tie = +P / (2 tan(theta)) (tension), theta = atan(h/a)."""
    a, h = 400.0, 300.0
    fr = Frame()
    fr.add_node("L", (-a, 0, 0))
    fr.add_node("R", (a, 0, 0))
    fr.add_node("T", (0, 0, h))
    s = Section.round_tube(20.0, 1.0, E, G)
    for nm, i, j in (("LT", "L", "T"), ("RT", "R", "T"), ("LR", "L", "R")):
        fr.add_member(nm, i, j, s, kind=kind)
    return fr, a, h


def test_triangle_truss_hand_check():
    fr, a, h = _triangle("truss")
    P = 1000.0
    fr.fix("L", ("ux", "uy", "uz"))
    fr.fix("R", ("uy", "uz"))
    fr.fix("T", ("uy",))
    fr.add_load("T", (0, 0, -P))
    r = fr.solve()
    th = math.atan2(h, a)
    assert r.member_forces["LT"].N == pytest.approx(-P / (2 * math.sin(th)), rel=1e-9)
    assert r.member_forces["RT"].N == pytest.approx(-P / (2 * math.sin(th)), rel=1e-9)
    assert r.member_forces["LR"].N == pytest.approx(P / (2 * math.tan(th)), rel=1e-9)
    # hand numbers: theta = atan(0.75): sin = 0.6, tan = 0.75
    assert r.member_forces["LT"].N == pytest.approx(-833.333333, rel=1e-6)
    assert r.member_forces["LR"].N == pytest.approx(666.666667, rel=1e-6)


def test_triangle_rigid_joints_close_to_truss():
    """With rigid joints and slender members, axial forces stay within 1 % of the
    truss solution and bending moments are small (triangulation carries load axially)."""
    fr, a, h = _triangle("beam")
    P = 1000.0
    fr.fix("L", ("ux", "uy", "uz", "rx", "rz"))
    fr.fix("R", ("uy", "uz", "rx", "rz"))
    fr.fix("T", ("uy",))
    fr.add_load("T", (0, 0, -P))
    r = fr.solve()
    assert r.member_forces["LT"].N == pytest.approx(-833.333, rel=0.01)
    assert r.member_forces["LR"].N == pytest.approx(666.667, rel=0.01)
    assert max(m.M_max for m in r.member_forces.values()) < 0.01 * P * a
    assert np.allclose(equilibrium_residual(fr, r), 0, atol=1e-5)


def test_portal_frame_symmetric_split():
    """Symmetric fixed-base portal, central vertical load on the beam: each column
    carries P/2 compression (statics + symmetry)."""
    fr = Frame()
    for n, xyz in {"A": (0, 0, 0), "B": (0, 0, 300), "C": (200, 0, 300), "D": (400, 0, 300),
                   "E": (400, 0, 0)}.items():
        fr.add_node(n, xyz)
    s = tube()
    for nm, i, j in (("c1", "A", "B"), ("b1", "B", "C"), ("b2", "C", "D"), ("c2", "D", "E")):
        fr.add_member(nm, i, j, s)
    for n in ("A", "E"):
        fr.fix(n, ("ux", "uy", "uz", "rx", "ry", "rz"))
    fr.add_load("C", (0, 0, -500.0))
    r = fr.solve()
    assert r.member_forces["c1"].N == pytest.approx(-250.0, rel=1e-6)
    assert r.member_forces["c2"].N == pytest.approx(-250.0, rel=1e-6)


def test_rotation_invariance():
    """Member forces do not depend on how the structure is oriented in space."""
    def build(R):
        fr = Frame()
        pts = {"A": (0, 0, 0), "B": (300, 0, 200), "C": (500, 100, 0)}
        for n, p in pts.items():
            fr.add_node(n, R @ np.array(p, float))
        s = tube()
        fr.add_member("AB", "A", "B", s, ref=R @ np.array([0, 0, 1.0]))
        fr.add_member("BC", "B", "C", s, ref=R @ np.array([0, 0, 1.0]))
        fr.fix("A", ("ux", "uy", "uz", "rx", "ry", "rz"))
        fr.fix("C", ("ux", "uy", "uz"))
        fr.add_load("B", R @ np.array([100.0, -50.0, -300.0]))
        return fr.solve()

    c, s_ = math.cos(0.7), math.sin(0.7)
    R = np.array([[c, -s_, 0], [s_, c, 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, c, -s_], [0, s_, c]])
    r0, r1 = build(np.eye(3)), build(R)
    for m in ("AB", "BC"):
        assert r1.member_forces[m].N == pytest.approx(r0.member_forces[m].N, rel=1e-8)
        assert r1.member_forces[m].M_max == pytest.approx(r0.member_forces[m].M_max, rel=1e-8)
        assert abs(r1.member_forces[m].T) == pytest.approx(abs(r0.member_forces[m].T), rel=1e-6, abs=1e-6)


def test_mechanism_detected():
    fr = Frame()
    fr.add_node("A", (0, 0, 0))
    fr.add_node("B", (100, 0, 0))
    fr.add_member("M", "A", "B", tube())
    fr.fix("A", ("ux", "uy", "uz"))  # free to rotate: mechanism
    fr.add_load("B", (0, 0, 1.0))
    with pytest.raises(np.linalg.LinAlgError):
        fr.solve()


def test_offset_load_moment():
    fr = Frame()
    fr.add_node("A", (0, 0, 0))
    fr.add_offset_load("A", (100.0, 0, 0), (0, 0, -10.0))
    # r x F = (100,0,0) x (0,0,-10) = (0, 1000, 0)
    assert np.allclose(fr.loads["A"], [0, 0, -10, 0, 1000, 0])
