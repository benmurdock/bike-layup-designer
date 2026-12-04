"""Classical laminate theory (CLT) for tube walls.

Frame-agnostic; no build numbers. Units: MPa, mm, N/mm (resultants), N·mm/mm.

Conventions (docs/glossary.md):
- Laminate axes x (tube axis) and θ (hoop) in the wall plane; ply axes 1 (fibre),
  2 (in-plane transverse). Ply angle measured from the tube axis towards the hoop
  direction.
- Engineering shear strain γ (not tensor strain).
- Plies are listed from the INSIDE surface outward; z is measured from the wall
  mid-plane and is positive outward, so ply 0 sits at the most negative z.

A ply is described by a `Ply` (properties) plus an angle. Woven fabric is handled as
ONE fabric ply with its own E1 ≈ E2 properties (skill composite-tube-analysis §1);
the evaluator's material layer supplies those properties.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np


@dataclass(frozen=True)
class Ply:
    """In-plane ply properties (MPa, mm, g/mm³).

    kind: 'UD' (unidirectional), 'FABRIC' (woven, both 1 and 2 are fibre directions)
    or 'ISO' (isotropic, e.g. a metal tube run through the same path).
    Strengths are positive magnitudes; None where not available (validation plies).
    """
    E1: float
    E2: float
    G12: float
    nu12: float
    t: float
    kind: str = "UD"
    density: float | None = None
    Xt: float | None = None
    Xc: float | None = None
    Yt: float | None = None
    Yc: float | None = None
    S12: float | None = None
    name: str = ""
    meta: dict = field(default_factory=dict, compare=False, hash=False)

    @property
    def nu21(self) -> float:
        return self.nu12 * self.E2 / self.E1


def isotropic_ply(E: float, G: float, t: float, density: float | None = None, name: str = "") -> Ply:
    """Isotropic 'ply' from E and G carried separately (D-016): nu = E/(2G) - 1."""
    return Ply(E1=E, E2=E, G12=G, nu12=E / (2.0 * G) - 1.0, t=t, kind="ISO", density=density, name=name)


def q_matrix(p: Ply) -> np.ndarray:
    """Reduced stiffness Q in ply axes [σ1, σ2, τ12] = Q [ε1, ε2, γ12]."""
    d = 1.0 - p.nu12 * p.nu21
    return np.array([[p.E1 / d, p.nu12 * p.E2 / d, 0.0],
                     [p.nu12 * p.E2 / d, p.E2 / d, 0.0],
                     [0.0, 0.0, p.G12]])


def strain_rotation(theta_deg: float) -> np.ndarray:
    """T_ε: [ε1, ε2, γ12] = T_ε [εx, εθ, γxθ] (engineering shear)."""
    c, s = math.cos(math.radians(theta_deg)), math.sin(math.radians(theta_deg))
    return np.array([[c * c, s * s, s * c],
                     [s * s, c * c, -s * c],
                     [-2 * s * c, 2 * s * c, c * c - s * s]])


def qbar(p: Ply, theta_deg: float) -> np.ndarray:
    """Transformed reduced stiffness Q̄ = T_εᵀ Q T_ε in laminate axes."""
    T = strain_rotation(theta_deg)
    return T.T @ q_matrix(p) @ T


@dataclass
class Laminate:
    plies: list            # list[Ply], inside -> outside
    angles: list           # degrees
    A: np.ndarray
    B: np.ndarray
    D: np.ndarray
    z: np.ndarray          # ply interface z (len n+1), mid-plane = 0, positive outward
    t: float

    @property
    def a(self) -> np.ndarray:
        """Membrane compliance A⁻¹ (B ignored; see effective())."""
        return np.linalg.inv(self.A)


def laminate(plies, angles) -> Laminate:
    if len(plies) != len(angles) or not plies:
        raise ValueError("need one angle per ply and at least one ply")
    t = np.array([p.t for p in plies], dtype=float)
    z = np.concatenate([[0.0], np.cumsum(t)]) - t.sum() / 2.0
    A = np.zeros((3, 3)); B = np.zeros((3, 3)); D = np.zeros((3, 3))
    for k, (p, th) in enumerate(zip(plies, angles)):
        Qb = qbar(p, th)
        A += Qb * (z[k + 1] - z[k])
        B += Qb * (z[k + 1] ** 2 - z[k] ** 2) / 2.0
        D += Qb * (z[k + 1] ** 3 - z[k] ** 3) / 3.0
    return Laminate(list(plies), [float(a) for a in angles], A, B, D, z, float(t.sum()))


def effective(lam: Laminate) -> dict:
    """Effective membrane wall moduli (skill §3): Ex = 1/(t a11), Eθ = 1/(t a22),
    Gxθ = 1/(t a66), νxθ = -a12/a11. Uses A⁻¹ only: a closed tube wall cannot take
    the free curvature that B would produce in a flat plate, so membrane behaviour
    is governed by A. Any B is reported by coupling(), never ignored silently."""
    a = lam.a
    t = lam.t
    return {"Ex": 1.0 / (t * a[0, 0]), "Etheta": 1.0 / (t * a[1, 1]),
            "Gxtheta": 1.0 / (t * a[2, 2]), "nu_xtheta": -a[0, 1] / a[0, 0], "t": t}


def coupling(lam: Laminate, tol: float = 1e-6) -> dict:
    """Coupling flags. 'unbalanced' when |A16| or |A26| > tol·A11 (shear-extension);
    'unsymmetric' when max|B| > tol·A11·t (extension-bending); 'bend_twist' when
    |D16|,|D26| > tol·D11."""
    A, B, D, t = lam.A, lam.B, lam.D, lam.t
    a16 = max(abs(A[0, 2]), abs(A[1, 2])) / A[0, 0]
    b = float(np.max(np.abs(B))) / (A[0, 0] * t)
    d16 = max(abs(D[0, 2]), abs(D[1, 2])) / D[0, 0]
    return {"unbalanced": a16 > tol, "unsymmetric": b > tol, "bend_twist": d16 > tol,
            "A16_rel": a16, "B_rel": b, "D16_rel": d16}


def membrane_state_from_beam(a: np.ndarray, eps_x, gamma_xt):
    """Given the axial strain εx and shear strain γxθ imposed on the wall by beam
    action, with zero hoop resultant (Nθ = 0, free hoop contraction), return
    (εx, εθ, γxθ). Solves εx = a11 Nx + a16 Nxθ, γ = a16 Nx + a66 Nxθ for (Nx, Nxθ)
    and then εθ = a12 Nx + a26 Nxθ. Vectorised over array inputs. Handles
    unbalanced walls (a16 ≠ 0)."""
    eps_x = np.asarray(eps_x, float); gamma_xt = np.asarray(gamma_xt, float)
    M = np.array([[a[0, 0], a[0, 2]], [a[2, 0], a[2, 2]]])
    Minv = np.linalg.inv(M)
    Nx = Minv[0, 0] * eps_x + Minv[0, 1] * gamma_xt
    Nxt = Minv[1, 0] * eps_x + Minv[1, 1] * gamma_xt
    eps_t = a[1, 0] * Nx + a[1, 2] * Nxt
    return eps_x, eps_t, gamma_xt


def ply_strains(theta_deg: float, eps_x, eps_t, gamma_xt):
    """Laminate-axis strains -> ply-axis (ε1, ε2, γ12). Vectorised."""
    T = strain_rotation(theta_deg)
    e = np.stack([np.asarray(eps_x, float), np.asarray(eps_t, float), np.asarray(gamma_xt, float)])
    out = np.tensordot(T, e, axes=1)
    return out[0], out[1], out[2]


def ply_axial_shear_moduli(lam: Laminate):
    """Per-ply effective axial and shear moduli inside the laminate (used for the
    ply-by-ply, position-aware tube stiffness). Under the laminate's own uniaxial
    state (Nx only) ply k carries σx,k = (Q̄_k ε⁰)_x, so E_k = σx,k / εx⁰; likewise
    G_k under Nxθ only. By construction Σ E_k t_k = 1/a11 and Σ G_k t_k = 1/a66."""
    a = lam.a
    e_ax = a @ np.array([1.0, 0.0, 0.0])
    e_sh = a @ np.array([0.0, 0.0, 1.0])
    Ek, Gk = [], []
    for p, th in zip(lam.plies, lam.angles):
        Qb = qbar(p, th)
        Ek.append((Qb @ e_ax)[0] / e_ax[0])
        Gk.append((Qb @ e_sh)[2] / e_sh[2])
    return np.array(Ek), np.array(Gk)


# ------------------------------------------------------------------ failure
def tsai_wu(p: Ply, s1, s2, t12):
    """Tsai-Wu (plane stress) with F12* = -1/2 (secondary check, D-003).

    Returns (index, strength_ratio): index = F_i σ_i + F_ij σ_i σ_j at the applied
    stress (≤ 1 passes); strength_ratio R solves a R² + b R = 1 (load multiplier to
    first-ply failure; margin = R - 1). Vectorised."""
    if None in (p.Xt, p.Xc, p.Yt, p.Yc, p.S12) or min(p.Xt, p.Xc, p.Yt, p.Yc, p.S12) <= 0:
        raise ValueError("ply has no (positive) strengths")
    F1 = 1 / p.Xt - 1 / p.Xc; F2 = 1 / p.Yt - 1 / p.Yc
    F11 = 1 / (p.Xt * p.Xc); F22 = 1 / (p.Yt * p.Yc); F66 = 1 / p.S12 ** 2
    F12 = -0.5 * math.sqrt(F11 * F22)
    s1, s2, t12 = (np.asarray(v, float) for v in (s1, s2, t12))
    a = F11 * s1 ** 2 + F22 * s2 ** 2 + F66 * t12 ** 2 + 2 * F12 * s1 * s2
    b = F1 * s1 + F2 * s2
    idx = a + b
    with np.errstate(divide="ignore", invalid="ignore"):
        R = np.where(a > 1e-30, (-b + np.sqrt(b * b + 4 * a)) / (2 * a),
                     np.where(b > 0, 1.0 / np.where(b > 0, b, 1.0), np.inf))
    return idx, R
