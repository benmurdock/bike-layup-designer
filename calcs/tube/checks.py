"""Strength, stability, wall-rule and stiffness checks for one laminated tube.

Frame-agnostic. Margin convention (docs/glossary.md): MS = allowable /
(applied × FoS) - 1; MS ≥ 0 passes. Every result names the governing load case,
the location and the ply.

Strains (skill composite-tube-analysis §5): for tube loads N (axial), M (resultant
bending moment, direction unknown) and T (torque), at FoS × load:
  εx(ply k)  = N/EA ± M·b_k      b_k = max bending strain per unit M on the ply's
                                       OUTER boundary (round: r_k,out/EI)
  γxθ(ply k) = ± T·g_k           g_k = r_k,out/GJ (round) or Bredt (oval)
  εθ from the wall's membrane compliance with zero hoop resultant (clt.membrane_state_from_beam).
Because ply strains are linear and Tsai-Wu is convex in (εx, γxθ), the extremes
occur at the corners: N tension or compression × bending tension or compression side
× ±T. All 8 corners are checked for every ply. Using each ply's outer radius is
slightly conservative; residual thermal strains are not included.
"""
from __future__ import annotations

import math

import numpy as np

from calcs.laminate import clt
from calcs.tube import buckling as bk

BIN_ANGLES = {"0": 0.0, "+45": 45.0, "-45": -45.0, "90": 90.0}


def _corners(load: dict, fos: float):
    N_t = float(load.get("N_tension", 0.0) or 0.0)
    N_c = float(load.get("N_compression", 0.0) or 0.0)
    out = []
    for nlab, N in (("N tension", N_t), ("N compression", -N_c)):
        for sb, blab in ((1.0, "bending-tension side"), (-1.0, "bending-compression side")):
            for st, tlab in ((1.0, "+T"), (-1.0, "-T")):
                out.append((fos * N, sb, st, f"{nlab}, {blab}, {tlab}"))
    return out


def ply_states(section, load: dict, fos: float):
    """Laminate- and ply-axis strains (absolute, not µε) for all corners.
    Returns list over plies of dict with arrays of shape (8,)."""
    M = float(load.get("M", 0.0) or 0.0)
    T = float(load.get("T", 0.0) or 0.0)
    corners = _corners(load, fos)
    Nf = np.array([c[0] for c in corners]); sb = np.array([c[1] for c in corners]); st = np.array([c[2] for c in corners])
    a = section.lam.a
    res = []
    for k, (p, th) in enumerate(zip(section.lam.plies, section.lam.angles)):
        ex = Nf / section.EA + sb * fos * M * section.bend_factor[k]
        g = st * fos * T * section.shear_factor[k]
        ex, et, g = clt.membrane_state_from_beam(a, ex, g)
        e1, e2, g12 = clt.ply_strains(th, ex, et, g)
        res.append({"ex": ex, "et": et, "gxt": g, "e1": e1, "e2": e2, "g12": g12})
    return res, [c[3] for c in corners]


def _ratio(lim_t, lim_c, e):
    """allowable/|applied| with the sign-appropriate limit (strains in µε)."""
    e = np.asarray(e, float)
    lim = np.where(e >= 0, lim_t, lim_c)
    with np.errstate(divide="ignore"):
        return np.where(np.abs(e) > 0, lim / np.abs(e), np.inf)


def strength(section, limits: list, load: dict, fos: float, suffix: str, tsai_wu: bool = True) -> dict:
    """Ply-strain check (primary, D-003) and Tsai-Wu (secondary) for one load case.
    limits: per ply dict from materials.strain_limits (µε); suffix 'ult' or 'fat'."""
    states, labels = ply_states(section, load, fos)
    best = {"margin": math.inf}
    tw_best = {"margin": math.inf}
    for k, (s, lim, p) in enumerate(zip(states, limits, section.lam.plies)):
        comps = {
            "eps1": _ratio(lim[f"eps1_t_{suffix}"], lim[f"eps1_c_{suffix}"], s["e1"] * 1e6),
            "eps2": _ratio(lim[f"eps2_t_{suffix}"], lim[f"eps2_c_{suffix}"], s["e2"] * 1e6),
            "gamma12": _ratio(lim[f"gamma12_{suffix}"], lim[f"gamma12_{suffix}"], s["g12"] * 1e6),
        }
        for cname, r in comps.items():
            i = int(np.argmin(r))
            if r[i] - 1 < best["margin"]:
                key = {"eps1": "e1", "eps2": "e2", "gamma12": "g12"}[cname]
                val = float(s[key][i] * 1e6)
                lt = lim[f"{'gamma12' if cname == 'gamma12' else cname + ('_t' if val >= 0 else '_c')}_{suffix}"]
                best = {"margin": float(r[i] - 1), "ply": k, "component": cname,
                        "strain_ue": val, "limit_ue": float(lt), "location": labels[i]}
        if tsai_wu and p.Xt is not None:
            Q = clt.q_matrix(p)
            sig = Q @ np.stack([s["e1"], s["e2"], s["g12"]])
            idx, R = clt.tsai_wu(p, sig[0], sig[1], sig[2])
            i = int(np.argmin(R))
            if R[i] - 1 < tw_best["margin"]:
                tw_best = {"margin": float(R[i] - 1), "index": float(idx[i]), "ply": k, "location": labels[i],
                           "stress_MPa": [float(v) for v in sig[:, i]]}
    return {"strain": best, "tsai_wu": tw_best if tsai_wu else None}


def stability_capacities(section, length: float, kd_coeffs: dict) -> dict:
    """Knocked-down critical loads (N, N·mm) for local buckling, Brazier and column."""
    lam = section.lam
    R = section.r_mean
    cl = bk.classical_axial_Nx(lam, R, length)
    kd = bk.sp8007_knockdowns(R, section.t, kd_coeffs)
    Ext = section.eff["Ex"] * section.t
    bmax = float(np.max(section.bend_factor))       # outer-surface, worst direction (conservative)
    Nx_t = bk.torsion_long_Nxt(lam, R)
    return {
        "R": R, "t": section.t, "R_over_t": R / section.t, "knockdown": kd, "classical_mode": cl,
        "Ncr": kd["axial"] * cl["Nx"] * section.perimeter_mid,
        "Mcr": kd["bending"] * cl["Nx"] / (Ext * bmax),
        "Tcr": kd["torsion"] * Nx_t * 2 * section.area_mid,
        "M_brazier": kd["bending"] * bk.brazier_moment(lam, section.r_min_curv),
        "P_euler": bk.euler_column(min(section.EIy, section.EIz), length),
    }


def stability(cap: dict, load: dict, fos: float) -> dict:
    Nc = fos * float(load.get("N_compression", 0.0) or 0.0)
    M = fos * float(load.get("M", 0.0) or 0.0)
    T = fos * float(load.get("T", 0.0) or 0.0)
    nr, mr, tr = Nc / cap["Ncr"], M / cap["Mcr"], T / cap["Tcr"]
    lam = bk.interaction_load_factor(nr, mr, tr)
    return {
        "shell": {"margin": lam - 1, "interaction": nr + mr + tr ** 2, "N_ratio": nr, "M_ratio": mr, "T_ratio": tr},
        "brazier": {"margin": (cap["M_brazier"] / M - 1) if M > 0 else math.inf},
        "column": {"margin": (cap["P_euler"] / Nc - 1) if Nc > 0 else math.inf},
    }


# ------------------------------------------------------------------ wall rules
def direction_fractions(plies, angles) -> dict:
    """Thickness fraction in the 0, +45, -45, 90 bins. Fabric plies split half to
    the warp angle and half to warp+90 (a (0/90)f counts half to 0 and half to 90,
    a (±45)f half to each of ±45). Angles bin to the nearest of 0/±45/90 (mod 180)."""
    tot = sum(p.t for p in plies)
    fr = {k: 0.0 for k in BIN_ANGLES}

    def binof(a):
        a = ((a + 90.0) % 180.0) - 90.0       # (-90, 90]
        best, d = None, 1e9
        for k, b in BIN_ANGLES.items():
            dd = min(abs(a - b), 180 - abs(a - b))
            if dd < d:
                best, d = k, dd
        return best

    for p, a in zip(plies, angles):
        if p.kind == "FABRIC":
            fr[binof(a)] += p.t / 2 / tot
            fr[binof(a + 90)] += p.t / 2 / tot
        else:
            fr[binof(a)] += p.t / tot
    return fr


def wall_rules(plies, angles, t_min_case: float, rules: dict, R_over_t: float) -> list:
    out = []
    mw = rules.get("min_cured_wall_mm")
    if mw is not None:
        out.append(("WALL-MIN", t_min_case / mw - 1,
                    f"thinnest-case cured wall {t_min_case:.3f} mm vs minimum {mw} mm"))
    if "outer_ply" in rules:
        ok = plies[-1].kind == "FABRIC"
        out.append(("WALL-OUTER-FABRIC", 0.0 if ok else -1.0, "outermost ply is fabric" if ok else "outermost ply is NOT fabric"))
    if "inner_ply" in rules:
        ok = plies[0].kind == "FABRIC"
        out.append(("WALL-INNER-FABRIC", 0.0 if ok else -1.0, "innermost ply is fabric" if ok else "innermost ply is NOT fabric"))
    fr = direction_fractions(plies, angles)
    if "min_fraction_each_direction" in rules:
        worst = min(fr, key=fr.get)
        out.append(("WALL-10PCT", fr[worst] / 0.10 - 1,
                    "fractions " + ", ".join(f"{k}: {v:.0%}" for k, v in fr.items()) + f" (lowest {worst})"))
    if "hoop_content" in rules:
        out.append(("WALL-HOOP", fr["90"] / 0.10 - 1, f"hoop fraction {fr['90']:.0%} (>= 10 %)"))
    if "R_over_t" in rules:
        note = (f"R/t = {R_over_t:.1f} >= 10" if R_over_t >= 10 else
                f"R/t = {R_over_t:.1f} < 10: thick-tube correction applied (ply-by-ply radii for stiffness and strain)")
        out.append(("WALL-R-OVER-T", 0.0, note))
    return out


def sanity(section) -> list:
    """Skill §7 sanity limits. Returns a list of violation strings (empty = OK)."""
    v = []
    plies = section.lam.plies
    Ex, G = section.eff["Ex"], section.eff["Gxtheta"]
    e2min = min(min(p.E1, p.E2) for p in plies)
    e1max = max(max(p.E1, p.E2) for p in plies)
    if not (e2min * (1 - 1e-9) <= Ex <= e1max * (1 + 1e-9)):
        v.append(f"Ex {Ex:.0f} outside [{e2min:.0f}, {e1max:.0f}]")
    gmax = 0.0
    for p in plies:
        lam = clt.laminate([p, p], [45.0, -45.0])
        gmax = max(gmax, clt.effective(lam)["Gxtheta"])
    if G > gmax * (1 + 1e-9):
        v.append(f"Gxθ {G:.0f} exceeds the ±45 maximum {gmax:.0f}")
    return v
