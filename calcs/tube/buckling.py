"""Local (shell) and global buckling of laminated tubes.

Frame-agnostic. Units: N, mm, MPa. B (stretch-bend coupling) is neglected in the
shell formulas (reported separately by clt.coupling).

Classical axial buckling (orthotropic Donnell shell, simply supported, symmetric
wall): for axial half-wave number α = mπ/L and circumferential β = n/R,
    Nx·α² = D11 α⁴ + 2(D12 + 2D66) α²β² + D22 β⁴ + (α⁴/R²) / [a22 α⁴ + (2a12 + a66) α²β² + a11 β⁴]
minimised over m ≥ 1 and n ∈ {0} ∪ [4, n_max] (a = A⁻¹). For an isotropic wall this
reproduces Nx = 2·sqrt(D·Et)/R (Timoshenko & Gere, Theory of Elastic Stability,
§11.4; NASA SP-8007). Low n (1-3) are excluded: Donnell is not valid there, and
the whole-tube (column) mode is checked separately with Euler.

Bending: SP-8007 takes the classical critical peak compressive resultant in bending
equal to the axial one, with its own knockdown. Mcr = Nx,cr / (Ex·t · max bending
strain per unit moment at mid-wall).

Torsion: long-cylinder lower bound (Timoshenko & Gere §11.12, isotropic
τcr = E(t/R)^{3/2} / (3√2 (1-ν²)^{3/4})), written for an orthotropic wall as
    Nxθ,cr = 12^{3/4}/(3√2) · D22^{3/4} · (1/a11)^{1/4} / R^{3/2}
(hoop bending + axial stretching govern the long-tube mode; reduces exactly to the
isotropic formula). Moderate-length tubes buckle at higher torque, so this is
conservative for any length. ASSUMPTION: the orthotropic generalisation is ours
(verifier to check); the isotropic limit is tested.

Brazier ovalisation limit moment (Brazier 1927; isotropic
M = (2√2/9)·π·E·R·t²/√(1-ν²)) written for an orthotropic wall as
    M_br = (2√2/9)·π·R·sqrt(12·(1/a11)·D22)
(axial stretching + hoop bending; reduces exactly to the isotropic formula).

Knockdowns (NASA SP-8007, as recorded in the build's REQ-*-BUCKLING-KNOCKDOWN):
γ_axial = 1 - c_a(1 - e^{-φ}), γ_bending = 1 - c_b(1 - e^{-φ}), φ = sqrt(R/t)/φ_div,
γ_torsion constant. Coefficients are inputs (parsed from the requirement record).
"""
from __future__ import annotations

import math

import numpy as np

from calcs.laminate import clt


def classical_axial_Nx(lam: clt.Laminate, R: float, L: float) -> dict:
    a = lam.a
    D = lam.D
    t = lam.t
    rt = math.sqrt(R * t)
    m_max = int(4 * L / rt) + 20
    n_max = int(6 * R / rt) + 20
    m = np.arange(1, m_max + 1, dtype=float)[:, None]
    n = np.concatenate([[0.0], np.arange(4, n_max + 1, dtype=float)])[None, :]
    al = m * math.pi / L
    be = n / R
    a2, b2 = al ** 2, be ** 2
    Dt = D[0, 0] * a2 ** 2 + 2 * (D[0, 1] + 2 * D[2, 2]) * a2 * b2 + D[1, 1] * b2 ** 2
    Et = a[1, 1] * a2 ** 2 + (2 * a[0, 1] + a[2, 2]) * a2 * b2 + a[0, 0] * b2 ** 2
    Nx = (Dt + a2 ** 2 / R ** 2 / Et) / a2
    i, j = np.unravel_index(np.argmin(Nx), Nx.shape)
    return {"Nx": float(Nx[i, j]), "m": int(m[i, 0]), "n": int(n[0, j])}


def torsion_long_Nxt(lam: clt.Laminate, R: float) -> float:
    a = lam.a
    D22 = lam.D[1, 1]
    return 12 ** 0.75 / (3 * math.sqrt(2)) * D22 ** 0.75 * (1.0 / a[0, 0]) ** 0.25 / R ** 1.5


def brazier_moment(lam: clt.Laminate, R: float) -> float:
    a = lam.a
    return 2 * math.sqrt(2) / 9 * math.pi * R * math.sqrt(12 * (1.0 / a[0, 0]) * lam.D[1, 1])


def sp8007_knockdowns(R: float, t: float, kd: dict) -> dict:
    phi = math.sqrt(R / t) / kd["phi_div"]
    return {"phi": phi,
            "axial": 1 - kd["axial_c"] * (1 - math.exp(-phi)),
            "bending": 1 - kd["bending_c"] * (1 - math.exp(-phi)),
            "torsion": kd["torsion"]}


def euler_column(EI_min: float, L: float, K: float = 1.0) -> float:
    """Pinned-pinned (K = 1) Euler load of the whole tube; conservative for lugged ends."""
    return math.pi ** 2 * EI_min / (K * L) ** 2


def interaction_load_factor(n_ratio: float, m_ratio: float, t_ratio: float) -> float:
    """λ such that λ(N/Ncr + M/Mcr) + λ²(T/Tcr)² = 1 (loads already include FoS).
    Margin = λ - 1. Returns inf for zero load."""
    lin = max(n_ratio, 0.0) + max(m_ratio, 0.0)
    q = t_ratio ** 2
    if q <= 0:
        return math.inf if lin <= 0 else 1.0 / lin
    return (-lin + math.sqrt(lin * lin + 4 * q)) / (2 * q)
