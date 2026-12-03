"""Build a 3D beam model of a diamond bicycle frame from a geometry file.

Frame-agnostic: every dimension comes from the build's geometry YAML
(e.g. builds/<build-id>/requirements/placeholder-geometry.yaml). Nothing here is
specific to any build.

Frame axes (docs/glossary.md): X forward, Y to the rider's left, Z up, origin at
the bottom-bracket (BB) centre. Drive side (chain) is the right side, i.e. -Y.

Geometry file format: a mapping `geometry:` of key -> record, each record having at
least `value` and `units` (see skill provenance-and-units). Angles in degrees,
lengths in mm. Required keys are listed in REQUIRED_KEYS; optional keys have the
defaults in OPTIONAL_KEYS (the defaults are zero offsets, not dimensions).

Section properties come from a mapping `model_sections:` of tube group -> record
with `od`, `wall`, `E`, `G` (mm, mm, MPa, MPa) or `rigid: true`.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
import yaml

from .beam3d import Frame, Section

REQUIRED_KEYS = (
    "stack", "reach", "head_tube_length", "head_tube_angle", "seat_tube_angle",
    "seat_tube_length", "chainstay_length", "bb_drop", "front_center", "fork_offset",
    "wheel_radius", "rear_hub_spacing", "bb_shell_width",
    "steerer_stack_above_head_tube", "stem_length", "handlebar_half_width",
    "saddle_height_above_seat_tube_top",
)
OPTIONAL_KEYS = {
    "tt_junction_below_ht_top": 0.0,
    "dt_junction_above_ht_bottom": 0.0,
    "tt_junction_below_st_top": 0.0,
    "ss_junction_below_st_top": 0.0,
    "lower_headset_stack": 0.0,
}
# If `fork_axle_to_crown` is given, the front axle is placed from the fork
# (crown at head-tube bottom + lower headset stack + axle-to-crown along the steering
# axis, plus fork_offset perpendicular to it, forward). Otherwise it is placed from
# `front_center` at the BB-drop height.
TUBE_GROUPS = ("HT", "TT", "DT", "ST", "SS", "CS")
RIGID_GROUPS = ("BB", "AXLE", "STEERER", "FORK")
RIGID_FACTOR = 1.0e3  # rigid members: this many times the stiffest tube's section values


def _value(rec):
    if isinstance(rec, dict):
        if "value" in rec:
            return float(rec["value"])
        if "nominal" in rec:
            return float(rec["nominal"])
        raise KeyError(f"record {rec.get('id')} has no value/nominal")
    return float(rec)


def load_build_geometry(path) -> tuple[dict, dict, dict]:
    """Return (geometry values, section records, raw document) from a geometry YAML."""
    with open(path) as fh:
        doc = yaml.safe_load(fh)
    geo = {k: _value(v) for k, v in doc["geometry"].items()}
    missing = [k for k in REQUIRED_KEYS if k not in geo]
    if missing:
        raise KeyError(f"geometry file missing keys: {missing}")
    for k, d in OPTIONAL_KEYS.items():
        geo.setdefault(k, d)
    sections = doc.get("model_sections", {})
    return geo, sections, doc


def sections_from_records(records: dict) -> dict[str, Section]:
    out = {}
    for group, rec in records.items():
        if rec.get("rigid"):
            continue
        out[group] = Section.round_tube(_value(rec["od"]), _value(rec["wall"]),
                                        _value(rec["E"]), _value(rec["G"]))
    missing = [g for g in TUBE_GROUPS if g not in out]
    if missing:
        raise KeyError(f"model_sections missing tube groups: {missing}")
    stiff = Section(EA=max(s.EA for s in out.values()), EIy=max(s.EIy for s in out.values()),
                    EIz=max(s.EIz for s in out.values()), GJ=max(s.GJ for s in out.values()))
    rigid = stiff.scaled(RIGID_FACTOR)
    for g in RIGID_GROUPS:
        rec = records.get(g)
        if rec is None or rec.get("rigid"):
            out[g] = rigid
        else:
            out[g] = Section.round_tube(_value(rec["od"]), _value(rec["wall"]),
                                        _value(rec["E"]), _value(rec["G"]))
    return out


@dataclass
class FramePoints:
    """Key points of the frame (mm, frame axes) and unit vectors."""
    points: dict[str, np.ndarray]
    steer_down: np.ndarray  # unit vector along steering axis, pointing down/forward
    seat_up: np.ndarray     # unit vector along seat-tube axis, pointing up/back


def frame_points(g: dict) -> FramePoints:
    hta, sta = math.radians(g["head_tube_angle"]), math.radians(g["seat_tube_angle"])
    a = np.array([math.cos(hta), 0.0, -math.sin(hta)])   # steering axis, downward
    s = np.array([-math.cos(sta), 0.0, math.sin(sta)])   # seat axis, upward
    drop = g["bb_drop"]
    p = {}
    p["BB"] = np.zeros(3)
    p["BB_L"] = np.array([0.0, g["bb_shell_width"] / 2, 0.0])
    p["BB_R"] = np.array([0.0, -g["bb_shell_width"] / 2, 0.0])
    cs_x = math.sqrt(g["chainstay_length"] ** 2 - drop ** 2)
    p["RA"] = np.array([-cs_x, 0.0, drop])
    p["RA_L"] = p["RA"] + [0.0, g["rear_hub_spacing"] / 2, 0.0]
    p["RA_R"] = p["RA"] + [0.0, -g["rear_hub_spacing"] / 2, 0.0]
    p["HT_TOP"] = np.array([g["reach"], 0.0, g["stack"]])
    p["HT_BOT"] = p["HT_TOP"] + g["head_tube_length"] * a
    if g.get("fork_axle_to_crown"):
        n = np.array([math.sin(hta), 0.0, math.cos(hta)])  # perpendicular to axis, forward
        p["FA"] = (p["HT_BOT"] + (g["lower_headset_stack"] + g["fork_axle_to_crown"]) * a
                   + g["fork_offset"] * n)
    else:
        fc_x = math.sqrt(g["front_center"] ** 2 - drop ** 2)
        p["FA"] = np.array([fc_x, 0.0, drop])
    p["TT_HT"] = p["HT_TOP"] + g["tt_junction_below_ht_top"] * a
    p["DT_HT"] = p["HT_BOT"] - g["dt_junction_above_ht_bottom"] * a
    p["ST_TOP"] = g["seat_tube_length"] * s
    p["TT_ST"] = p["ST_TOP"] - g["tt_junction_below_st_top"] * s
    p["SS_ST"] = p["ST_TOP"] - g["ss_junction_below_st_top"] * s
    p["STEM"] = p["HT_TOP"] - g["steerer_stack_above_head_tube"] * a
    p["BAR"] = p["STEM"] + np.array([g["stem_length"], 0.0, 0.0])
    p["SADDLE"] = p["ST_TOP"] + g["saddle_height_above_seat_tube_top"] * s
    return FramePoints(p, a, s)


def geometry_checks(g: dict) -> dict[str, float]:
    """Derived quantities used to check a geometry record for consistency."""
    fp = frame_points(g)
    p, a = fp.points, fp.steer_down
    # perpendicular distance of the front axle from the steering axis (= fork offset)
    v = p["FA"] - p["HT_TOP"]
    offset = float(np.linalg.norm(v - np.dot(v, a) * a))
    hta = math.radians(g["head_tube_angle"])
    trail = (g["wheel_radius"] * math.cos(hta) - g["fork_offset"]) / math.sin(hta)
    # fork length from crown (head tube bottom) to axle, measured along steering axis
    t_axle = np.dot(p["FA"] - p["HT_BOT"], a)
    wheelbase = float(p["FA"][0] - p["RA"][0])
    sta = math.radians(g["seat_tube_angle"])
    ett = g["reach"] + g["stack"] / math.tan(sta)
    fc_pub = math.hypot(math.sqrt(g["front_center"] ** 2 - g["bb_drop"] ** 2), g["bb_drop"])
    front_center_model = float(np.hypot(p["FA"][0], p["FA"][2]))
    return {"fork_offset_from_points": offset, "trail": trail,
            "front_center_model": front_center_model,
            "front_center_published": fc_pub,
            "front_axle_height_above_bb": float(p["FA"][2]),
            "axle_to_crown_along_axis": float(t_axle), "wheelbase": wheelbase,
            "effective_top_tube": ett,
            "bb_height": g["wheel_radius"] - g["bb_drop"]}


def build_frame(g: dict, sections: dict[str, Section]) -> tuple[Frame, FramePoints]:
    """Create the beam model. Nodes that coincide (zero junction offsets) are merged."""
    fp = frame_points(g)
    pts = fp.points
    fr = Frame()
    alias: dict[str, str] = {}
    for name, xyz in pts.items():
        if name in ("BAR", "SADDLE"):
            continue  # load points only, attached by rigid offset to STEM / ST_TOP
        for existing, exyz in fr.nodes.items():
            if np.linalg.norm(exyz - xyz) < 1e-6:
                alias[name] = existing
                break
        else:
            fr.add_node(name, xyz)
            alias[name] = name

    def n(x):
        return alias[x]

    def chain(group, names, ref=None):
        seq = []
        for nm in names:
            if not seq or n(nm) != seq[-1]:
                seq.append(n(nm))
        for k in range(len(seq) - 1):
            fr.add_member(f"{group}{k + 1}" if len(seq) > 2 else group, seq[k], seq[k + 1],
                          sections[group], ref=ref, group=group)

    chain("HT", ["HT_TOP", "TT_HT", "DT_HT", "HT_BOT"])
    chain("TT", ["TT_HT", "TT_ST"])
    chain("DT", ["BB", "DT_HT"])
    # seat tube: BB -> lower of the two junctions -> upper -> top
    upper = sorted(["SS_ST", "TT_ST"], key=lambda k: pts[k][2])
    chain("ST", ["BB", upper[0], upper[1], "ST_TOP"])
    fr.add_member("CS_L", n("BB_L"), n("RA_L"), sections["CS"], group="CS")
    fr.add_member("CS_R", n("BB_R"), n("RA_R"), sections["CS"], group="CS")
    fr.add_member("SS_L", n("SS_ST"), n("RA_L"), sections["SS"], group="SS")
    fr.add_member("SS_R", n("SS_ST"), n("RA_R"), sections["SS"], group="SS")
    fr.add_member("BB_SHELL_L", n("BB"), n("BB_L"), sections["BB"], group="BB")
    fr.add_member("BB_SHELL_R", n("BB"), n("BB_R"), sections["BB"], group="BB")
    fr.add_member("AXLE_L", n("RA"), n("RA_L"), sections["AXLE"], group="AXLE")
    fr.add_member("AXLE_R", n("RA"), n("RA_R"), sections["AXLE"], group="AXLE")
    fr.add_member("FORK", n("HT_BOT"), n("FA"), sections["FORK"], group="FORK")
    fr.add_member("STEERER", n("HT_TOP"), n("STEM"), sections["STEERER"], group="STEERER")
    fr.alias = alias  # type: ignore[attr-defined]
    return fr, fp
