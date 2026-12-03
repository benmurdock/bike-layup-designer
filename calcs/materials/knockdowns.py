"""Knockdown models: voids, hot/wet, shrink-tape pressure.

See library/materials/METHOD.md for sources. Frame-agnostic.
"""
from __future__ import annotations

import math


def c_to_f(t_c: float) -> float:
    return t_c * 9.0 / 5.0 + 32.0


def f_to_c(t_f: float) -> float:
    return (t_f - 32.0) * 5.0 / 9.0


def judd_wright_factor(void_pct: float, rate_pct_per_pct: float = 7.0,
                       knee_pct: float = 4.0, rate_factor_beyond_knee: float = 0.5,
                       scale: float = 1.0) -> float:
    """Strength retention for a void content (in %).

    Judd & Wright (1978): about 7 % loss per 1 % voids up to ~4 %, slower
    beyond (here: half the rate, an assumption). `scale` multiplies the whole
    rate (e.g. 0.5 for fibre-dominated tension). Never below 0.
    """
    r = rate_pct_per_pct / 100.0 * scale
    first = min(void_pct, knee_pct)
    beyond = max(void_pct - knee_pct, 0.0)
    loss = r * first + r * rate_factor_beyond_knee * beyond
    return max(1.0 - loss, 0.0)


def void_modulus_factor(void_pct: float, coeff: float) -> float:
    """Matrix-dominated modulus retention (1 - k·Vv), Vv as a fraction."""
    return max(1.0 - coeff * void_pct / 100.0, 0.0)


def chamis_wet_tg_c(tg_dry_c: float, moisture_pct: float,
                    a: float = 0.005, b: float = 0.10) -> float:
    """Chamis wet Tg: Tgw = (a M² - b M + 1) Tgd, evaluated in °F as in Chamis's
    worked examples, returned in °C. M = moisture in the resin, weight %.

    D-014: a = 0.005 (TM-83320 as usually quoted) gives a LOWER wet Tg than the
    a = 0.01 OCR reading of TM-82882, so 0.005 is the default.
    """
    tgd_f = c_to_f(tg_dry_c)
    factor = a * moisture_pct ** 2 - b * moisture_pct + 1.0
    return f_to_c(factor * tgd_f)


def chamis_hygrothermal_retention(tg_dry_c: float, moisture_pct: float,
                                  t_c: float, t_ref_c: float) -> float:
    """Chamis matrix property retention P/P0 = sqrt((Tgw - T)/(Tgd - T0)).

    Differences are scale-free, so °C is used; Tgw comes from chamis_wet_tg_c.
    Returns 0 if T >= Tgw (the model has no meaning at or above wet Tg).
    """
    tgw = chamis_wet_tg_c(tg_dry_c, moisture_pct)
    num = tgw - t_c
    den = tg_dry_c - t_ref_c
    if num <= 0.0:
        return 0.0
    return min(math.sqrt(num / den), 1.0)


def material_operating_limit_c(tg_wet_c: float, margin_c: float = 28.0) -> float:
    """Common practice: material operating limit = wet Tg - 28 °C (50 °F)."""
    return tg_wet_c - margin_c


def shrink_tape_pressure(force_per_width_n_per_mm: float, layers: float,
                         radius_mm: float) -> float:
    """Thin-ring pressure from wound tape tension: p = n · F_w / R (MPa).

    F_w = tape tension per unit tape width (N/mm), n = layers over a point.
    """
    return layers * force_per_width_n_per_mm / radius_mm


# --------------------------------------------------------------------------
# Moisture and temperature helpers added in run R-004 (see HEAT.md)
# --------------------------------------------------------------------------

def moisture_at_rh(m_saturation_pct: float, rh_fraction: float, exponent: float = 1.0) -> float:
    """Equilibrium moisture at relative humidity RH from the water-saturation value.

    M(RH) = M_sat · RH^b. b = 1 is Henry's law. Measured epoxies usually have
    b ≥ 1 (e.g. Le Guen-Geffroy et al. 2019: 1.0 % at 50 % RH, 1.7 % at 75 % RH),
    so b = 1 gives the HIGHER (conservative, D-014) moisture at RH < 1.
    """
    if not 0.0 <= rh_fraction <= 1.0:
        raise ValueError("rh_fraction must be in [0, 1]")
    return m_saturation_pct * rh_fraction ** exponent


def tg_wet_linear_c(tg_dry_c: float, moisture_pct: float, slope_c_per_pct: float) -> float:
    """Wet Tg from a measured linear depression slope (°C per % moisture). Cross-check only."""
    return tg_dry_c - slope_c_per_pct * moisture_pct


def temperature_for_retention_c(tg_dry_c: float, moisture_pct: float, retention: float,
                                t_ref_c: float) -> float:
    """Inverse of chamis_hygrothermal_retention: the temperature at which P/P0 = retention."""
    if not 0.0 <= retention <= 1.0:
        raise ValueError("retention must be in [0, 1]")
    tgw = chamis_wet_tg_c(tg_dry_c, moisture_pct)
    return tgw - retention ** 2 * (tg_dry_c - t_ref_c)
