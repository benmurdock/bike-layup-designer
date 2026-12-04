"""CLT tests: published textbook cases, hand checks, sanity limits (skill §7-8)."""
import math
from pathlib import Path

import numpy as np
import pytest
import yaml

from calcs.laminate import clt

REF = {r["id"]: r for r in yaml.safe_load((Path(__file__).parent / "data" / "reference-cases.yaml").read_text())["records"]}


def _ply(d, t=1.0, kind="UD"):
    return clt.Ply(E1=d["E1"], E2=d["E2"], G12=d["G12"], nu12=d["nu12"], t=t, kind=kind)


# ------------------------------------------------------------ published cases
def test_kaw_q_and_qbar_60():
    r = REF["REF-KAW-T300-5208"]
    p = _ply(r["inputs"])
    Q = clt.q_matrix(p)
    e = r["expected"]["Q"]
    tol = r["tolerance_rel"]
    assert Q[0, 0] == pytest.approx(e["Q11"], rel=tol)
    assert Q[0, 1] == pytest.approx(e["Q12"], rel=tol)
    assert Q[1, 1] == pytest.approx(e["Q22"], rel=tol)
    assert Q[2, 2] == pytest.approx(e["Q66"], rel=tol)
    Qb = clt.qbar(p, 60.0)
    e = r["expected"]["Qbar_60"]
    for (i, j), k in {(0, 0): "Q11", (0, 1): "Q12", (1, 1): "Q22", (0, 2): "Q16", (1, 2): "Q26", (2, 2): "Q66"}.items():
        assert Qb[i, j] == pytest.approx(e[k], rel=tol), k
    assert np.allclose(Qb, Qb.T)


def test_tsai_invariants_and_quasi_isotropic():
    r = REF["REF-TSAI-T300-5208-INVARIANTS"]
    p = _ply(r["inputs"], t=0.125)
    Q = clt.q_matrix(p)
    U1 = (3 * Q[0, 0] + 3 * Q[1, 1] + 2 * Q[0, 1] + 4 * Q[2, 2]) / 8
    U4 = (Q[0, 0] + Q[1, 1] + 6 * Q[0, 1] - 4 * Q[2, 2]) / 8
    U5 = (Q[0, 0] + Q[1, 1] - 2 * Q[0, 1] + 4 * Q[2, 2]) / 8
    e, tol = r["expected"], r["tolerance_rel"]
    assert (U1, U4, U5) == pytest.approx((e["U1"], e["U4"], e["U5"]), rel=tol)
    lam = clt.laminate([p] * 8, [0, 45, -45, 90, 90, -45, 45, 0])
    eff = clt.effective(lam)
    assert eff["Ex"] == pytest.approx(e["Ex_quasi_isotropic"], rel=tol)
    assert eff["Etheta"] == pytest.approx(e["Ex_quasi_isotropic"], rel=tol)
    assert eff["Gxtheta"] == pytest.approx(e["Gxy_quasi_isotropic"], rel=tol)
    # skill §7: quasi-isotropic carbon/epoxy Ex roughly 0.3-0.4 E1
    assert 0.3 <= eff["Ex"] / p.E1 <= 0.4
    c = clt.coupling(lam)
    assert not c["unbalanced"] and not c["unsymmetric"]


# ------------------------------------------------------------ hand checks
def test_two_ply_cross_ply_B_by_hand():
    p = _ply(REF["REF-KAW-T300-5208"]["inputs"], t=0.2)
    lam = clt.laminate([p, p], [0, 90])
    Q = clt.q_matrix(p)
    # z = -t, 0, t: B11 = 1/2 [Q11 (0 - t²) + Q22 (t² - 0)]
    assert lam.B[0, 0] == pytest.approx(0.5 * 0.2 ** 2 * (Q[1, 1] - Q[0, 0]))
    assert lam.A[0, 0] == pytest.approx(0.2 * (Q[0, 0] + Q[1, 1]))
    assert clt.coupling(lam)["unsymmetric"]
    assert not clt.coupling(lam)["unbalanced"]


def test_unbalanced_flag_and_fabric_45_is_balanced():
    p = _ply(REF["REF-KAW-T300-5208"]["inputs"], t=0.2)
    assert clt.coupling(clt.laminate([p, p], [30, 30]))["unbalanced"]
    assert not clt.coupling(clt.laminate([p, p], [30, -30]))["unbalanced"]
    fab = clt.Ply(E1=60000, E2=60000, G12=4000, nu12=0.05, t=0.3, kind="FABRIC")
    assert not clt.coupling(clt.laminate([fab], [45]))["unbalanced"]
    assert clt.coupling(clt.laminate([fab], [30]))["unbalanced"]


def test_single_ply_and_isotropic():
    p = _ply(REF["REF-KAW-T300-5208"]["inputs"], t=0.5)
    eff = clt.effective(clt.laminate([p], [0]))
    assert eff["Ex"] == pytest.approx(p.E1)
    assert eff["Etheta"] == pytest.approx(p.E2)
    assert eff["Gxtheta"] == pytest.approx(p.G12)     # skill §7: only-0° layup has Gxθ = G12
    iso = clt.isotropic_ply(200000.0, 80000.0, 1.0)
    e = clt.effective(clt.laminate([iso] * 3, [0, 37, -80]))
    assert e["Ex"] == pytest.approx(200000.0)
    assert e["Gxtheta"] == pytest.approx(80000.0)
    assert e["nu_xtheta"] == pytest.approx(0.25)


def test_gxtheta_maximised_by_pm45():
    p = _ply(REF["REF-KAW-T300-5208"]["inputs"], t=0.2)
    g = {a: clt.effective(clt.laminate([p, p], [a, -a]))["Gxtheta"] for a in range(0, 91, 5)}
    assert max(g, key=g.get) == 45


def test_ex_between_e2_and_e1():
    p = _ply(REF["REF-KAW-T300-5208"]["inputs"], t=0.2)
    for a in range(0, 91, 15):
        ex = clt.effective(clt.laminate([p, p], [a, -a]))["Ex"]
        assert p.E2 * (1 - 1e-9) <= ex <= p.E1 * (1 + 1e-9)


def test_ply_moduli_sum_to_laminate():
    p = _ply(REF["REF-KAW-T300-5208"]["inputs"], t=0.2)
    lam = clt.laminate([p] * 4, [0, 45, -45, 90])
    Ek, Gk = clt.ply_axial_shear_moduli(lam)
    eff = clt.effective(lam)
    assert (Ek * 0.2).sum() == pytest.approx(eff["Ex"] * lam.t)
    assert (Gk * 0.2).sum() == pytest.approx(eff["Gxtheta"] * lam.t)


def test_membrane_state_isotropic_poisson_and_rotation():
    iso = clt.isotropic_ply(100000.0, 40000.0, 1.0)  # nu = 0.25
    lam = clt.laminate([iso], [0])
    ex, et, g = clt.membrane_state_from_beam(lam.a, 1e-3, 2e-3)
    assert float(et) == pytest.approx(-0.25e-3)
    # pure shear γ at 45°: ε1 = γ/2, ε2 = -γ/2
    e1, e2, g12 = clt.ply_strains(45.0, 0.0, 0.0, 2e-3)
    assert float(e1) == pytest.approx(1e-3) and float(e2) == pytest.approx(-1e-3) and abs(float(g12)) < 1e-15


def test_strain_rotation_energy_invariant():
    p = _ply(REF["REF-KAW-T300-5208"]["inputs"], t=1.0)
    eps = np.array([1e-3, -4e-4, 7e-4])
    for a in (0, 20, 45, 73):
        sig_lam = clt.qbar(p, a) @ eps
        e12 = clt.strain_rotation(a) @ eps
        sig12 = clt.q_matrix(p) @ e12
        assert sig_lam @ eps == pytest.approx(sig12 @ e12)


def test_tsai_wu_uniaxial():
    p = clt.Ply(E1=1, E2=1, G12=1, nu12=0.3, t=1, Xt=1000, Xc=600, Yt=40, Yc=150, S12=70)
    idx, R = clt.tsai_wu(p, 1000.0, 0.0, 0.0)
    assert float(idx) == pytest.approx(1.0) and float(R) == pytest.approx(1.0)
    idx, R = clt.tsai_wu(p, -300.0, 0.0, 0.0)
    assert float(R) == pytest.approx(2.0)
    idx, R = clt.tsai_wu(p, 0.0, 0.0, 35.0)
    assert float(R) == pytest.approx(2.0)
