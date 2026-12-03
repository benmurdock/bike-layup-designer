"""Map frame-level load cases to tube loads for one build.

Usage (from the repository root):
    python calcs/frame/run_build.py builds/<id>/build.yaml \
        builds/<id>/requirements/placeholder-geometry.yaml library/standards/load-cases.yaml

Frame-agnostic. Build-specific inputs (rider mass, geometry, assumed model sections,
mapping assumptions) are read from the build files. Load magnitudes are read from the
library by ID. Where several sources give a value for the same test, the design basis
takes the most demanding one (owner rule D-014): see DESIGN_BASIS.

Outputs a Markdown report on stdout: design-basis magnitudes with the IDs they came
from, then per load case and tube group the envelope of axial force (tension and
compression), torque and resultant bending moment over all sub-cases (left/right,
force senses, rider load splits) and tube-stiffness variants.
"""
from __future__ import annotations

import math
import os
import sys
from dataclasses import dataclass, field

import yaml

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from frame import setups  # type: ignore
    from frame.geometry import (TUBE_GROUPS, build_frame, geometry_checks,  # type: ignore
                                load_build_geometry, sections_from_records)
    from frame.loadlib import LoadLibrary  # type: ignore
else:
    from . import setups
    from .geometry import (TUBE_GROUPS, build_frame, geometry_checks, load_build_geometry,
                           sections_from_records)
    from .loadlib import LoadLibrary

# ------------------------------------------------------------------ design basis (D-014)
# Each entry: name -> (list of candidate record IDs, "max"). The design value is the most
# demanding candidate. Lists are generic (library IDs), not build-specific.
DESIGN_BASIS = {
    "pedal_force": ["LC-ISO-RACE-PEDAL-F", "LC-ISO-MTB-PEDAL-F", "LC-TBIS-RACE-PEDAL-S1-F",
                    "LC-TBIS-RACE-PEDAL-S2-F", "LC-TBIS-MTB-PEDAL-S2-F"],
    "pedal_cycles": ["LC-ISO-RACE-PEDAL-N", "LC-TBIS-RACE-PEDAL-S1-N", "LC-TBIS-RACE-PEDAL-S2-N",
                     "LC-TBIS-MTB-PEDAL-S2-N"],
    "hfat_forward": ["LC-ISO-RACE-HFAT-FFWD", "LC-ISO-MTB-HFAT-FFWD", "LC-ASTM-C2-HFAT-FTEN",
                     "LC-ASTM-C3-HFAT-FTEN", "LC-TBIS-RACE-HFAT-S2-F", "LC-TBIS-MTB-HFAT-S2-FFWD"],
    "hfat_rearward": ["LC-ISO-RACE-HFAT-FRWD", "LC-ISO-MTB-HFAT-FRWD", "LC-ASTM-C2-HFAT-FCOMP",
                      "LC-ASTM-C3-HFAT-FCOMP", "LC-TBIS-RACE-HFAT-S2-F", "LC-TBIS-MTB-HFAT-S2-FRWD"],
    "hfat_cycles": ["LC-ISO-RACE-HFAT-N", "LC-ISO-MTB-HFAT-N", "LC-ASTM-C2-HFAT-N",
                    "LC-ASTM-C3-HFAT-N", "LC-TBIS-RACE-HFAT-S1-N", "LC-TBIS-RACE-HFAT-S2-N"],
    "vfat_force": ["LC-ISO-RACE-VFAT-F", "LC-ISO-MTB-VFAT-F", "LC-ASTM-C2-VFAT-FMAX",
                   "LC-ASTM-C3-VFAT-FMAX", "LC-TBIS-RACE-VFAT-S2-F", "LC-TBIS-MTB-VFAT-S2-F"],
    "vfat_cycles": ["LC-ISO-RACE-VFAT-N", "LC-ASTM-C2-VFAT-N", "LC-TBIS-RACE-VFAT-S1-N",
                    "LC-TBIS-RACE-VFAT-S2-N"],
    "fmass_drop": ["LC-ISO-RACE-FMASS-DROP", "LC-ISO-MTB-FMASS-DROP", "LC-ASTM-C2-FMASS-DROP",
                   "LC-ASTM-C3-FMASS-DROP"],
    "fframe_drop": ["LC-ISO-RACE-FFRAME-DROP", "LC-ISO-MTB-FFRAME-DROP", "LC-ASTM-C3-FFRAME-DROP"],
    "fframe_m3": ["LC-ISO-RACE-FFRAME-M3", "LC-TBIS-RACE-FFRAME-S2-M3"],
    "fork_static": ["LC-ISO-RACE-FORK-STATIC", "LC-ISO-MTB-FORK-STATIC"],
    "fork_fatigue": ["LC-ISO-RACE-FORK-FAT", "LC-ISO-MTB-FORK-FAT", "LC-TBIS-MTB-FORK-FAT-S2"],
    "rear_triangle_force": ["LC-TBIS-REAR-TRI-FAT-F"],
    "rear_triangle_cycles": ["LC-TBIS-REAR-TRI-FAT-N"],
    "pedal_overload": ["LC-EFBE-GRAVITY-PEDAL-MAX"],
    "brake_mount_rearward": ["LC-ISO-RACE-BRAKEMOUNT-FRWD", "LC-ISO-MTB-BRAKEMOUNT-FRWD"],
    "brake_mount_forward": ["LC-ISO-RACE-BRAKEMOUNT-FFWD", "LC-ISO-MTB-BRAKEMOUNT-FFWD"],
}
# Sensitivity multiplier on the design basis: Mondince internal release protocol 1.3x
# ISO racing loads (cited in library/standards/README.md). Not a library record because
# it is a project choice; recorded in the build's loads-method.md.
SENSITIVITY_FACTOR_SOURCE = "Mondince internal 1.3x release protocol (MOND)"


# Pairs of records that specify the same test for overlapping use (gravel), compared
# for the >20 % escalation trigger in the R-003 brief.
CONFLICT_PAIRS = [
    ("LC-ASTM-C2-HFAT-FTEN", "LC-ISO-RACE-HFAT-FFWD"),
    ("LC-ASTM-C2-HFAT-FCOMP", "LC-ISO-RACE-HFAT-FRWD"),
    ("LC-ASTM-C2-HFAT-N", "LC-ISO-RACE-HFAT-N"),
    ("LC-ASTM-C2-VFAT-FMAX", "LC-ISO-RACE-VFAT-F"),
    ("LC-ASTM-C2-VFAT-N", "LC-ISO-RACE-VFAT-N"),
    ("LC-ISO-RACE-FMASS-DROP", "LC-ASTM-C2-FMASS-DROP"),
    ("LC-TBIS-RACE-PEDAL-S2-F", "LC-ISO-RACE-PEDAL-F"),
    ("LC-TBIS-RACE-HFAT-S2-F", "LC-ISO-RACE-HFAT-FFWD"),
    ("LC-TBIS-RACE-VFAT-S2-F", "LC-ISO-RACE-VFAT-F"),
    ("LC-ISO-MTB-FMASS-DROP", "LC-ISO-RACE-FMASS-DROP"),
    ("LC-ISO-MTB-HFAT-FFWD", "LC-ISO-RACE-HFAT-FFWD"),
    ("LC-ISO-MTB-PEDAL-F", "LC-ISO-RACE-PEDAL-F"),
]


def conflicts(lib: LoadLibrary):
    out = []
    for a, b in CONFLICT_PAIRS:
        va, vb = lib.value(a), lib.value(b)
        out.append((a, va, b, vb, (va - vb) / vb))
    return out


# Impact energy candidates (N*mm): falling-mass drop energies (striker mass x g x each
# drop-height record) and static energy-absorption requirements.
FMASS_STRIKER = "LC-ISO-RACE-FMASS-MASS"
FMASS_DROPS = ["LC-ISO-RACE-FMASS-DROP", "LC-ISO-MTB-FMASS-DROP", "LC-ASTM-C2-FMASS-DROP",
               "LC-ASTM-C3-FMASS-DROP"]
STATIC_ENERGIES = ["LC-TBIS-RACE-FMASS-S2-E", "LC-TBIS-MTB-FMASS-S2-E"]


def impact_energies(lib: LoadLibrary) -> list[tuple[float, str]]:
    m = lib.value(FMASS_STRIKER) / 1000.0
    out = [(setups.kg_to_N(m) * lib.value(rid), f"{FMASS_STRIKER} x g x {rid}") for rid in FMASS_DROPS]
    out += [(lib.value(rid), rid) for rid in STATIC_ENERGIES]
    return out


def design_basis(lib: LoadLibrary) -> dict[str, tuple[float, str, list[str]]]:
    out = {}
    en = impact_energies(lib)
    e, src = max(en)
    out["impact_energy_Nmm"] = (e, src, [s for _, s in en])
    for name, ids in DESIGN_BASIS.items():
        vals = []
        for rid in ids:
            try:
                vals.append((lib.value(rid), rid))
            except KeyError:
                continue  # missing values cannot be the most demanding; listed in README
        v, rid = max(vals)
        out[name] = (v, rid, ids)
    return out


def scale_up_only(value, build_mass, study_mass):
    """Scale a measured load linearly with rider mass, never below the study value."""
    return value * max(1.0, build_mass / study_mass)


def chainring_pitch_radius(teeth: int, pitch: float = 12.7) -> float:
    """Pitch radius of a bicycle chainring/cog (mm) for a 1/2-inch pitch chain."""
    return pitch / (2.0 * math.sin(math.pi / teeth))


@dataclass
class Envelope:
    n_tension: float = 0.0
    n_compression: float = 0.0
    torque: float = 0.0
    moment: float = 0.0
    drivers: dict = field(default_factory=dict)

    def update(self, mf, tag):
        if mf.N > self.n_tension:
            self.n_tension, self.drivers["N+"] = mf.N, tag
        if -mf.N > self.n_compression:
            self.n_compression, self.drivers["N-"] = -mf.N, tag
        if abs(mf.T) > self.torque:
            self.torque, self.drivers["T"] = abs(mf.T), tag
        if mf.M_max > self.moment:
            self.moment, self.drivers["M"] = mf.M_max, tag


@dataclass
class RangeEnvelope:
    """Fatigue ranges: for one stiffness variant and one *cycle group*, all sub-cases in
    the group plus the unloaded state are treated as states visited within one load
    cycle; the range of each stress resultant is the largest difference between any two
    states. Sub-cases that describe alternative fixtures or force senses (different
    groups, see cycle_group) are never paired; the envelope is the max over groups."""
    n_range: float = 0.0
    t_range: float = 0.0
    m_range: float = 0.0

    def update_from_states(self, states):
        import itertools
        import numpy as np
        zero = (0.0, 0.0, np.zeros(2), np.zeros(2))
        for a, b in itertools.combinations(list(states) + [zero], 2):
            self.n_range = max(self.n_range, abs(a[0] - b[0]))
            self.t_range = max(self.t_range, abs(a[1] - b[1]))
            self.m_range = max(self.m_range, float(np.linalg.norm(a[2] - b[2])),
                               float(np.linalg.norm(a[3] - b[3])))


def cycle_group(tag: str) -> str:
    """Sub-cases visited within one fatigue cycle share a group. Tags of the form
    'L/<rest>' or 'R/<rest>' (alternating pedals) group by <rest> (same tilt sense and
    fixture reading); all other tags of a case form one group (e.g. forward/rearward)."""
    parts = tag.split("/")
    if len(parts) > 1 and parts[0] in ("L", "R"):
        return "/".join(parts[1:])
    return "all"


def stiffness_variants(base_sections, factors):
    yield "baseline", base_sections
    for g in TUBE_GROUPS:
        for f in factors:
            s = dict(base_sections)
            s[g] = base_sections[g].scaled(f)
            yield f"{g}x{f:g}", s


def run(build_path, geometry_path, library_path):
    with open(build_path) as fh:
        build = yaml.safe_load(fh)
    geo, sec_records, gdoc = load_build_geometry(geometry_path)
    mi = {k: (v["value"] if isinstance(v, dict) else v) for k, v in gdoc["model_inputs"].items()}
    lib = LoadLibrary(library_path)
    base_sections = sections_from_records(sec_records)
    db = design_basis(lib)
    m_rider = float(build["rider"]["mass_kg"])
    m_bike = float(mi["bike_mass_kg"])
    W_r = setups.kg_to_N(m_rider)
    crank = float(mi["crank_length"])
    bar_fracs = list(mi["rider_bar_fractions"])
    ring_r = chainring_pitch_radius(int(mi["chainring_teeth"]))
    cog_r = chainring_pitch_radius(int(mi["cog_teeth"]))
    g_m = lambda rid: lib.value(rid) / 1000.0  # g -> kg

    # riding magnitudes (scaled up only)
    sprint_from_force = scale_up_only(lib.value("LC-RIDE-SPRINT-PEDAL-F"), m_rider, g_m("LC-RIDE-SPRINT-PEDAL-F-MASS"))
    tq = lib.value("LC-RIDE-SPRINT-TORQUE") + lib.value("LC-RIDE-SPRINT-TORQUE-SD")
    sprint_from_torque = scale_up_only(tq / crank, m_rider, g_m("LC-RIDE-SPRINT-TORQUE-MASS"))
    sprint_force = max(sprint_from_force, sprint_from_torque)  # D-014
    off_m = g_m("LC-RIDE-OFFROAD-MASS")
    front_imp = scale_up_only(lib.value("LC-RIDE-OFFROAD-FRONT"), m_rider, off_m)
    rear_imp = scale_up_only(lib.value("LC-RIDE-OFFROAD-REAR"), m_rider, off_m)
    decel = lib.value("LC-RIDE-BRAKE-DECEL-PITCHOVER", "high")

    v = {k: x[0] for k, x in db.items()}
    cases = {}  # name -> list of (subtag, callable(frame, fp) -> info)

    def pedal_rig(force, angle, side, out, rear):
        return lambda fr, fp: setups.iso_pedalling(
            fr, fp, force, lib.value("LC-ISO-RACE-PEDAL-CRANK"), angle,
            lib.value("LC-ISO-RACE-PEDAL-Q"), lib.value("LC-ISO-RACE-PEDAL-TILT"),
            lib.value("LC-ISO-RACE-PEDAL-RC"), lib.value("LC-ISO-RACE-PEDAL-TIE"),
            side=side, tilt_outward=out, rear_restraint=rear)

    iso_angle = lib.value("LC-ISO-RACE-PEDAL-ANGLE")
    cases["DB-PEDAL (fatigue peak)"] = [
        (f"{side}/{'out' if out else 'in'}/{rear}", pedal_rig(v["pedal_force"], iso_angle, side, out, rear))
        for rear in setups.REAR_RESTRAINTS for side in ("L", "R") for out in (True, False)]
    def overload_rig(side, out, rear):
        # EFBe: single pedal, crank at 6 o'clock, force tilted laterally; dummy crank length
        # and pedal offset are not in the source -> ISO rig values (LC-ISO-RACE-PEDAL-CRANK/Q)
        return lambda fr, fp: setups.iso_pedalling(
            fr, fp, v["pedal_overload"], lib.value("LC-ISO-RACE-PEDAL-CRANK"),
            lib.value("LC-EFBE-GRAVITY-PEDAL-MAX-CRANK"), lib.value("LC-ISO-RACE-PEDAL-Q"),
            lib.value("LC-EFBE-GRAVITY-PEDAL-MAX-ANGLE"), lib.value("LC-ISO-RACE-PEDAL-RC"),
            lib.value("LC-ISO-RACE-PEDAL-TIE"), side=side, tilt_outward=out, rear_restraint=rear)

    cases["DB-PEDAL-OVERLOAD (static)"] = [
        (f"{side}/{'out' if out else 'in'}/{rear}", overload_rig(side, out, rear))
        for rear in setups.REAR_RESTRAINTS for side in ("L", "R") for out in (True, False)]
    cases["DB-REAR-TRI (fatigue peak)"] = [
        ("down", lambda fr, fp: setups.rear_triangle_fatigue(fr, fp, v["rear_triangle_force"]))]
    cases["DB-HFAT (fatigue peak)"] = [
        ("forward", lambda fr, fp: setups.iso_horizontal(fr, fp, v["hfat_forward"])),
        ("rearward", lambda fr, fp: setups.iso_horizontal(fr, fp, -v["hfat_rearward"]))]
    cases["DB-VFAT (fatigue peak)"] = [
        ("down", lambda fr, fp: setups.iso_vertical(fr, fp, v["vfat_force"],
                                                    lib.value("LC-ISO-RACE-VFAT-H3"),
                                                    lib.value("LC-ISO-RACE-VFAT-OFFSET")))]
    cases["DB-FMASS (impact screening)"] = [
        (f"drop-energy/{rear}", (lambda rear: lambda fr, fp: setups.falling_mass_screening(
            fr, fp, lib.value("LC-ISO-RACE-FMASS-MASS") / 1000.0, v["fmass_drop"], rear))(rear))
        for rear in setups.IMPACT_RESTRAINTS]
    cases["DB-IMPACT-ENERGY (impact screening, governing)"] = [
        (f"design-basis-energy/{rear}", (lambda rear: lambda fr, fp: setups.impact_energy_screening(
            fr, fp, v["impact_energy_Nmm"], rear))(rear))
        for rear in setups.IMPACT_RESTRAINTS]
    cases["DB-FORK-REACTION (fatigue peak)"] = [
        (sense, (lambda sgn: lambda fr, fp: setups.fork_reaction(fr, fp, sgn * v["fork_fatigue"]))(sgn))
        for sense, sgn in (("forward", 1.0), ("rearward", -1.0))]
    cases["R-SPRINT (static)"] = [
        (side, (lambda side: lambda fr, fp: setups.standing_sprint(
            fr, fp, sprint_force, W_r, crank, lib.value("LC-ISO-RACE-PEDAL-Q"),
            float(geo["handlebar_half_width"]), side, ring_r, cog_r, float(mi["chainline"])))(side))
        for side in ("L", "R")]
    cases["R-SADDLE (static)"] = [
        ("down", lambda fr, fp: setups.saddle_vertical(fr, fp, lib.value("LC-RIDE-SEAT-SERVICE")))]
    cases["R-BAR-CURB (static)"] = [
        ("down", lambda fr, fp: setups.handlebar_vertical(fr, fp, lib.value("LC-RIDE-BAR-CURB")))]
    cases["R-FORK-CURB (static)"] = [
        ("rearward", lambda fr, fp: setups.front_axle_horizontal(fr, fp, lib.value("LC-RIDE-FORK-CURB")))]
    postures = {k: dict(v) for k, v in mi["rider_postures"].items()}
    cases["R-FRONT-IMPACT (static)"] = [
        (k, (lambda pts: lambda fr, fp: setups.wheel_impact(fr, fp, front_imp, "front", pts))(pts))
        for k, pts in postures.items()]
    cases["R-REAR-IMPACT (static)"] = [
        (k, (lambda pts: lambda fr, fp: setups.wheel_impact(fr, fp, rear_imp, "rear", pts))(pts))
        for k, pts in postures.items()]
    cases["R-BRAKE (static)"] = [
        (f"bar{f:g}", (lambda f: lambda fr, fp: setups.hard_braking(
            fr, fp, m_rider, m_bike, decel, float(geo["wheel_radius"]), f))(f))
        for f in bar_fracs]

    factors = [float(x) for x in mi["stiffness_variant_factors"]]
    envelopes = {c: {g: Envelope() for g in TUBE_GROUPS} for c in cases}
    ranges = {c: {g: RangeEnvelope() for g in TUBE_GROUPS} for c in cases if "fatigue" in c}
    infos = {}
    import numpy as np
    for vname, secs in stiffness_variants(base_sections, factors):
        fr, fp = build_frame(geo, secs)
        for cname, subs in cases.items():
            states = {}  # member -> list of (N, T, M_i vec, M_j vec)
            for tag, fn in subs:
                info = fn(fr, fp)
                res = fr.solve()
                if vname == "baseline":
                    infos[(cname, tag)] = (info, {n: r[:3].round(1).tolist() for n, r in res.reactions.items()})
                if isinstance(info, dict) and info.get("physical", 1.0) == 0.0:
                    continue  # excluded from envelope; still listed in sub-case information
                for mf in res.member_forces.values():
                    if mf.group in TUBE_GROUPS:
                        envelopes[cname][mf.group].update(mf, f"{tag}|{vname}")
                        states.setdefault((mf.name, cycle_group(tag)), (mf.group, []))[1].append(
                            (mf.N, mf.T, np.array([mf.My_i, mf.Mz_i]), np.array([mf.My_j, mf.Mz_j])))
            if cname in ranges:
                for _, (grp, st) in states.items():
                    ranges[cname][grp].update_from_states(st)
    return {"conflicts": conflicts(lib), "design_basis": db, "envelopes": envelopes,
            "ranges": ranges, "infos": infos,
            "checks": geometry_checks(geo), "riding": {
                "sprint_pedal_force_from_force_study": sprint_from_force,
                "sprint_pedal_force_from_torque_study": sprint_from_torque,
                "sprint_pedal_force_used": sprint_force,
                "front_impact": front_imp, "rear_impact": rear_imp,
                "brake_decel": decel, "rider_weight_N": W_r,
                "chainring_radius": ring_r, "cog_radius": cog_r},
            "variants": 1 + len(TUBE_GROUPS) * len(factors)}


def to_markdown(out) -> str:
    L = []
    L.append("### Geometry consistency checks (calcs/frame/geometry.py::geometry_checks)\n")
    for k, val in out["checks"].items():
        L.append(f"- {k}: {val:.1f} mm")
    L.append("\n### Source comparisons (difference of first relative to second)\n")
    L.append("| record A | A | record B | B | (A-B)/B | > 20 %? |\n|---|---|---|---|---|---|")
    for a, va, b, vb, d in out["conflicts"]:
        L.append(f"| {a} | {va:g} | {b} | {vb:g} | {d:+.1%} | {'YES' if abs(d) > 0.2 else 'no'} |")
    L.append("\n### Design basis (most demanding public value per test, rule D-014)\n")
    L.append("| quantity | value | governing record | candidates |\n|---|---|---|---|")
    for k, (val, rid, ids) in out["design_basis"].items():
        L.append(f"| {k} | {val:g} | {rid} | {', '.join(ids)} |")
    L.append("\n### Riding-case magnitudes (scaled up only; D-014 max)\n")
    for k, val in out["riding"].items():
        L.append(f"- {k}: {val:.1f}")
    L.append(f"\n### Tube load envelopes (N, N·mm) — {out['variants']} stiffness variants each\n")
    L.append("N+ = max tension, N- = max compression, |T| = max torque, M = max resultant bending moment.\n")
    for cname, groups in out["envelopes"].items():
        L.append(f"\n**{cname}**\n")
        L.append("| tube | N+ (N) | N- (N) | abs T (N·mm) | M (N·mm) | M driver |\n|---|---|---|---|---|---|")
        for g, e in groups.items():
            L.append(f"| {g} | {e.n_tension:.0f} | {e.n_compression:.0f} | {e.torque:.0f} | "
                     f"{e.moment:.0f} | {e.drivers.get('M', '-')} |")
    L.append("\n### Fatigue ranges (max difference between any two states of the cycle, incl. unloaded)\n")
    for cname, groups in out["ranges"].items():
        L.append(f"\n**{cname} — ranges**\n")
        L.append("| tube | N range (N) | T range (N·mm) | M range (N·mm) |\n|---|---|---|---|")
        for g, e in groups.items():
            L.append(f"| {g} | {e.n_range:.0f} | {e.t_range:.0f} | {e.m_range:.0f} |")
    L.append("\n### Sub-case information and baseline support reactions (N)\n")
    for (cname, tag), (info, reac) in out["infos"].items():
        if isinstance(info, (int, float)):
            info = {"tie_rod_tension": info}
        info_s = "" if info is None else ", ".join(f"{k}={v:.1f}" for k, v in info.items())
        L.append(f"- {cname} [{tag}]: {info_s} reactions={reac}")
    return "\n".join(L)


if __name__ == "__main__":
    if len(sys.argv) != 4:
        print(__doc__)
        sys.exit(2)
    print(to_markdown(run(*sys.argv[1:])))
