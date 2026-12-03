"""Section properties of round, elliptical and butted/tapered tubes.

Frame-agnostic (no build numbers). Units: mm, MPa, N. Results:
  A  (mm^2)  cross-section area
  Iy (mm^4)  second moment about the section's y axis (bending in the x-z plane)
  Iz (mm^4)  second moment about the section's z axis (bending in the x-y plane)
  J  (mm^4)  torsion constant (polar moment for round tubes; Bredt-Batho for others)

Conventions (docs/glossary.md): x = tube axis. For an elliptical (oval) section the
`height` is measured along the section z axis and the `width` along y, so Iy is the
stiffness for bending in the plane that contains the height (e.g. a vertically
ovalised chainstay bending in the vertical plane uses Iy).

Butted / tapered tubes are described by stations (x, od, wall) with linear
interpolation between them. `equivalent_stiffness` returns the uniform section
stiffness that gives the same strain energy (equivalently, the same end-rotation
compliance) as the real profile for a stated bending-moment shape along the tube.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class Section:
    A: float
    Iy: float
    Iz: float
    J: float


def round_tube(od: float, wall: float) -> Section:
    """Exact properties of a circular tube."""
    if not (0 < wall <= od / 2):
        raise ValueError("wall must be > 0 and <= od/2")
    di = od - 2 * wall
    A = math.pi * (od ** 2 - di ** 2) / 4
    I = math.pi * (od ** 4 - di ** 4) / 64
    return Section(A=A, Iy=I, Iz=I, J=2 * I)


def _polygon_props(y, z):
    """Area and second moments (about the origin) of a closed polygon (CCW)."""
    y1, z1 = np.roll(y, -1), np.roll(z, -1)
    c = y * z1 - y1 * z
    A = 0.5 * c.sum()
    Iy = (c * (z * z + z * z1 + z1 * z1)).sum() / 12.0   # integral z^2 dA
    Iz = (c * (y * y + y * y1 + y1 * y1)).sum() / 12.0   # integral y^2 dA
    return A, Iy, Iz


def elliptical_tube(width: float, height: float, wall: float, n: int = 20000) -> Section:
    """Elliptical tube of CONSTANT wall thickness: outer ellipse (width x height) and
    its true inward offset curve by `wall`.

    A, Iy, Iz: polygon integration of outer minus inner boundary (n points; converged
    to < 1e-6 relative at n = 20000). Note: an inner *ellipse* with semi-axes reduced
    by the wall is NOT constant-wall and under-states I by ~2 % for a 30 x 17 oval.
    J: Bredt-Batho thin-wall 4 Am^2 t / s on the mid-wall offset curve.
    For width == height, A and I equal the round tube; J is the thin-wall value.
    """
    a, b = width / 2, height / 2          # semi-axes along y (width) and z (height)
    if not (wall > 0 and wall < min(a, b)):
        raise ValueError("wall too thick for this ellipse")
    if min(a, b) ** 2 / max(a, b) <= wall:
        raise ValueError("wall exceeds the minimum radius of curvature (offset curve invalid)")
    th = np.linspace(0.0, 2 * np.pi, n, endpoint=False)
    y, z = a * np.cos(th), b * np.sin(th)
    ny, nz = b * np.cos(th), a * np.sin(th)
    nn = np.hypot(ny, nz)
    ny, nz = ny / nn, nz / nn
    Ao, Iyo, Izo = _polygon_props(y, z)
    Ai, Iyi, Izi = _polygon_props(y - wall * ny, z - wall * nz)
    ym, zm = y - wall / 2 * ny, z - wall / 2 * nz
    Am, _, _ = _polygon_props(ym, zm)
    s = np.hypot(np.diff(np.append(ym, ym[0])), np.diff(np.append(zm, zm[0]))).sum()
    J = 4 * Am ** 2 * wall / s
    return Section(A=float(Ao - Ai), Iy=float(Iyo - Iyi), Iz=float(Izo - Izi), J=float(J))


def ellipse_perimeter(a: float, b: float) -> float:
    """Ramanujan's second approximation (relative error < 1e-9 for mild ellipses)."""
    h = ((a - b) / (a + b)) ** 2
    return math.pi * (a + b) * (1 + 3 * h / (10 + math.sqrt(4 - 3 * h)))


def thin_wall_check(od: float, wall: float) -> float:
    """Mean radius / wall (the composite-tube-analysis skill flags values < 10)."""
    return (od - wall) / 2 / wall


# --------------------------------------------------------------------- profiles
@dataclass(frozen=True)
class Profile:
    """Piecewise-linear tube profile. x in mm from end 1; od and wall in mm."""
    x: tuple
    od: tuple
    wall: tuple

    @property
    def length(self) -> float:
        return self.x[-1] - self.x[0]

    def at(self, xs):
        return np.interp(xs, self.x, self.od), np.interp(xs, self.x, self.wall)


def butted_profile(od, walls, segments, od_end2=None, cone=None) -> Profile:
    """Build a Profile from Columbus-style butt data.

    walls:    [end1, centre, end2] (double butted) or [end1, centre] (single butted)
    segments: [L1, T1, LC, T2, L2] or [L1, T1, LC] (butt, taper, centre, taper, butt)
    od_end2:  OD at end 2 for externally butted ("bulge") tubes; the OD changes
              linearly over taper T2 together with the wall.
    cone:     (length, tip_od) - OD reduces linearly over `length` at end 2 to tip_od
              (wall unchanged), for coned stays.
    """
    if len(walls) == 3 and len(segments) == 5:
        w1, wc, w2 = walls
        L1, T1, LC, T2, L2 = segments
        xs = np.cumsum([0, L1, T1, LC, T2, L2])
        ws = [w1, w1, wc, wc, w2, w2]
        o2 = od if od_end2 is None else od_end2
        ods = [od, od, od, od, o2, o2]
    elif len(walls) == 2 and len(segments) == 3:
        w1, wc = walls
        L1, T1, LC = segments
        xs = np.cumsum([0, L1, T1, LC])
        ws = [w1, w1, wc, wc]
        ods = [od] * 4
    else:
        raise ValueError("walls/segments must be 3/5 (double) or 2/3 (single butted)")
    prof = Profile(tuple(float(v) for v in xs), tuple(float(v) for v in ods),
                   tuple(float(v) for v in ws))
    if cone is not None:
        prof = add_cone(prof, *cone)
    return prof


def uniform_profile(od: float, wall: float, length: float, cone=None) -> Profile:
    prof = Profile((0.0, float(length)), (float(od), float(od)), (float(wall), float(wall)))
    if cone is not None:
        prof = add_cone(prof, *cone)
    return prof


def add_cone(prof: Profile, cone_length: float, tip_od: float) -> Profile:
    """Reduce the OD linearly to tip_od over the last cone_length of the profile."""
    L = prof.x[-1]
    x0 = L - cone_length
    if not (prof.x[0] <= x0 < L):
        raise ValueError("cone longer than tube")
    xs = sorted(set(prof.x) | {x0})
    od0, _ = prof.at(np.array(xs))
    ods = []
    for x, o in zip(xs, od0):
        ods.append(o if x <= x0 else o + (tip_od - np.interp(x0, prof.x, prof.od)) * (x - x0) / cone_length)
    _, ws = prof.at(np.array(xs))
    return Profile(tuple(xs), tuple(float(v) for v in ods), tuple(float(v) for v in ws))


def section_along(prof: Profile, n: int = 4001, shape: str = "round", aspect: float = 1.0):
    """Arrays (x, A, I, J) sampled along the profile.

    shape 'round': circular tube. shape 'ellipse': elliptical tube with
    height = od and width = od * aspect (aspect < 1 for a vertically ovalised tube);
    I returned is Iy (bending in the plane of the height); use aspect>1 for the other.
    """
    xs = np.linspace(prof.x[0], prof.x[-1], n)
    ods, ws = prof.at(xs)
    A, I, J = (np.empty(n) for _ in range(3))
    for k, (o, w) in enumerate(zip(ods, ws)):
        s = round_tube(o, w) if shape == "round" else elliptical_tube(o * aspect, o, w)
        A[k], I[k], J[k] = s.A, s.Iy, s.J
    return xs, A, I, J


MOMENT_SHAPES = {
    # name -> m(xi), xi = x/L in [0, 1]; strain-energy weight is m^2
    "uniform": lambda xi: np.ones_like(xi),
    "linear_end1": lambda xi: 1.0 - xi,       # max at end 1, zero at end 2 (cantilever-like)
    "linear_end2": lambda xi: xi,
    "antisymmetric": lambda xi: 1.0 - 2.0 * xi,  # double curvature, max at both ends
}


def equivalent_stiffness(xs, K, shape: str = "uniform") -> float:
    """Uniform stiffness K_eq with the same strain energy as K(x) for moment shape m(x):
    1/K_eq = integral(m^2 / K dx) / integral(m^2 dx). Trapezoidal rule."""
    xi = (xs - xs[0]) / (xs[-1] - xs[0])
    w = MOMENT_SHAPES[shape](xi) ** 2
    return float(np.trapezoid(w, xs) / np.trapezoid(w / K, xs))


def equivalent_all(xs, K) -> dict:
    return {s: equivalent_stiffness(xs, K, s) for s in MOMENT_SHAPES}


def mass(xs, A, density: float) -> float:
    """Mass (g) of the profile for density in g/mm^3."""
    return float(np.trapezoid(A, xs) * density)
