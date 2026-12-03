"""Linear-elastic 3D frame (space-frame) solver using the direct stiffness method.

Frame-agnostic: contains no bicycle geometry and no build-specific numbers.

Units: N, mm, MPa, N*mm (project internal units, see docs/glossary.md).

Elements
--------
- "beam": 2-node Euler-Bernoulli beam with axial, torsion and bending in two planes
  (12 DOF). Section given as EA [N], EIy [N*mm^2], EIz [N*mm^2], GJ [N*mm^2].
- "truss": 2-node axial-only bar (pin-ended link), e.g. a test-rig tie rod.

Joints between beam elements are rigid (moment-transmitting). Supports may fix any
subset of the 6 DOFs (ux, uy, uz, rx, ry, rz) at a node.

Sign conventions for member results (local axes, x from node i to node j):
- N  : axial force, positive = tension
- T  : torque about local x
- Vy, Vz : shear forces
- My, Mz : bending moments about local y and z
Internal resultants at end i are the negative of the element end forces at i; at end j
they equal the element end forces at j. With no loads applied along a member, N, T, Vy,
Vz are constant and My, Mz vary linearly, so the maximum bending moment is at an end.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

DOF_NAMES = ("ux", "uy", "uz", "rx", "ry", "rz")


@dataclass
class Section:
    EA: float
    EIy: float
    EIz: float
    GJ: float

    @staticmethod
    def round_tube(od: float, wall: float, E: float, G: float) -> "Section":
        """Thin or thick circular tube; od, wall in mm; E, G in MPa."""
        di = od - 2.0 * wall
        if di < 0:
            raise ValueError("wall thicker than radius")
        area = np.pi * (od**2 - di**2) / 4.0
        inertia = np.pi * (od**4 - di**4) / 64.0
        polar = 2.0 * inertia
        return Section(EA=E * area, EIy=E * inertia, EIz=E * inertia, GJ=G * polar)

    def scaled(self, factor: float) -> "Section":
        return Section(self.EA * factor, self.EIy * factor, self.EIz * factor, self.GJ * factor)


@dataclass
class Member:
    name: str
    i: str
    j: str
    section: Section | None
    kind: str = "beam"  # "beam" or "truss"
    ref: np.ndarray | None = None  # vector in the local x-z plane (defaults chosen automatically)
    group: str | None = None  # e.g. "DT"; members of one tube share a group


@dataclass
class Frame:
    nodes: dict[str, np.ndarray] = field(default_factory=dict)
    members: dict[str, Member] = field(default_factory=dict)
    supports: dict[str, tuple[int, ...]] = field(default_factory=dict)
    loads: dict[str, np.ndarray] = field(default_factory=dict)

    # ---------------------------------------------------------------- building
    def add_node(self, name: str, xyz) -> None:
        if name in self.nodes:
            raise ValueError(f"duplicate node {name}")
        self.nodes[name] = np.asarray(xyz, dtype=float)

    def add_member(self, name, i, j, section=None, kind="beam", ref=None, group=None) -> None:
        if name in self.members:
            raise ValueError(f"duplicate member {name}")
        if i not in self.nodes or j not in self.nodes:
            raise KeyError(f"member {name}: unknown node")
        if kind not in ("beam", "truss"):
            raise ValueError(kind)
        if section is None:
            raise ValueError(f"member {name}: section required")
        self.members[name] = Member(name, i, j, section, kind,
                                    None if ref is None else np.asarray(ref, float), group)

    def fix(self, node: str, dofs) -> None:
        """Fix DOFs at a node; dofs is an iterable of names from DOF_NAMES."""
        idx = tuple(sorted({DOF_NAMES.index(d) for d in dofs}))
        self.supports[node] = tuple(sorted(set(self.supports.get(node, ())) | set(idx)))

    def clear_supports(self) -> None:
        self.supports = {}

    def clear_loads(self) -> None:
        self.loads = {}

    def add_load(self, node: str, force=(0, 0, 0), moment=(0, 0, 0)) -> None:
        vec = np.concatenate([np.asarray(force, float), np.asarray(moment, float)])
        self.loads[node] = self.loads.get(node, np.zeros(6)) + vec

    def add_offset_load(self, node: str, point, force) -> None:
        """Force applied at `point`, rigidly connected to `node` (lever-arm moment added)."""
        f = np.asarray(force, float)
        r = np.asarray(point, float) - self.nodes[node]
        self.add_load(node, f, np.cross(r, f))

    # ---------------------------------------------------------------- element math
    def _rotation(self, m: Member) -> tuple[np.ndarray, float]:
        p1, p2 = self.nodes[m.i], self.nodes[m.j]
        d = p2 - p1
        length = float(np.linalg.norm(d))
        if length <= 0:
            raise ValueError(f"member {m.name} has zero length")
        ex = d / length
        ref = m.ref
        if ref is None:
            ref = np.array([0.0, 0.0, 1.0])
            if abs(np.dot(ex, ref)) > 0.99:
                ref = np.array([1.0, 0.0, 0.0])
        ey = np.cross(ref, ex)
        if np.linalg.norm(ey) < 1e-9:
            raise ValueError(f"member {m.name}: reference vector parallel to axis")
        ey /= np.linalg.norm(ey)
        ez = np.cross(ex, ey)
        return np.vstack([ex, ey, ez]), length

    @staticmethod
    def _k_local_beam(s: Section, L: float) -> np.ndarray:
        k = np.zeros((12, 12))
        ea, gj = s.EA / L, s.GJ / L
        k[0, 0] = k[6, 6] = ea
        k[0, 6] = k[6, 0] = -ea
        k[3, 3] = k[9, 9] = gj
        k[3, 9] = k[9, 3] = -gj
        # bending in local x-y plane (about z): v at 1,7 ; rz at 5,11
        EI = s.EIz
        a, b, c, d = 12 * EI / L**3, 6 * EI / L**2, 4 * EI / L, 2 * EI / L
        for (p, q), val in {(1, 1): a, (7, 7): a, (1, 7): -a,
                            (1, 5): b, (1, 11): b, (5, 7): -b, (7, 11): -b,
                            (5, 5): c, (11, 11): c, (5, 11): d}.items():
            k[p, q] = k[q, p] = val
        # bending in local x-z plane (about y): w at 2,8 ; ry at 4,10
        EI = s.EIy
        a, b, c, d = 12 * EI / L**3, 6 * EI / L**2, 4 * EI / L, 2 * EI / L
        for (p, q), val in {(2, 2): a, (8, 8): a, (2, 8): -a,
                            (2, 4): -b, (2, 10): -b, (4, 8): b, (8, 10): b,
                            (4, 4): c, (10, 10): c, (4, 10): d}.items():
            k[p, q] = k[q, p] = val
        return k

    @staticmethod
    def _k_local_truss(s: Section, L: float) -> np.ndarray:
        k = np.zeros((12, 12))
        ea = s.EA / L
        k[0, 0] = k[6, 6] = ea
        k[0, 6] = k[6, 0] = -ea
        return k

    def _element(self, m: Member):
        R, L = self._rotation(m)
        T = np.zeros((12, 12))
        for b in range(4):
            T[3 * b:3 * b + 3, 3 * b:3 * b + 3] = R
        kl = self._k_local_beam(m.section, L) if m.kind == "beam" else self._k_local_truss(m.section, L)
        return kl, T, L

    # ---------------------------------------------------------------- solve
    def solve(self) -> "Result":
        names = list(self.nodes)
        index = {n: k for k, n in enumerate(names)}
        ndof = 6 * len(names)
        K = np.zeros((ndof, ndof))
        has_rot = set()
        for m in self.members.values():
            kl, T, _ = self._element(m)
            kg = T.T @ kl @ T
            dofs = np.r_[6 * index[m.i]:6 * index[m.i] + 6, 6 * index[m.j]:6 * index[m.j] + 6]
            K[np.ix_(dofs, dofs)] += kg
            if m.kind == "beam":
                has_rot.update([m.i, m.j])
        F = np.zeros(ndof)
        for n, v in self.loads.items():
            F[6 * index[n]:6 * index[n] + 6] += v
        fixed = set()
        for n, d in self.supports.items():
            fixed.update(6 * index[n] + k for k in d)
        # nodes attached only to trusses have no rotational stiffness: fix those DOFs
        for n in names:
            if n not in has_rot:
                fixed.update(6 * index[n] + k for k in (3, 4, 5))
        free = np.array([k for k in range(ndof) if k not in fixed], dtype=int)
        Kff = K[np.ix_(free, free)]
        cond = np.linalg.cond(Kff)
        if not np.isfinite(cond) or cond > 1e15:
            raise np.linalg.LinAlgError(f"structure is a mechanism or ill-conditioned (cond={cond:.3g})")
        u = np.zeros(ndof)
        u[free] = np.linalg.solve(Kff, F[free])
        reactions_vec = K @ u - F
        reactions = {n: reactions_vec[6 * index[n]:6 * index[n] + 6].copy()
                     for n in self.supports}
        disp = {n: u[6 * index[n]:6 * index[n] + 6].copy() for n in names}
        forces = {}
        for m in self.members.values():
            kl, T, L = self._element(m)
            ue = np.r_[disp[m.i], disp[m.j]]
            fe = kl @ (T @ ue)
            forces[m.name] = MemberForces.from_end_forces(m.name, fe, L, m.group)
        return Result(disp, reactions, forces, cond)


@dataclass
class MemberForces:
    name: str
    length: float
    group: str | None
    N: float
    T: float
    Vy: float
    Vz: float
    My_i: float
    Mz_i: float
    My_j: float
    Mz_j: float

    @staticmethod
    def from_end_forces(name, fe, L, group):
        return MemberForces(name=name, length=L, group=group,
                            N=float(fe[6]), T=float(fe[9]),
                            Vy=float(fe[7]), Vz=float(fe[8]),
                            My_i=float(-fe[4]), Mz_i=float(-fe[5]),
                            My_j=float(fe[10]), Mz_j=float(fe[11]))

    @property
    def M_max(self) -> float:
        """Largest resultant bending moment along the member (at an end)."""
        return max(np.hypot(self.My_i, self.Mz_i), np.hypot(self.My_j, self.Mz_j))


@dataclass
class Result:
    displacements: dict[str, np.ndarray]
    reactions: dict[str, np.ndarray]
    member_forces: dict[str, MemberForces]
    condition_number: float


def equilibrium_residual(frame: Frame, result: Result) -> np.ndarray:
    """Sum of applied loads + reactions (forces and moments about origin). Should be ~0."""
    tot = np.zeros(6)
    for n, v in list(frame.loads.items()) + list(result.reactions.items()):
        r = frame.nodes[n]
        tot[:3] += v[:3]
        tot[3:] += v[3:] + np.cross(r, v[:3])
    return tot
