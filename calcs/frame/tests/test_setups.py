"""Tests of geometry construction and load-case set-ups on a synthetic frame.

All dimensions here are synthetic test inputs (not any build's geometry)."""
import math

import numpy as np
import pytest

from frame import setups
from frame.beam3d import Section, equilibrium_residual
from frame.geometry import TUBE_GROUPS, build_frame, frame_points, geometry_checks

SYN = {  # a synthetic, round-number diamond frame
    "stack": 560.0, "reach": 390.0, "head_tube_length": 120.0, "head_tube_angle": 72.0,
    "seat_tube_angle": 73.0, "seat_tube_length": 520.0, "chainstay_length": 420.0,
    "bb_drop": 70.0, "front_center": 600.0, "fork_offset": 45.0, "wheel_radius": 340.0,
    "rear_hub_spacing": 130.0, "bb_shell_width": 70.0, "steerer_stack_above_head_tube": 20.0,
    "stem_length": 100.0, "handlebar_half_width": 200.0, "saddle_height_above_seat_tube_top": 150.0,
    "tt_junction_below_ht_top": 0.0, "dt_junction_above_ht_bottom": 0.0,
    "tt_junction_below_st_top": 0.0, "ss_junction_below_st_top": 0.0, "lower_headset_stack": 0.0,
}


def sections():
    s = {g: Section.round_tube(30.0, 1.5, 70000.0, 26000.0) for g in TUBE_GROUPS}
    rigid = s["DT"].scaled(1e3)
    s.update({g: rigid for g in ("BB", "AXLE", "STEERER", "FORK")})
    return s


@pytest.fixture
def model():
    return build_frame(dict(SYN), sections())


def test_frame_points_hand_values():
    p = frame_points(SYN).points
    assert p["RA"][0] == pytest.approx(-math.sqrt(420**2 - 70**2))
    assert p["RA"][2] == pytest.approx(70.0)
    assert p["HT_BOT"][2] == pytest.approx(560 - 120 * math.sin(math.radians(72)))
    assert p["ST_TOP"][0] == pytest.approx(-520 * math.cos(math.radians(73)))


def test_trail_formula_hand_value():
    c = geometry_checks(SYN)
    hta = math.radians(72)
    assert c["trail"] == pytest.approx((340 * math.cos(hta) - 45) / math.sin(hta))
    assert c["bb_height"] == pytest.approx(270.0)


def test_fork_based_front_axle_has_correct_offset_and_length():
    g = dict(SYN, fork_axle_to_crown=380.0, lower_headset_stack=10.0)
    c = geometry_checks(g)
    assert c["fork_offset_from_points"] == pytest.approx(45.0)
    assert c["axle_to_crown_along_axis"] == pytest.approx(390.0)


def test_every_member_group_present(model):
    fr, _ = model
    groups = {m.group for m in fr.members.values()}
    assert set(TUBE_GROUPS) <= groups


@pytest.mark.parametrize("side", ["L", "R"])
@pytest.mark.parametrize("out", [True, False])
def test_pedalling_equilibrium_and_tie_rod(model, side, out):
    fr, fp = model
    F, L, ang, Rc = 1000.0, 175.0, 45.0, 75.0
    T = setups.iso_pedalling(fr, fp, F, L, ang, 150.0, 7.5, Rc, 50.0, side=side, tilt_outward=out)
    res = fr.solve()
    assert np.allclose(equilibrium_residual(fr, res), 0, atol=1e-6 * F * 1000)
    # tie-rod tension ~ crank torque / arm height (tie rod nearly horizontal)
    torque = F * math.cos(math.radians(7.5)) * L * math.cos(math.radians(ang))
    assert T > 0
    assert T == pytest.approx(torque / Rc, rel=0.03)
    # vertical reactions carry the vertical pedal force
    rz = sum(r[2] for r in res.reactions.values())
    assert rz == pytest.approx(F * math.cos(math.radians(7.5)), rel=1e-6)
    # drive-side chainstay is in compression (tie rod squeezes BB toward rear axle)
    assert res.member_forces["CS_R"].N < 0


def test_horizontal_reaction_and_tension_compression(model):
    fr, fp = model
    setups.iso_horizontal(fr, fp, 600.0)
    res = fr.solve()
    assert res.reactions["RA"][0] == pytest.approx(-600.0)
    assert np.allclose(equilibrium_residual(fr, res), 0, atol=1e-3)
    dt_fwd = res.member_forces["DT"].N
    setups.iso_horizontal(fr, fp, -600.0)
    res2 = fr.solve()
    assert res2.member_forces["DT"].N == pytest.approx(-dt_fwd, rel=1e-9)  # linear, reversed


def test_vertical_reactions_lever_rule(model):
    """Front/rear vertical reactions from the lever rule about the rear axle."""
    fr, fp = model
    F = 1200.0
    setups.iso_vertical(fr, fp, F, 250.0, 70.0)
    res = fr.solve()
    x_load = (fp.points["ST_TOP"] + 250.0 * fp.seat_up)[0] - 70.0
    x_ra, x_fa = fp.points["RA"][0], fp.points["FA"][0]
    r_front = F * (x_load - x_ra) / (x_fa - x_ra)
    assert res.reactions["FA"][2] == pytest.approx(r_front, rel=1e-6)
    assert res.reactions["RA"][2] == pytest.approx(F - r_front, rel=1e-6)


def test_wheel_impact_is_self_equilibrated(model):
    fr, fp = model
    info = setups.wheel_impact(fr, fp, 2000.0, "front", {"BAR": 0.3, "BB": 0.7})
    res = fr.solve()
    assert np.allclose([r for v in res.reactions.values() for r in v], 0, atol=1e-6)
    assert info["rider_total"] + info["other_wheel"] == pytest.approx(-2000.0)
    assert info["physical"] == 1.0


def test_sprint_chain_tension(model):
    fr, fp = model
    info = setups.standing_sprint(fr, fp, 1500.0, 700.0, 170.0, 150.0, 200.0, "R", 60.0, 22.0, 45.0)
    # chain tension ~ pedal torque / chainring radius (chain nearly horizontal)
    assert info["chain_tension"] == pytest.approx(1500 * 170 / 60.0, rel=0.03)
    assert info["bar_pull"] == pytest.approx(800.0)
    res = fr.solve()
    assert np.allclose(equilibrium_residual(fr, res), 0, atol=1e-2)


def test_braking_force_values(model):
    fr, fp = model
    info = setups.hard_braking(fr, fp, 75.0, 10.0, 7.0, 340.0, 0.5)
    assert info["braking_force"] == pytest.approx(85.0 * 7.0)
    assert info["normal_force"] == pytest.approx(85.0 * 9.80665)
    res = fr.solve()
    assert np.allclose(equilibrium_residual(fr, res), 0, atol=1e-2)


def test_energy_equivalent_force_hand_value():
    # E = 22.5 kg * 9.80665 m/s^2 * 212 mm = 46777.7 N*mm ; k = 100 N/mm
    E = setups.kg_to_N(22.5) * 212.0
    assert E == pytest.approx(46777.72, rel=1e-6)
    assert setups.energy_equivalent_force(E, 100.0) == pytest.approx(math.sqrt(2 * E * 100.0))


def test_stiffness_at_cantilever():
    from frame.beam3d import Frame
    fr = Frame()
    fr.add_node("A", (0, 0, 0))
    fr.add_node("B", (500, 0, 0))
    s = Section.round_tube(30, 2, 200000, 80000)
    fr.add_member("M", "A", "B", s)
    fr.fix("A", ("ux", "uy", "uz", "rx", "ry", "rz"))
    assert setups.stiffness_at(fr, "B", (0, 0, 1)) == pytest.approx(3 * s.EIy / 500**3, rel=1e-9)


# ------------------------------------------------------------- R-003 rework-1 cases
def test_rear_triangle_fatigue_lever_rule_hand_value(model):
    """3700 N down at the BB (x = 0); wheel reactions by the lever rule about the axles.
    Synthetic frame: x_RA = -sqrt(420^2-70^2) = -414.13, x_FA = +sqrt(600^2-70^2) = 595.90
    -> R_front = 3700 * 414.13 / 1010.03 = 1517.1 N, R_rear = 2182.9 N."""
    fr, fp = model
    setups.rear_triangle_fatigue(fr, fp, 3700.0)
    res = fr.solve()
    assert res.reactions["FA"][2] == pytest.approx(1517.1, abs=0.2)
    assert res.reactions["RA"][2] == pytest.approx(2182.9, abs=0.2)
    assert np.allclose(equilibrium_residual(fr, res), 0, atol=1e-3)


@pytest.mark.parametrize("rear", ["link", "pinned"])
def test_pedalling_both_rear_restraints_solve_and_balance(model, rear):
    fr, fp = model
    setups.iso_pedalling(fr, fp, 1000.0, 175.0, 45.0, 150.0, 7.5, 75.0, 50.0, side="L",
                         rear_restraint=rear)
    res = fr.solve()
    assert np.allclose(equilibrium_residual(fr, res), 0, atol=1e-2)
    fixed = fr.supports[fr.alias["RA"]]
    assert len(fixed) == (1 if rear == "link" else 3)


def test_pedalling_restraint_readings_differ(model):
    fr, fp = model
    out = {}
    for rear in setups.REAR_RESTRAINTS:
        setups.iso_pedalling(fr, fp, 1000.0, 175.0, 45.0, 150.0, 7.5, 75.0, 50.0, side="R",
                             rear_restraint=rear)
        out[rear] = fr.solve().member_forces["DT"].M_max
    assert out["link"] != pytest.approx(out["pinned"], rel=1e-3)
    with pytest.raises(ValueError):
        setups.supports_pedalling(fr, "bogus")


def test_impact_energy_screening_hand_relation(model):
    """F = sqrt(2 E k) with k the model stiffness at the front axle (rear clamped);
    the applied force then stores exactly E: F * delta / 2 = E."""
    fr, fp = model
    info = setups.impact_energy_screening(fr, fp, 92300.0)
    res = fr.solve()
    delta = -res.displacements[fr.alias["FA"]][0]
    assert 0.5 * info["force"] * delta == pytest.approx(92300.0, rel=1e-9)
    assert info["force"] == pytest.approx(math.sqrt(2 * 92300.0 * info["stiffness"]))


def test_drop_energy_hand_value():
    # 22.5 kg * 9.80665 m/s^2 * 360 mm = 79433.87 N*mm (79.4 J)
    assert setups.kg_to_N(22.5) * 360.0 == pytest.approx(79433.865, rel=1e-9)


def test_fork_reaction_horizontal_component_hand_value(model):
    """700 N perpendicular to a 72 deg steering axis: horizontal part 700 sin72 = 665.7 N
    goes to the rear pin, vertical part 700 cos72 = 216.3 N to the front roller."""
    fr, fp = model
    setups.fork_reaction(fr, fp, -700.0)
    res = fr.solve()
    assert res.reactions["RA"][0] == pytest.approx(665.74, abs=0.05)
    rz = res.reactions["RA"][2] + res.reactions["FA"][2]
    assert rz == pytest.approx(216.31, abs=0.05)


# ------------------------------------------------------------- R-003 rework-2 cases
def test_overload_lateral_tilt_6oclock_hand_values(model):
    """EFBe-style overload: crank straight down (90 deg below horizontal), left pedal at
    q = 150 mm, crank L = 175 mm, F = 2500 N tilted 26 deg outward (toward +Y on the left).
    Hand values: Fy = 2500 sin26 = 1095.93 N, Fz = -2500 cos26 = -2246.99 N.
    Pedal point r = (0, 150, -175). Moment at the BB: Mx = ry*Fz - rz*Fy
      = 150*(-2246.99) + 175*1095.93 = -337048 + 191788 = -145261 N*mm; My = 0 (no drive
    torque with the crank vertical, so the tie rod carries nothing); Mz = rx*Fy - ry*Fx = 0."""
    fr, fp = model
    T = setups.iso_pedalling(fr, fp, 2500.0, 175.0, 90.0, 150.0, 26.0, 75.0, 50.0,
                             side="L", tilt_outward=True)
    assert abs(T) < 1e-6
    bb = fr.loads[fr.alias["BB"]]
    assert bb[1] == pytest.approx(1095.93, abs=0.01)
    assert bb[2] == pytest.approx(-2246.99, abs=0.01)
    assert bb[3] == pytest.approx(-145261.0, abs=2.0)
    assert abs(bb[4]) < 1e-6 and abs(bb[5]) < 1e-6
    res = fr.solve()
    # supports carry the full lateral component
    assert sum(r[1] for r in res.reactions.values()) == pytest.approx(-1095.93, abs=0.01)
    assert np.allclose(equilibrium_residual(fr, res), 0, atol=1e-2)


def test_overload_inward_tilt_reverses_lateral(model):
    fr, fp = model
    setups.iso_pedalling(fr, fp, 2500.0, 175.0, 90.0, 150.0, 26.0, 75.0, 50.0,
                         side="L", tilt_outward=False)
    assert fr.loads[fr.alias["BB"]][1] == pytest.approx(-1095.93, abs=0.01)


@pytest.mark.parametrize("rear", ["clamped", "pinned"])
def test_impact_screening_both_rear_readings(model, rear):
    fr, fp = model
    info = setups.impact_energy_screening(fr, fp, 92300.0, rear)
    res = fr.solve()
    delta = -res.displacements[fr.alias["FA"]][0]
    assert 0.5 * info["force"] * delta == pytest.approx(92300.0, rel=1e-9)
    assert res.reactions[fr.alias["RA"]][0] == pytest.approx(info["force"], rel=1e-9)
    with pytest.raises(ValueError):
        setups.impact_energy_screening(fr, fp, 1.0, "bogus")
