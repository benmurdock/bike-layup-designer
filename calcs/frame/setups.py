"""Apply standard test set-ups and riding load cases to a frame model.

Frame-agnostic: magnitudes are passed in (read from library/standards/load-cases.yaml
by ID, or from a build file); positions come from the frame's geometry.

Boundary conditions follow the public descriptions of the ISO 4210-6 / TBIS 4210-6
fixtures recorded in library/standards/load-cases.yaml:
- pedalling fatigue: front axle on a fixed mount that lets the hub rotate about its own
  axle (ux,uy,uz,rx,rz fixed at FA); rear axle on a vertical link with a ball joint
  (uz fixed at RA); crank torque reacted by a tie rod from a vertical arm on the
  spindle to the rear axle.
- horizontal and vertical fatigue: rear axle on a pivoted rigid mount (all fixed
  except rotation about the axle, ry); front axle on a roller (uz fixed at FA).
Riding cases use the same "rear pin + front roller" support set; loads are arranged to
be (nearly) self-equilibrated so that support reactions represent wheel contacts.

All forces in N, lengths in mm. kg_to_N uses standard gravity (a physical constant).
"""
from __future__ import annotations

import math

import numpy as np

from .beam3d import Frame
from .geometry import FramePoints

G_STD_SI = 9.80665  # m/s^2


def kg_to_N(mass_kg: float, accel_m_s2: float = G_STD_SI) -> float:
    return mass_kg * accel_m_s2


def _node(fr: Frame, name: str) -> str:
    return getattr(fr, "alias", {}).get(name, name)


def supports_rear_pin_front_roller(fr: Frame) -> None:
    fr.clear_supports()
    fr.fix(_node(fr, "RA"), ("ux", "uy", "uz", "rx", "rz"))
    fr.fix(_node(fr, "FA"), ("uz",))


REAR_RESTRAINTS = ("link", "pinned")


def supports_pedalling(fr: Frame, rear: str = "link") -> None:
    """Pedalling-rig supports. Front axle: ux, uy, uz, rx, rz fixed (hub free about its
    axle). Rear axle, two readings of the public fixture text:
    - "link":   uz only (stiff vertical link with a ball joint at its lower end);
    - "pinned": ux, uy, uz fixed, rotations free (axle held at a point).
    Callers should envelope both."""
    if rear not in REAR_RESTRAINTS:
        raise ValueError(rear)
    fr.clear_supports()
    fr.fix(_node(fr, "FA"), ("ux", "uy", "uz", "rx", "rz"))
    fr.fix(_node(fr, "RA"), ("uz",) if rear == "link" else ("ux", "uy", "uz"))


def supports_rear_clamped(fr: Frame) -> None:
    fr.clear_supports()
    fr.fix(_node(fr, "RA"), ("ux", "uy", "uz", "rx", "ry", "rz"))


# --------------------------------------------------------------------- pedalling
def crank_drive_loads(fr: Frame, fp: FramePoints, pedal_point, pedal_force,
                      tie_front_point, tie_rear_point) -> float:
    """Transfer a pedal force to the frame through the BB bearings and a chain/tie rod.

    The spindle carries no moment about its own axis (Y) into the frame: that torque is
    reacted by tension T in the chain or tie rod running from `tie_front_point`
    (on the chainring / vertical arm) to `tie_rear_point` (on the rear axle side).
    Returns T (N, positive = tension).
    """
    bb = fp.points["BB"]
    P = np.asarray(pedal_point, float) - bb
    F = np.asarray(pedal_force, float)
    A = np.asarray(tie_front_point, float) - bb
    B = np.asarray(tie_rear_point, float)
    u = (B - (A + bb))
    u /= np.linalg.norm(u)
    m_pedal = np.cross(P, F)
    arm = np.cross(A, u)[1]
    if abs(arm) < 1e-9:
        raise ValueError("tie rod passes through spindle axis")
    T = -m_pedal[1] / arm
    force_bb = F + T * u
    moment_bb = m_pedal + np.cross(A, T * u)
    assert abs(moment_bb[1]) < 1e-6 * max(1.0, np.linalg.norm(m_pedal))
    moment_bb[1] = 0.0
    fr.add_load(_node(fr, "BB"), force_bb, moment_bb)
    fr.add_offset_load(_node(fr, "RA"), B, -T * u)
    return float(T)


def iso_pedalling(fr: Frame, fp: FramePoints, force, crank_length, crank_angle_deg,
                  pedal_offset, tilt_deg, arm_height, tie_offset, side="L",
                  tilt_outward=True, rear_restraint="link") -> float:
    """ISO 4210-6 style pedalling test on one pedal. Returns tie-rod tension (N).

    side: 'L' (+Y) or 'R' (-Y) pedal. The crank is inclined `crank_angle_deg` forward and
    down. Force is downward, tilted `tilt_deg` in the transverse (Y-Z) plane; the tilt
    sense (outward or inward) is not confirmed from public sources, so callers should
    run both. Tie rod: from a vertical arm of height `arm_height` on the spindle to the
    rear axle, `tie_offset` from the centreline on the drive (right, -Y) side.
    """
    supports_pedalling(fr, rear_restraint)
    fr.clear_loads()
    sy = 1.0 if side == "L" else -1.0
    th = math.radians(crank_angle_deg)
    bb = fp.points["BB"]
    P = bb + np.array([crank_length * math.cos(th), sy * pedal_offset, -crank_length * math.sin(th)])
    t = math.radians(tilt_deg)
    lat = sy * (1.0 if tilt_outward else -1.0) * math.sin(t)
    F = force * np.array([0.0, lat, -math.cos(t)])
    A = bb + np.array([0.0, -tie_offset, arm_height])
    B = fp.points["RA"] + np.array([0.0, -tie_offset, 0.0])
    return crank_drive_loads(fr, fp, P, F, A, B)


# --------------------------------------------------------------------- fatigue rigs
def iso_horizontal(fr: Frame, fp: FramePoints, force_forward: float) -> None:
    """Horizontal force at the front axle; + = forward (F2), - = rearward (F3)."""
    supports_rear_pin_front_roller(fr)
    fr.clear_loads()
    fr.add_load(_node(fr, "FA"), (force_forward, 0.0, 0.0))


def iso_vertical(fr: Frame, fp: FramePoints, force, extension_height, load_offset_rear) -> None:
    """Vertical downward force on a seat-post extension, rigidly attached at ST_TOP.

    Load point = ST_TOP + extension_height along the seat-tube axis, then
    `load_offset_rear` behind it (horizontal, -X).
    """
    supports_rear_pin_front_roller(fr)
    fr.clear_loads()
    pt = fp.points["ST_TOP"] + extension_height * fp.seat_up + np.array([-load_offset_rear, 0.0, 0.0])
    fr.add_offset_load(_node(fr, "ST_TOP"), pt, (0.0, 0.0, -force))


def rear_triangle_fatigue(fr: Frame, fp: FramePoints, force) -> None:
    """TBIS 4210-6 Annex H: vertical downward force at the BB; rear axle in a rigid
    pivoted mount (rotation about the axle free), front axle on a roller."""
    supports_rear_pin_front_roller(fr)
    fr.clear_loads()
    fr.add_load(_node(fr, "BB"), (0.0, 0.0, -force))


def fork_reaction(fr: Frame, fp: FramePoints, force) -> None:
    """Fork-test force carried into the frame: force at the front axle in the wheel plane,
    perpendicular to the steering axis (+ = forward/up, - = rearward/down), as in the fork
    bending tests. Supports: rear pin + front roller (the roller takes the vertical
    component as a ground contact would)."""
    supports_rear_pin_front_roller(fr)
    fr.clear_loads()
    hta = math.atan2(-fp.steer_down[2], fp.steer_down[0])
    n = np.array([math.sin(hta), 0.0, math.cos(hta)])
    fr.add_load(_node(fr, "FA"), force * n)


# --------------------------------------------------------------------- riding cases
def saddle_vertical(fr: Frame, fp: FramePoints, force) -> None:
    supports_rear_pin_front_roller(fr)
    fr.clear_loads()
    fr.add_offset_load(_node(fr, "ST_TOP"), fp.points["SADDLE"], (0.0, 0.0, -force))


def handlebar_vertical(fr: Frame, fp: FramePoints, force) -> None:
    """Total downward force at the handlebar centre (both hands)."""
    supports_rear_pin_front_roller(fr)
    fr.clear_loads()
    fr.add_offset_load(_node(fr, "STEM"), fp.points["BAR"], (0.0, 0.0, -force))


def front_axle_horizontal(fr: Frame, fp: FramePoints, force_rearward) -> None:
    supports_rear_pin_front_roller(fr)
    fr.clear_loads()
    fr.add_load(_node(fr, "FA"), (-force_rearward, 0.0, 0.0))


def _solve_two_vertical(x1, x2, fz_known, my_known):
    """Find vertical forces f1 at x1 and f2 at x2 with sum = -fz_known and
    moment about Y (= -x*f for vertical f at x) balancing my_known."""
    # sum: f1 + f2 = -fz ; moment about origin from vertical force f at x: My = -x*f
    # -x1 f1 - x2 f2 = -my
    A = np.array([[1.0, 1.0], [-x1, -x2]])
    b = np.array([-fz_known, -my_known])
    return np.linalg.solve(A, b)


def wheel_impact(fr: Frame, fp: FramePoints, force, wheel="front", rider_points=None) -> dict:
    """Vertical wheel impact, quasi-static, reacted by the rider and the other wheel.

    `force` acts upward at the struck axle. The rider reacts at contact points given as
    fractions of the rider's total reaction, e.g. {"BAR": 0.3, "BB": 0.7} (standing) or
    {"SADDLE": 0.6, "BB": 0.4} (seated). The rider total and the other wheel's contact
    force are solved from vertical force and pitch-moment equilibrium.
    Returns rider_total and other_wheel (N, + = upward on the frame) and `physical`.
    A sub-case is flagged non-physical (and should be excluded from envelopes) if the
    other wheel would have to pull (other_wheel < 0), the rider would have to lift the
    bike (rider_total > 0), or the static lever closure loads the other wheel more than
    the struck wheel (other_wheel > force) — the latter is an artefact of treating a
    dynamic pitching event as static (see loads-method.md).
    """
    supports_rear_pin_front_roller(fr)
    fr.clear_loads()
    p = fp.points
    rider_points = rider_points or {"BAR": 0.5, "BB": 0.5}
    if abs(sum(rider_points.values()) - 1.0) > 1e-9:
        raise ValueError("rider point fractions must sum to 1")
    struck, other = ("FA", "RA") if wheel == "front" else ("RA", "FA")
    x_r = sum(f * p[k][0] for k, f in rider_points.items())
    my_known = -p[struck][0] * force
    f_rider, f_other = _solve_two_vertical(x_r, p[other][0], force, my_known)
    fr.add_load(_node(fr, struck), (0.0, 0.0, force))
    attach = {"BAR": "STEM", "SADDLE": "ST_TOP", "BB": "BB"}
    for k, f in rider_points.items():
        fr.add_offset_load(_node(fr, attach[k]), p[k], (0.0, 0.0, f * f_rider))
    fr.add_load(_node(fr, other), (0.0, 0.0, f_other))
    physical = (f_other >= 0.0) and (f_rider <= 0.0) and (f_other <= force)
    return {"rider_total": float(f_rider), "other_wheel": float(f_other),
            "physical": float(physical)}


def standing_sprint(fr: Frame, fp: FramePoints, pedal_force, rider_weight, crank_length,
                    pedal_offset, bar_half_width, side, chainring_radius, cog_radius,
                    chainline) -> dict:
    """Out-of-saddle sprint: one pedal at the horizontal-forward crank position, at
    `pedal_offset` from the centreline, pushed straight down with `pedal_force`; the
    same-side hand pulls up with (pedal_force - rider_weight), so the rider is in
    vertical equilibrium with no saddle contact (rider acceleration neglected). Crank
    torque goes through a drive-side (-Y) chain top run from chainring top to cog top."""
    supports_rear_pin_front_roller(fr)
    fr.clear_loads()
    p = fp.points
    sy = 1.0 if side == "L" else -1.0
    P = p["BB"] + np.array([crank_length, sy * pedal_offset, 0.0])
    A = p["BB"] + np.array([0.0, -chainline, chainring_radius])
    B = p["RA"] + np.array([0.0, -chainline, cog_radius])
    T = crank_drive_loads(fr, fp, P, (0.0, 0.0, -pedal_force), A, B)
    pull = max(pedal_force - rider_weight, 0.0)
    hand = p["BAR"] + np.array([0.0, sy * bar_half_width, 0.0])
    fr.add_offset_load(_node(fr, "STEM"), hand, (0.0, 0.0, pull))
    return {"chain_tension": T, "bar_pull": pull}


def hard_braking(fr: Frame, fp: FramePoints, rider_mass_kg, bike_mass_kg, decel_m_s2,
                 wheel_radius, bar_fraction=0.5) -> dict:
    """Front-wheel braking at deceleration `decel_m_s2` with the whole weight on the
    front wheel (pitch-over limit). Rider (standing, out of saddle) loads the bar and
    BB; bike mass lumped at BB. Ground force at the front contact patch (normal + braking
    friction) is applied to the front axle with its lever arm. Supports: FA translations
    and roll/yaw + RA vertical; the RA reaction is reported (should be ~0 at the exact
    pitch-over condition; negative = rear wheel would have to pull down)."""
    fr.clear_supports()
    fr.clear_loads()
    fr.fix(_node(fr, "FA"), ("ux", "uy", "uz", "rx", "rz"))
    fr.fix(_node(fr, "RA"), ("uz",))
    p = fp.points
    W_r, W_b = kg_to_N(rider_mass_kg), kg_to_N(bike_mass_kg)
    I_r, I_b = kg_to_N(rider_mass_kg, decel_m_s2), kg_to_N(bike_mass_kg, decel_m_s2)
    fr.add_offset_load(_node(fr, "STEM"), p["BAR"], (bar_fraction * I_r, 0.0, -bar_fraction * W_r))
    fr.add_load(_node(fr, "BB"), ((1 - bar_fraction) * I_r + I_b, 0.0, -(1 - bar_fraction) * W_r - W_b))
    contact = p["FA"] + np.array([0.0, 0.0, -wheel_radius])
    fr.add_offset_load(_node(fr, "FA"), contact, (-(I_r + I_b), 0.0, W_r + W_b))
    return {"braking_force": I_r + I_b, "normal_force": W_r + W_b}


# --------------------------------------------------------------------- impact screening
def stiffness_at(fr: Frame, node: str, direction) -> float:
    """Static stiffness (N/mm) at `node` along `direction` with current supports."""
    d = np.asarray(direction, float)
    d /= np.linalg.norm(d)
    saved = dict(fr.loads)
    fr.clear_loads()
    fr.add_load(node, 1000.0 * d)
    res = fr.solve()
    fr.loads = saved
    delta = float(np.dot(res.displacements[node][:3], d))
    return 1000.0 / delta


def energy_equivalent_force(energy_Nmm: float, stiffness_N_per_mm: float) -> float:
    """Peak force if all impact energy is stored elastically in a linear spring:
    E = F^2 / (2k)  ->  F = sqrt(2 E k). No damping or local crushing: conservative
    for a given k."""
    return math.sqrt(2.0 * energy_Nmm * stiffness_N_per_mm)


IMPACT_RESTRAINTS = ("clamped", "pinned")


def falling_mass_screening(fr: Frame, fp: FramePoints, mass_kg, drop_mm, rear="clamped") -> dict:
    """Quasi-static screening of the falling-mass impact: energy m*g*h delivered
    rearward at the front axle; force from energy_equivalent_force."""
    return impact_energy_screening(fr, fp, kg_to_N(mass_kg) * drop_mm, rear)


def impact_energy_screening(fr: Frame, fp: FramePoints, energy_Nmm, rear="clamped") -> dict:
    """Rearward load at the front axle that stores `energy_Nmm` elastically in the model:
    F = sqrt(2 E k). Used for the falling-mass drop energy and for a static
    energy-absorption requirement (applied at the same point/direction).
    Two readings of the rear-dropout fixture, to be enveloped:
    - "clamped": rear axle fully fixed (all 6 DOF);
    - "pinned":  rear axle pinned (free about the axle, ry) + front-axle roller (uz)."""
    if rear == "clamped":
        supports_rear_clamped(fr)
    elif rear == "pinned":
        supports_rear_pin_front_roller(fr)
    else:
        raise ValueError(rear)
    fr.clear_loads()
    k = stiffness_at(fr, _node(fr, "FA"), (-1.0, 0.0, 0.0))
    E = float(energy_Nmm)
    F = energy_equivalent_force(E, k)
    fr.add_load(_node(fr, "FA"), (-F, 0.0, 0.0))
    return {"energy_Nmm": E, "stiffness": k, "force": F}
