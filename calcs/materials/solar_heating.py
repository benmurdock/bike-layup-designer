"""Solar heating of thin-walled tubes and flat surfaces (steady state).

Frame-agnostic. Used by generate_heat_effects.py to estimate how hot a
composite tube gets in sun, parked or moving. See library/materials/HEAT.md.

Units: SI inside this module (W, m, K, m/s) because the heat-transfer
correlations are written that way; public helpers that return temperatures
also offer °C. Inputs in mm are converted explicitly.

Sources (full references in HEAT.md):
- ASTM E1980-11 sec. 4.1 eq. 1: steady-state balance of a sunlit surface,
  a·I = ε·σ·(Ts⁴ - Tsky⁴) + hc·(Ts - Ta); standard conditions I = 1000 W/m²,
  Ta = 310 K, Tsky = 300 K, hc = 5 / 12 / 30 W/m²K (low / medium / high wind).
- Churchill & Bernstein (1977): forced convection, cylinder in cross-flow.
- Churchill & Chu (1975): natural convection, horizontal cylinder.
- Churchill (1977) mixed-convection blending Nu^n = Nu_F^n + Nu_N^n.
- Air properties: Incropera & DeWitt, Fundamentals of Heat and Mass
  Transfer, Table A.4 (1 atm), linear interpolation; cross-checked against
  Sutherland's law in the tests.
"""
from __future__ import annotations

import math

import numpy as np

SIGMA = 5.670374419e-8  # W/m²K⁴, Stefan-Boltzmann constant (CODATA 2018)
G0 = 9.80665            # m/s²
K0 = 273.15

# Incropera & DeWitt Table A.4, air at 1 atm: T [K], ν [m²/s], k [W/mK], α [m²/s], Pr
_AIR = [
    (250.0, 11.44e-6, 22.3e-3, 15.9e-6, 0.720),
    (300.0, 15.89e-6, 26.3e-3, 22.5e-6, 0.707),
    (350.0, 20.92e-6, 30.0e-3, 29.9e-6, 0.700),
    (400.0, 26.41e-6, 33.8e-3, 38.3e-6, 0.690),
]


def c_to_k(t_c: float) -> float:
    return t_c + K0


def k_to_c(t_k: float) -> float:
    return t_k - K0


def air_props(t_k: float) -> dict:
    """ν, k, α, Pr of air at 1 atm by linear interpolation in Table A.4."""
    tab = _AIR
    if t_k <= tab[0][0]:
        row = tab[0]
        return {"nu": row[1], "k": row[2], "alpha": row[3], "Pr": row[4]}
    for lo, hi in zip(tab, tab[1:]):
        if t_k <= hi[0]:
            f = (t_k - lo[0]) / (hi[0] - lo[0])
            vals = [lo[i] + f * (hi[i] - lo[i]) for i in range(1, 5)]
            return dict(zip(("nu", "k", "alpha", "Pr"), vals))
    row = tab[-1]
    return {"nu": row[1], "k": row[2], "alpha": row[3], "Pr": row[4]}


def nu_churchill_bernstein(re: float, pr: float) -> float:
    """Average Nusselt number, cylinder in cross-flow (valid Re·Pr > 0.2)."""
    if re <= 0.0:
        return 0.0
    a = 0.62 * re ** 0.5 * pr ** (1.0 / 3.0) / (1.0 + (0.4 / pr) ** (2.0 / 3.0)) ** 0.25
    return 0.3 + a * (1.0 + (re / 282000.0) ** 0.625) ** 0.8


def nu_churchill_chu_hcyl(ra: float, pr: float) -> float:
    """Average Nusselt number, natural convection, horizontal cylinder (Ra ≤ 1e12)."""
    ra = max(ra, 0.0)
    return (0.60 + 0.387 * ra ** (1.0 / 6.0) / (1.0 + (0.559 / pr) ** (9.0 / 16.0)) ** (8.0 / 27.0)) ** 2


def h_cylinder(d_m: float, v_ms: float, ts_k: float, ta_k: float, n_mix: float = 4.0) -> dict:
    """Outside convective coefficient of a horizontal cylinder in air.

    Forced (Churchill-Bernstein) and natural (Churchill-Chu) Nusselt numbers
    are blended as Nu = (Nu_F^n + Nu_N^n)^(1/n). n = 4 is used for transverse
    flow over cylinders; it gives a lower h (hotter tube) than n = 3, so it is
    the conservative choice (owner rule D-014). Properties at film temperature.
    """
    tf = 0.5 * (ts_k + ta_k)
    p = air_props(tf)
    re = v_ms * d_m / p["nu"]
    nu_f = nu_churchill_bernstein(re, p["Pr"]) if v_ms > 0 else 0.0
    dt = abs(ts_k - ta_k)
    ra = G0 * (1.0 / tf) * dt * d_m ** 3 / (p["nu"] * p["alpha"])
    nu_n = nu_churchill_chu_hcyl(ra, p["Pr"])
    nu = (nu_f ** n_mix + nu_n ** n_mix) ** (1.0 / n_mix)
    return {"h": nu * p["k"] / d_m, "Re": re, "Ra": ra, "Nu_F": nu_f, "Nu_N": nu_n, "Nu": nu}


def flat_surface_temp_k(absorptance: float, emittance: float, irradiance: float,
                        ta_k: float, tsky_k: float, hc: float) -> float:
    """ASTM E1980 eq. 1 solved for Ts (bisection). Insulated back face."""
    def f(ts):
        return emittance * SIGMA * (ts ** 4 - tsky_k ** 4) + hc * (ts - ta_k) - absorptance * irradiance
    lo, hi = min(ta_k, tsky_k) - 50.0, ta_k + 300.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if f(mid) > 0.0:
            hi = mid
        else:
            lo = mid
    return 0.5 * (lo + hi)


def tube_temperature(d_mm: float, t_mm: float, k_hoop: float, absorptance: float,
                     emittance: float, g_beam: float, g_diffuse: float, albedo: float,
                     ta_c: float, tsky_c: float, v_ms: float, n: int = 72,
                     internal_radiation: bool = True, tol: float = 1e-6,
                     h_in: float | None = None) -> dict:
    """Steady circumferential temperature of a long thin-walled tube in sun.

    Sun beam perpendicular to the tube axis, striking the crown (θ = 0).
    Each wall node gets:
      absorbed  = a·[G_b·max(cos θ, 0) + G_d·(1 + cos θ)/2 + albedo·(G_b + G_d)·(1 - cos θ)/2]
      convection to air at Ta with one h for the whole tube (h_cylinder at the mean ΔT)
      radiation to sky (Tsky) over the view fraction (1 + cos θ)/2 and to ground (Ta) over (1 - cos θ)/2
      hoop conduction k_hoop·t·d²T/ds² through the wall
      internal grey-body radiation to the rest of the bore, 2-D view factor dF = ¼·sin(φ/2)·dφ
    The bore air is treated as still and non-conducting (conservative for the crown).
    h_in (W/m²K) is the inner-wall exchange coefficient between bore nodes: None (default)
    = linearised grey-body radiation 4·ε·σ·Tm³ (about 8 W/m²K at the temperatures of
    interest); a number fixes it; 0 or internal_radiation=False = adiabatic bore.
    Ground radiates at Ta (a hot pavement would add heat to the underside; the crown is
    little affected). Returns temperatures in °C.
    """
    R = d_mm / 2000.0
    tw = t_mm / 1000.0
    ta, tsky = c_to_k(ta_c), c_to_k(tsky_c)
    th = 2.0 * np.pi * np.arange(n) / n
    c = np.cos(th)
    q_abs = absorptance * (g_beam * np.clip(c, 0.0, None) + g_diffuse * (1 + c) / 2
                           + albedo * (g_beam + g_diffuse) * (1 - c) / 2)
    f_sky = (1 + c) / 2
    f_gnd = (1 - c) / 2
    dth = 2.0 * np.pi / n
    # internal view factors between nodes (rows sum to 1)
    phi = np.abs(th[:, None] - th[None, :])
    F = 0.25 * np.sin(phi / 2.0) * dth
    np.fill_diagonal(F, 0.0)
    F = F / F.sum(axis=1, keepdims=True)
    cond = k_hoop * tw / (R * dth) ** 2  # W/m²K between neighbours
    T = np.full(n, ta + 20.0)
    for _ in range(500):
        hconv = h_cylinder(2 * R, v_ms, float(T.mean()), ta)["h"]
        # linearise radiation about current T
        hr_sky = emittance * SIGMA * (T ** 2 + tsky ** 2) * (T + tsky)
        hr_gnd = emittance * SIGMA * (T ** 2 + ta ** 2) * (T + ta)
        A = np.zeros((n, n))
        b = q_abs.copy()
        diag = hconv + f_sky * hr_sky + f_gnd * hr_gnd
        b += hconv * ta + f_sky * hr_sky * tsky + f_gnd * hr_gnd * ta
        if internal_radiation and (h_in is None or h_in > 0.0):
            hri = 4.0 * emittance * SIGMA * T.mean() ** 3 if h_in is None else h_in
            A -= hri * F
            diag = diag + hri
        if k_hoop > 0.0:
            for i in range(n):
                A[i, (i - 1) % n] -= cond
                A[i, (i + 1) % n] -= cond
            diag = diag + 2 * cond
        A[np.diag_indices(n)] += diag
        Tn = np.linalg.solve(A, b)
        if np.max(np.abs(Tn - T)) < tol:
            T = Tn
            break
        T = 0.5 * (T + Tn)
    hc = h_cylinder(2 * R, v_ms, float(T.mean()), ta)
    # energy balance check (external)
    loss = (hc["h"] * (T - ta) + emittance * SIGMA * (f_sky * (T ** 4 - tsky ** 4) + f_gnd * (T ** 4 - ta ** 4)))
    imbalance = float((q_abs.sum() - loss.sum()) / q_abs.sum())
    h_in_used = 0.0 if not internal_radiation else (4.0 * emittance * SIGMA * T.mean() ** 3 if h_in is None else h_in)
    return {"T_c": T - K0, "h_in": float(h_in_used), "crown_c": float(T.max() - K0), "mean_c": float(T.mean() - K0),
            "min_c": float(T.min() - K0), "h_conv": hc["h"], "Re": hc["Re"], "Ra": hc["Ra"],
            "energy_imbalance": imbalance}


def lumped_time_constant_s(rho_kg_m3: float, cp_j_kgk: float, t_mm: float, h_total: float) -> float:
    """Thin-wall time constant τ = ρ·c·t / h_total (s): ~63 % of a step change in τ."""
    return rho_kg_m3 * cp_j_kgk * (t_mm / 1000.0) / h_total


def radiative_h(emittance: float, t_c: float, tenv_c: float) -> float:
    """Linearised radiation coefficient ε·σ·(T² + Te²)(T + Te), W/m²K."""
    t, te = c_to_k(t_c), c_to_k(tenv_c)
    return emittance * SIGMA * (t * t + te * te) * (t + te)
