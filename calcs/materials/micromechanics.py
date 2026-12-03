"""Micromechanics for unidirectional and woven plies.

Frame-agnostic. Units: MPa for moduli and strengths, mm for thickness,
g/cm³ for density, g/m² for areal weight, fractions (0-1) for Vf unless a
name says _pct. See library/materials/METHOD.md for equations and sources.
"""
from __future__ import annotations

import math

OZ_PER_SQYD_TO_GSM = 28.349523125 / 0.83612736  # 1 oz / 1 yd² in g/m² = 33.906


def oz_per_sqyd_to_gsm(oz: float) -> float:
    """Convert areal weight from oz/yd² to g/m²."""
    return oz * OZ_PER_SQYD_TO_GSM


def shear_modulus_isotropic(E: float, nu: float) -> float:
    """G = E / (2 (1 + ν)) for an isotropic material."""
    return E / (2.0 * (1.0 + nu))


# --------------------------------------------------------------------------
# Elastic properties
# --------------------------------------------------------------------------

def rule_of_mixtures(p_f: float, p_m: float, vf: float, vm: float | None = None) -> float:
    """Voigt rule of mixtures. vm defaults to 1 - vf (no voids)."""
    if vm is None:
        vm = 1.0 - vf
    return vf * p_f + vm * p_m


def inverse_rule_of_mixtures(p_f: float, p_m: float, vf: float) -> float:
    """Reuss (series) rule: 1/P = vf/Pf + (1-vf)/Pm. Kaw eqs. 3.46 / 3.89."""
    return 1.0 / (vf / p_f + (1.0 - vf) / p_m)


def halpin_tsai(p_f: float, p_m: float, vf: float, xi: float) -> float:
    """Halpin-Tsai: P/Pm = (1 + ξηVf)/(1 - ηVf), η = (Pf/Pm - 1)/(Pf/Pm + ξ)."""
    ratio = p_f / p_m
    eta = (ratio - 1.0) / (ratio + xi)
    return p_m * (1.0 + xi * eta * vf) / (1.0 - eta * vf)


def hewitt_malherbe_xi(vf: float, base: float) -> float:
    """Hewitt & de Malherbe reinforcing factor ξ = base + 40 Vf^10.

    base = 2 for E2, 1 for G12 (circular fibres in square array).
    """
    return base + 40.0 * vf ** 10


def chamis_transverse_modulus(Ef2: float, Em: float, kf: float) -> float:
    """Chamis (NASA TM-83320): E22 = Em / (1 - sqrt(kf) (1 - Em/Ef22))."""
    return Em / (1.0 - math.sqrt(kf) * (1.0 - Em / Ef2))


def chamis_shear_modulus(Gf12: float, Gm: float, kf: float) -> float:
    """Chamis (NASA TM-83320): G12 = Gm / (1 - sqrt(kf) (1 - Gm/Gf12))."""
    return Gm / (1.0 - math.sqrt(kf) * (1.0 - Gm / Gf12))


def chamis_matrix_strength_factor(p_f: float, p_m: float, kf: float) -> float:
    """Chamis (NASA TM-83320) matrix-dominated strength factor.

    S = [1 - (sqrt(kf) - kf)(1 - Pm/Pf)] * Sm, with P = E22 for transverse
    tension/compression and P = G12 for in-plane shear.
    """
    return 1.0 - (math.sqrt(kf) - kf) * (1.0 - p_m / p_f)


# --------------------------------------------------------------------------
# Geometry and density
# --------------------------------------------------------------------------

def ply_thickness(areal_weight_gsm: float, fiber_density_gcc: float, vf: float) -> float:
    """Cured ply thickness in mm: t = areal weight / (ρf · Vf).

    g/m² ÷ (g/cm³ × 1e6 cm³/m³) gives m; × 1000 gives mm.
    """
    return areal_weight_gsm / (fiber_density_gcc * 1000.0 * vf)


def vf_from_thickness(areal_weight_gsm: float, fiber_density_gcc: float, thickness_mm: float) -> float:
    """Inverse of ply_thickness: Vf from measured cured thickness per ply."""
    return areal_weight_gsm / (fiber_density_gcc * 1000.0 * thickness_mm)


def ply_density(vf: float, void_frac: float, rho_f: float, rho_m: float) -> float:
    """ρ = Vf ρf + (1 - Vf - Vv) ρm, in g/cm³."""
    return vf * rho_f + (1.0 - vf - void_frac) * rho_m


def tow_linear_density_tex(areal_weight_gsm: float, ends_per_cm_dir1: float,
                           ends_per_cm_dir2: float) -> float:
    """Tow linear density (tex = g/km) implied by a woven fabric's areal weight.

    Assumes both directions use the same tow. Fibre mass per m² = (ends1 + ends2)
    per cm × 100 cm/m × tow mass per metre.
    """
    tows_per_m = (ends_per_cm_dir1 + ends_per_cm_dir2) * 100.0
    grams_per_m = areal_weight_gsm / tows_per_m
    return grams_per_m * 1000.0


# --------------------------------------------------------------------------
# Strength
# --------------------------------------------------------------------------

def kink_band_compressive_strength(G12: float, tau_y: float, phi0_deg: float) -> float:
    """Budiansky / Budiansky-Fleck (1993) kinking strength for an elastic-perfectly
    plastic composite: σc = τy / (γy + φ0), with γy = τy / G12.

    With φ0 = 0 this reduces to the Rosen shear limit σc = G12.
    """
    gamma_y = tau_y / G12
    return tau_y / (gamma_y + math.radians(phi0_deg))


# --------------------------------------------------------------------------
# Woven fabric as a balanced 0/90 cross-ply (CLT, in-plane)
# --------------------------------------------------------------------------

def crossply_inplane(E1: float, E2: float, G12: float, nu12: float) -> dict:
    """In-plane engineering constants of a balanced, symmetric 0/90 cross-ply
    with equal thickness in each direction (CLT A-matrix / t).

    Returns E (= Ex = Ey), nu (= νxy), G (= Gxy).
    """
    nu21 = nu12 * E2 / E1
    d = 1.0 - nu12 * nu21
    Q11 = E1 / d
    Q22 = E2 / d
    Q12 = nu12 * E2 / d
    A11 = 0.5 * (Q11 + Q22)
    A12 = Q12
    E = A11 - A12 ** 2 / A11
    nu = A12 / A11
    return {"E": E, "nu": nu, "G": G12}
