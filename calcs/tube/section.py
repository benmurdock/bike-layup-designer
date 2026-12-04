"""Laminated tube section: mandrel + ordered plies -> wall, OD, EA, EI, GJ, mass.

Frame-agnostic. Units: mm, MPa, N, g. Reuses calcs/sections/tube.py for the
geometry of each ply annulus.

Shapes
- 'round': mandrel OD = tube ID. Each ply is an annulus; geometry from
  calcs.sections.tube.round_tube.
- 'oval' : elliptical mandrel (height along section z, width along y; in-plane
  bending of a vertically ovalised stay uses Iy, as in calcs/sections). Ply
  boundaries are the mandrel ellipse offset outward by the cumulative ply
  thickness (true constant-wall offsets); A and I by polygon integration (the
  same routine as calcs.sections.tube.elliptical_tube); J by Bredt-Batho on the
  mid-wall curve.

Stiffness (skill composite-tube-analysis §3-4)
- 'smeared': Ex·I, Gxθ·J, Ex·A with the wall's effective CLT moduli (the skill's
  formula; assumes the wall is homogeneous through its thickness).
- 'plywise': Σ E_k·I_k, Σ G_k·J_k, Σ E_k·A_k with each ply's effective modulus
  inside the laminate (clt.ply_axial_shear_moduli) and its own annulus. This is
  position-aware (an outer 0° ply adds more EI than an inner one) and is the
  thick-tube correction asked for when R/t < 10.
- The value USED for requirement checks and strains is the LOWER of the two
  (D-014 / safety stance); both are reported.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

from calcs.laminate import clt
from calcs.sections import tube as sec

N_OVAL_PTS = 4000


def _ellipse_offset(a: float, b: float, s: float, n: int = N_OVAL_PTS):
    """Points of the outward offset (distance s) of the ellipse with semi-axes a
    (along y) and b (along z)."""
    th = np.linspace(0.0, 2 * np.pi, n, endpoint=False)
    y, z = a * np.cos(th), b * np.sin(th)
    ny, nz = b * np.cos(th), a * np.sin(th)
    nn = np.hypot(ny, nz)
    return y + s * ny / nn, z + s * nz / nn


@dataclass
class TubeSection:
    shape: str
    mandrel: dict
    lam: clt.Laminate
    eff: dict
    t: float
    outer: dict                 # {'od': ..} or {'width': .., 'height': ..}
    A: float
    Iy: float
    Iz: float
    J: float
    EA: float
    EIy: float                  # used (min of smeared / plywise)
    EIz: float
    GJ: float
    stiffness_detail: dict
    mass_per_mm: float          # g/mm
    r_mean: float               # round: mean radius; oval: max radius of curvature of mid-wall
    r_min_curv: float           # oval: min radius of curvature of mid-wall (round = r_mean)
    perimeter_mid: float
    area_mid: float             # area enclosed by the mid-wall curve (Bredt)
    bend_factor: np.ndarray     # per ply: max over the ply's OUTER boundary of the bending strain per unit M (1/(N·mm))
    bend_point: list            # per ply: (y, z) of that point
    shear_factor: np.ndarray    # per ply: shear strain γxθ per unit torque (1/(N·mm))
    ply_E: np.ndarray = field(default=None)
    ply_G: np.ndarray = field(default=None)

    @property
    def R_over_t(self) -> float:
        return self.r_mean / self.t


def build_section(mandrel: dict, plies, angles) -> TubeSection:
    lam = clt.laminate(plies, angles)
    eff = clt.effective(lam)
    Ek, Gk = clt.ply_axial_shear_moduli(lam)
    t_k = np.array([p.t for p in plies])
    s_k = np.concatenate([[0.0], np.cumsum(t_k)])  # offsets of ply boundaries from the mandrel
    t = float(s_k[-1])
    rho = np.array([p.density if p.density is not None else np.nan for p in plies])
    shape = mandrel.get("shape", "round")

    if shape == "round":
        r0 = mandrel["od"] / 2.0
        rb = r0 + s_k
        Ak, Ik, Jk = [], [], []
        for k in range(len(plies)):
            s = sec.round_tube(2 * rb[k + 1], t_k[k])
            Ak.append(s.A); Ik.append(s.Iy); Jk.append(s.J)
        Ak, Ik, Jk = map(np.array, (Ak, Ik, Jk))
        A, I, J = Ak.sum(), Ik.sum(), Jk.sum()
        sm = {"EA": eff["Ex"] * A, "EIy": eff["Ex"] * I, "EIz": eff["Ex"] * I, "GJ": eff["Gxtheta"] * J}
        pw = {"EA": float(Ek @ Ak), "EIy": float(Ek @ Ik), "EIz": float(Ek @ Ik), "GJ": float(Gk @ Jk)}
        used = {k: min(sm[k], pw[k]) for k in sm}
        r_mean = r0 + t / 2.0
        bend = rb[1:] / used["EIy"]
        bend_pt = [(0.0, float(r)) for r in rb[1:]]
        shear = rb[1:] / used["GJ"]
        outer = {"od": 2 * rb[-1]}
        Iy = Iz = I
        per_mid = 2 * math.pi * r_mean
        area_mid = math.pi * r_mean ** 2
        r_min = r_mean
    elif shape == "oval":
        a0, b0 = mandrel["width"] / 2.0, mandrel["height"] / 2.0
        if min(a0, b0) <= 0:
            raise ValueError("oval mandrel needs positive width and height")
        props = []
        pts = []
        for s in s_k:
            y, z = _ellipse_offset(a0, b0, s)
            props.append(sec._polygon_props(y, z))
            pts.append((y, z))
        Ak = np.array([props[k + 1][0] - props[k][0] for k in range(len(plies))])
        Iyk = np.array([props[k + 1][1] - props[k][1] for k in range(len(plies))])
        Izk = np.array([props[k + 1][2] - props[k][2] for k in range(len(plies))])
        A, Iy, Iz = Ak.sum(), Iyk.sum(), Izk.sum()
        ym, zm = _ellipse_offset(a0, b0, t / 2.0)
        area_mid, _, _ = sec._polygon_props(ym, zm)
        per_mid = float(np.hypot(np.diff(np.append(ym, ym[0])), np.diff(np.append(zm, zm[0]))).sum())
        J = 4 * area_mid ** 2 * t / per_mid
        sm = {"EA": eff["Ex"] * A, "EIy": eff["Ex"] * Iy, "EIz": eff["Ex"] * Iz, "GJ": eff["Gxtheta"] * J}
        pw = {"EA": float(Ek @ Ak), "EIy": float(Ek @ Iyk), "EIz": float(Ek @ Izk),
              "GJ": 4 * area_mid ** 2 * float(Gk @ t_k) / per_mid}
        used = {k: min(sm[k], pw[k]) for k in sm}
        bend, bend_pt = [], []
        for k in range(len(plies)):
            y, z = pts[k + 1]
            f = np.hypot(z / used["EIy"], y / used["EIz"])   # worst moment direction at each point
            i = int(np.argmax(f))
            bend.append(f[i]); bend_pt.append((float(y[i]), float(z[i])))
        bend = np.array(bend)
        # Bredt: shear flow q = T/(2 Am); γ = q / (G t)_eff with (G t)_eff = GJ·per/(4 Am²)
        Gt_used = used["GJ"] * per_mid / (4 * area_mid ** 2)
        shear = np.full(len(plies), 1.0 / (2 * area_mid * Gt_used))
        outer = {"width": 2 * (a0 + t), "height": 2 * (b0 + t)}
        big, small = max(a0, b0), min(a0, b0)
        r_mean = big ** 2 / small + t / 2.0          # flattest part of the wall (max radius of curvature)
        r_min = small ** 2 / big + t / 2.0
        I = None
    else:
        raise ValueError(f"unknown shape {shape!r}")

    mass_per_mm = float(np.nansum(rho * Ak)) if not np.all(np.isnan(rho)) else float("nan")
    return TubeSection(shape=shape, mandrel=dict(mandrel), lam=lam, eff=eff, t=t, outer=outer,
                       A=float(A), Iy=float(Iy), Iz=float(Iz), J=float(J),
                       EA=used["EA"], EIy=used["EIy"], EIz=used["EIz"], GJ=used["GJ"],
                       stiffness_detail={"smeared": sm, "plywise": pw},
                       mass_per_mm=mass_per_mm, r_mean=float(r_mean), r_min_curv=float(r_min),
                       perimeter_mid=float(per_mid), area_mid=float(area_mid),
                       bend_factor=np.asarray(bend, float), bend_point=bend_pt,
                       shear_factor=np.asarray(shear, float), ply_E=Ek, ply_G=Gk)
