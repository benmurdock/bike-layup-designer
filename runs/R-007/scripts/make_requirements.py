"""R-007: generate per-tube requirements for gravel-01.

Run from the repository root:
    python3 runs/R-007/scripts/make_requirements.py

Writes:
    builds/gravel-01/requirements/tube-requirements.yaml   (REQ- records, fully generated)
    the generated block of builds/gravel-01/requirements/TUBE-REQUIREMENTS.md
    runs/R-007/scripts/output/*.txt                        (logs of every check)

Every number in the outputs is computed here from records read by ID (library,
build files, decisions) or is a proposal record defined in PROPOSALS below with its
basis. Nothing is retyped from another record.
"""
from __future__ import annotations

import copy
import json
import math
import re
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "calcs"))

from calcs.sections import tube as sec  # noqa: E402
from calcs.materials import ply_model as pm  # noqa: E402
from frame import run_build as rb  # noqa: E402
from frame.geometry import frame_points, load_build_geometry  # noqa: E402
from frame.loadlib import LoadLibrary  # noqa: E402

BUILD = ROOT / "builds/gravel-01/build.yaml"
GEOM = ROOT / "builds/gravel-01/requirements/placeholder-geometry.yaml"
LOADS = ROOT / "library/standards/load-cases.yaml"
LOADS_MD = ROOT / "builds/gravel-01/requirements/loads-method.md"
TUBESETS = ROOT / "library/benchmarks/metal-tubesets.yaml"
GRADES = ROOT / "library/benchmarks/metal-grades.yaml"
CARBON = ROOT / "library/benchmarks/carbon-tubes.yaml"
OUT_YAML = ROOT / "builds/gravel-01/requirements/tube-requirements.yaml"
OUT_MD = ROOT / "builds/gravel-01/requirements/TUBE-REQUIREMENTS.md"
OUT_DIR = ROOT / "runs/R-007/scripts/output"
SCRIPT = "runs/R-007/scripts/make_requirements.py"
TUBES = ("TT", "DT", "ST", "HT", "CS", "SS")

# ----------------------------------------------------------------------------------
# Proposals and basis values that are NOT in any library record. Each is a REQ record
# with its basis. Status 'assumed' / 'literature' as per the provenance skill.
# ----------------------------------------------------------------------------------
PROPOSALS = [
    dict(id="REQ-G01-BASIS-STEEL-E", quantity="steel Young's modulus for stiffness targets", value=210000,
         units="MPa", status="literature", confidence="medium",
         source="decisions/DECISIONS.md D-016 (CTO, applying owner rule D-014 to library/verification/VER-001.md escalation table: 'E = 210 GPa, G = 81 GPa')",
         notes="Upper end of the verifier's sourced 200-210 GPa range. No MAT- record holds this value yet (consistency finding C-03). Real-tube description values (205 GPa) are not used for targets."),
    dict(id="REQ-G01-BASIS-STEEL-G", quantity="steel shear modulus for stiffness targets", value=81000,
         units="MPa", status="literature", confidence="medium", source="decisions/DECISIONS.md D-016; library/verification/VER-001.md",
         notes="Carried separately from E (D-016)."),
    dict(id="REQ-G01-FOS-STATIC", quantity="factor of safety on static design loads (riding cases R-* and static standard case DB-PEDAL-OVERLOAD)",
         value=1.5, units="-", status="literature", confidence="medium",
         source="14 CFR 25.303 (ultimate load = 1.5 x limit load), the usual composites-practice ultimate factor; not retrieved in this run (no web access) - confirm at G1 expert review",
         notes="PROPOSAL for owner approval at G1. Applied to loads; strains at FoS x load are checked against REQ-G01-STRAIN-* ultimate limits built from low-case (stacked worst) ply properties, which stand in for statistically based (B-basis) allowables that we do not have."),
    dict(id="REQ-G01-FOS-IMPACT-SCREEN", quantity="factor of safety on impact-screening loads (DB-IMPACT-ENERGY, DB-FMASS)",
         value=1.0, units="-", status="assumed", confidence="low",
         source="Project proposal. Basis: loads-method.md s.4 item 2 states the screening force is high (rigid fork, all energy stored elastically); this run's steel calibration (output/steel_calibration.txt) shows the proven steel benchmark tubes exceed yield under the screening loads, so the screen is not calibrated against real frames.",
         notes="PROPOSAL. Alternative for the owner: 1.5 (= REQ-G01-FOS-STATIC). With 1.0 the physical falling-mass and falling-frame tests (G4) are the pass criterion, and this check only screens."),
    dict(id="REQ-G01-FOS-FATIGUE", quantity="factor of safety on fatigue design loads (DB-PEDAL, DB-HFAT, DB-VFAT, DB-REAR-TRI, DB-FORK-REACTION)",
         value=1.0, units="-", status="assumed", confidence="low",
         source="Project proposal: the fatigue loads already combine the highest public force with the highest public cycle count (library/standards/README.md s.3a); life and scatter margin is put in the strain limit through REQ-G01-KFAT.",
         notes="PROPOSAL. Equivalent to a factor of 1/REQ-G01-KFAT against the ultimate strain limit."),
    dict(id="REQ-G01-FOS-BUCKLING", quantity="factor of safety on loads for local/shell buckling (all static and fatigue-peak cases)",
         value=1.5, units="-", status="assumed", confidence="medium",
         source="Same as REQ-G01-FOS-STATIC; buckling is sudden, so the impact-screening relief (REQ-G01-FOS-IMPACT-SCREEN) is NOT applied to fatigue peaks.",
         notes="PROPOSAL. Impact-screening cases use REQ-G01-FOS-IMPACT-SCREEN for buckling as for strain. Knockdown per REQ-G01-BUCKLING-KNOCKDOWN."),
    dict(id="REQ-G01-KDAM", quantity="impact-damage (barely visible impact damage) knockdown on ply failure strains",
         value=0.5, units="-", status="assumed", confidence="low",
         source="Engineering judgement, composites practice: barely visible impact damage commonly reduces the compressive strength of untoughened epoxy laminates by about half (CMH-17 Vol. 3 damage-tolerance guidance; not retrieved in this run). Applied to tension, compression and shear (conservative).",
         notes="PROPOSAL. Replace with compression-after-impact data from trial-tube offcuts (Q-13). Gravel use (rock strikes on DT and CS) makes impact damage likely."),
    dict(id="REQ-G01-KFAT", quantity="fatigue strain-limit fraction of the ultimate strain limit (covers 1e5 test cycles extended to ~1e8 service cycles)",
         value=0.5, units="-", status="assumed", confidence="low",
         source="Engineering judgement: woven/wet-layup carbon-epoxy in compression- and matrix-dominated fatigue loses a few percent of strength per decade of cycles (general composites literature; not retrieved); library/standards/README.md s.3 'not conservative' item 1 (TUHH ~1000x service cycles).",
         notes="PROPOSAL. Applied to the strain at the peak of each fatigue cycle (minimum load 0 or fully reversed, per loads-method.md)."),
    dict(id="REQ-G01-STRAIN-CAP", quantity="absolute cap on any fibre-direction design strain (damage-tolerance practice)",
         value=3000, units="µε", status="literature", confidence="low",
         source="Aerospace damage-tolerant design practice limits ultimate design strain to roughly 3000-4000 µε (e.g. Baker, Dutton & Kelly, Composite Materials for Aircraft Structures, 2nd ed., AIAA 2004; Niu, Composite Airframe Structures, 1992); not retrieved in this run. Lower end taken (D-002, D-014).",
         notes="Never governs with the current low-case ply data (their failure strains x REQ-G01-KDAM are lower); kept so better material data can never raise the limit above practice."),
    dict(id="REQ-G01-BUCKLING-KNOCKDOWN", quantity="imperfection knockdown for shell buckling of tubes",
         value="NASA SP-8007: axial gamma = 1 - 0.901(1 - exp(-phi)), bending gamma = 1 - 0.731(1 - exp(-phi)), phi = sqrt(R/t)/16; torsion gamma = 0.67", units="-",
         status="literature", confidence="medium",
         source="NASA SP-8007 'Buckling of thin-walled circular cylinders' (1965/1968, rev. 2020), as also named in .claude/skills/composite-tube-analysis/SKILL.md s.6; formulas from that document, not retrieved in this run",
         notes="Tube analyst implements with the scenario's low-case laminate stiffness and states the R/t used. Confirm the torsion value at G1 expert review."),
    dict(id="REQ-G01-CLEARANCE-TYRE", quantity="minimum clearance between tyre and any tube", value=6, units="mm",
         status="assumed", confidence="low",
         source="Typical framebuilding practice (owner: tyre and drivetrain specifics not needed, D-010); not a standard value",
         notes="Owner may set a different value; mud clearance on gravel argues for more, not less."),
    dict(id="REQ-G01-TYRE-WIDTH", quantity="design tyre width for clearance checks", low=40, nominal=40, high=45, units="mm",
         status="assumed", confidence="low",
         source="40 mm from GEO-G01-WHEEL-R basis (700x40 in the reference frame data); 45 mm upper value = typical endurance-gravel maximum, assumed",
         notes="Clearance requirements are computed for 'high' (D-014)."),
    dict(id="REQ-G01-SEATPOST-DIA", quantity="seatpost diameter (seat tube bore at the top)", value=27.2, units="mm",
         status="assumed", confidence="low",
         source="Most common round gravel seatpost size; Columbus Life/Zona seat tubes listed in BM-COL-TL286S635C104 / BM-COL-TZ286S550C101 have a 27.4 mm bore (computed), consistent with a 27.2 mm post",
         notes="Owner to confirm (Q-15)."),
    dict(id="REQ-G01-HEADSET-BORES", quantity="head-tube bearing bore options for a straight 1-1/8 in steerer (D-015)",
         value={"EC34": 34.0, "ZS44": 44.0, "IS42 (bearing OD)": 41.8}, units="mm",
         status="literature", confidence="medium",
         source="S.H.I.S. headset naming (number = cup bore in mm for EC/ZS); IS42 = 41.8 mm angular-contact bearing OD; typical values, not retrieved in this run",
         notes="Choice belongs to the owner/joints specialist (Q-16). The bearing seat is a joint/insert item (G3)."),
    dict(id="REQ-G01-JOINT-EDGE-ALLOWANCE", quantity="minimum head-tube length kept free above the TT footprint and below the DT footprint (headset cups and lug edge)",
         value=10, units="mm", status="assumed", confidence="low",
         source="Engineering judgement; to be replaced by the joints specialist's lug geometry (G3)", notes=""),
]


# ----------------------------------------------------------------------------------
# helpers
# ----------------------------------------------------------------------------------
def rec(id, quantity, units, status, confidence, source, notes="", **kw):
    r = {"id": id, "quantity": quantity}
    r.update(kw)
    r.update({"units": units, "status": status, "confidence": confidence, "source": source, "notes": notes})
    return r


def sig(x, n=4):
    if isinstance(x, (list, tuple)):
        return [sig(v, n) for v in x]
    if x is None or not math.isfinite(x):
        return x
    if abs(x) < 1e-3:
        return 0
    d = n - int(math.floor(math.log10(abs(x)))) - 1
    v = round(float(x), d)
    return int(v) if d <= 0 else v


def load_yaml(p):
    return yaml.safe_load(Path(p).read_text())


# ----------------------------------------------------------------------------------
# 1. benchmark lookup (by ID or set code; nothing retyped)
# ----------------------------------------------------------------------------------
TS = load_yaml(TUBESETS)
COL = {t["id"]: t for t in TS["columbus_tubes"]["tubes"]}
SETS = {s["id"]: s for s in TS["tubesets"]}
GR = load_yaml(GRADES)
GRADE = {r["id"]: r for g in GR["grades"] for r in g["records"]} if "grades" in GR else {}
if not GRADE:  # file layout: list under some key; search generically
    def _walk(o):
        if isinstance(o, dict):
            if "id" in o and str(o["id"]).startswith("MAT-"):
                yield o
            for v in o.values():
                yield from _walk(v)
        elif isinstance(o, list):
            for v in o:
                yield from _walk(v)
    GRADE = {r["id"]: r for r in _walk(GR)}


def set_tube(set_id, ttype):
    for t in SETS[set_id]["tubes"]:
        if t["type"] == ttype:
            return t
    raise KeyError((set_id, ttype))


def col_profile(row):
    od = row["od"]
    od1, od2 = (od, None) if not isinstance(od, list) else (od[0], od[1])
    cone = (row["cone_length"], row["cone_tip_od"]) if row.get("cone_length") else None
    if "wall_uniform" in row:
        return sec.uniform_profile(od1, row["wall_uniform"], row["length"], cone=cone)
    return sec.butted_profile(od1, row["wall"], row["butt_profile"], od_end2=od2, cone=cone)


def candidates():
    """Benchmark candidates per tube. Each: (label, ids, profile, shape, aspect, basis, inference)."""
    c = {t: [] for t in TUBES}
    life = "BM-SET-COL-LIFE-GRAVEL"
    zona = "BM-SET-COL-ZONA-GRAVEL-CX"
    adv = "BM-SET-COL-ZONA-ADVENTURE"
    # TT
    r = COL["BM-COL-TZ317T650C106"]
    c["TT"].append(dict(label="Zona 31.7 TT", ids=[zona, "BM-COL-TZ317T650C106"], prof=col_profile(r), grade="MAT-COLUMBUS-ZONA-YIELD",
                        basis="Columbus row (datasheet); link to the Zona Gravel/CX set TT (31.7, walls not listed) is an inference: it is the only Zona 31.7 TT row"))
    lt = set_tube(life, "TT")
    ref = COL["BM-COL-TL317T650C120"]
    bp = list(ref["butt_profile"])
    bp[2] = bp[2] - (ref["length"] - lt["length"])  # trim the centre to the set length
    c["TT"].append(dict(label="Life Gravel TT (butts assumed)", ids=[life, "BM-COL-TL317T650C120"],
                        prof=sec.butted_profile(lt["od"], lt["wall"], bp), grade="MAT-COLUMBUS-OMNICROM-YIELD",
                        basis="Set lists OD/walls/length but no butt lengths; butt and taper lengths ASSUMED equal to BM-COL-TL317T650C120 (same family, same centre wall), centre trimmed to the set length"))
    # DT
    c["DT"].append(dict(label="Life Gravel DT", ids=[life, "BM-COL-TL380D670C177"], prof=col_profile(COL["BM-COL-TL380D670C177"]),
                        grade="MAT-COLUMBUS-OMNICROM-YIELD", basis="Set tube matched to Columbus row (VER-001: justified)"))
    c["DT"].append(dict(label="Zona Adventure DT", ids=[adv, "BM-COL-TZ420D670C157"], prof=col_profile(COL["BM-COL-TZ420D670C157"]),
                        grade="MAT-COLUMBUS-ZONA-YIELD", basis="Set lists a 42 x 670 Zona DT without walls; the only Zona 42 x 670 Columbus row is used (inference, labelled in the library)"))
    # ST
    c["ST"].append(dict(label="Life Gravel ST", ids=[life, "BM-COL-TL286S635C104"], prof=col_profile(COL["BM-COL-TL286S635C104"]),
                        grade="MAT-COLUMBUS-OMNICROM-YIELD", basis="Set tube matched to Columbus row (VER-001: justified)"))
    c["ST"].append(dict(label="Zona Gravel ST", ids=[zona, "BM-COL-TZ286S550C101"], prof=col_profile(COL["BM-COL-TZ286S550C101"]),
                        grade="MAT-COLUMBUS-ZONA-YIELD", basis="Set ST ZON113550 'likely' this row (inference, library)"))
    # HT
    h = set_tube(life, "HT")
    c["HT"].append(dict(label="Life Gravel HT", ids=[life], prof=sec.uniform_profile(h["od"], h["wall_uniform"], h["length"]),
                        grade="MAT-COLUMBUS-OMNICROM-YIELD", basis="Set listing (literature)"))
    h = set_tube(zona, "HT")
    c["HT"].append(dict(label="Zona Gravel HT", ids=[zona], prof=sec.uniform_profile(h["od"], h["wall_uniform"], h["length"]),
                        grade="MAT-COLUMBUS-ZONA-YIELD", basis="Set listing (literature)"))
    # CS (oval; height assumed vertical)
    cs = set_tube(life, "CS")
    hgt, wid = max(cs["oval"]), min(cs["oval"])
    c["CS"].append(dict(label="Life Gravel CS (oval)", ids=[life], prof=sec.uniform_profile(hgt, cs["wall_uniform"], cs["length"]),
                        shape="ellipse", aspect=wid / hgt, grade="MAT-COLUMBUS-OMNICROM-YIELD",
                        basis="Set listing: oval, uniform wall, no taper data -> uniform full section (higher stiffness, D-014). ASSUMED: long oval axis vertical (frame X-Z plane)"))
    z = COL["BM-COL-TZ240C425S176"]
    c["CS"].append(dict(label="Zona 24 CS (oval, centre wall)", ids=[zona, "BM-COL-TZ240C425S176"],
                        prof=sec.uniform_profile(max(z["oval"]), z["wall"][1], z["length"]), shape="ellipse",
                        aspect=min(z["oval"]) / max(z["oval"]), grade="MAT-COLUMBUS-ZONA-YIELD",
                        basis="Section-only comparison (oval dims at the thin wall; ovalised length and cone not modelled); inference link to the Zona set"))
    # SS
    ss = set_tube(life, "SS")
    zs = COL[ss["matches_section_of"]]
    c["SS"].append(dict(label="Life Gravel SS (Zona 16 x 0.7, coned)", ids=[life, ss["matches_section_of"]], prof=col_profile(zs),
                        grade="MAT-COLUMBUS-ZONA-YIELD", basis="Set tube; section and cone from the matched Columbus row (VER-001: justified). Cone assumed at the dropout end, constant wall"))
    return c


def section_targets(cand, E, G):
    shape = cand.get("shape", "round")
    asp = cand.get("aspect", 1.0)
    xs, A, Iv, J = sec.section_along(cand["prof"], n=801 if shape == "ellipse" else 4001, shape=shape, aspect=asp)
    out = {"xs": xs, "A": A, "J": J, "Iv": Iv}
    if shape == "ellipse":
        # lateral bending: Iz of the same oval (width = od * aspect, height = od)
        Il = np.array([sec.elliptical_tube(o * asp, o, w).Iz for o, w in zip(*cand["prof"].at(xs))])
        out["Il"] = Il
    else:
        out["Il"] = Iv
    eqv = sec.equivalent_all(xs, E * out["Iv"])
    eql = sec.equivalent_all(xs, E * out["Il"])
    out["EI_v_eq"], out["EI_v_shapes"] = max(eqv.values()), eqv
    out["EI_l_eq"], out["EI_l_shapes"] = max(eql.values()), eql
    out["GJ_eq"] = sec.equivalent_stiffness(xs, G * J, "uniform")
    out["EA_eq"] = sec.equivalent_stiffness(xs, E * A, "uniform")
    out["EI_v_min"], out["EI_l_min"] = float(E * out["Iv"].min()), float(E * out["Il"].min())
    out["GJ_min"], out["EA_min"] = float(G * J.min()), float(E * A.min())
    out["mass_per_mm"] = sec.mass(xs, A, 1.0) / cand["prof"].length
    i_min = int(np.argmin(out["Iv"]))
    od, w = cand["prof"].at(np.array([xs[i_min]]))
    out["od_at_min"], out["wall_at_min"] = float(od[0]), float(w[0])
    out["od_max"] = float(max(cand["prof"].od))
    return out


# ----------------------------------------------------------------------------------
# 2. geometry
# ----------------------------------------------------------------------------------
def geometry():
    g, _, gdoc = load_build_geometry(GEOM)
    fp = frame_points(g)
    p = fp.points
    axes = {
        "TT": (p["TT_HT"], p["TT_ST"]), "DT": (p["BB"], p["DT_HT"]), "ST": (p["BB"], p["ST_TOP"]),
        "HT": (p["HT_TOP"], p["HT_BOT"]), "CS": (p["BB_R"], p["RA_R"]), "SS": (p["SS_ST"], p["RA_R"]),
    }
    L = {k: float(np.linalg.norm(b - a)) for k, (a, b) in axes.items()}
    u = {k: (b - a) / np.linalg.norm(b - a) for k, (a, b) in axes.items()}

    def ang(a, b):
        return float(math.degrees(math.acos(abs(np.dot(u[a], u[b])))))
    angles = {"HT-TT": ang("HT", "TT"), "HT-DT": ang("HT", "DT"), "ST-TT": ang("ST", "TT"),
              "ST-DT": ang("ST", "DT"), "ST-SS": ang("ST", "SS"), "CS-SS": ang("CS", "SS"),
              "ST-CS (3D)": ang("ST", "CS")}
    ids = {"TT": ["GEO-G01-REACH", "GEO-G01-STACK", "GEO-G01-STA", "GEO-G01-ST-LENGTH", "GEO-G01-TT-HT-OFFSET", "GEO-G01-TT-ST-OFFSET"],
           "DT": ["GEO-G01-REACH", "GEO-G01-STACK", "GEO-G01-HTA", "GEO-G01-HT-LENGTH", "GEO-G01-DT-HT-OFFSET"],
           "ST": ["GEO-G01-ST-LENGTH", "GEO-G01-STA"], "HT": ["GEO-G01-HT-LENGTH", "GEO-G01-HTA"],
           "CS": ["GEO-G01-CS-LENGTH", "GEO-G01-BB-DROP", "GEO-G01-BB-WIDTH", "GEO-G01-REAR-OLD"],
           "SS": ["GEO-G01-ST-LENGTH", "GEO-G01-STA", "GEO-G01-CS-LENGTH", "GEO-G01-BB-DROP", "GEO-G01-REAR-OLD", "GEO-G01-SS-ST-OFFSET"]}
    return g, p, L, u, angles, ids


def clearances(g, p, u, tyre_w, clr):
    """In-plane and lateral clearance limits (mm). Tyre: torus of outer radius R at RA."""
    R = g["wheel_radius"]
    out = {}
    # seat tube vs rear tyre (in the frame plane): distance from rear axle to the ST axis
    ra = p["RA"]
    v = ra - p["BB"]
    d_st = float(np.linalg.norm(v - np.dot(v, u["ST"]) * u["ST"]))
    out["ST_max_OD_near_tyre"] = 2 * (d_st - R - clr)
    out["ST_axis_to_rear_axle"] = d_st
    # chainstay: straight stay BB_R -> RA_R; at distance R from the axle along the stay
    for side in ("CS", "SS"):
        a = p["BB_R"] if side == "CS" else p["SS_ST"]
        b = p["RA_R"]
        Ls = float(np.linalg.norm(b - a))
        s = 1 - R / Ls  # fraction from a at which the stay is R from the axle (straight stay, through axle)
        y = abs(float(a[1] + (b[1] - a[1]) * s))
        half = y - tyre_w / 2 - clr
        out[f"{side}_max_width_at_tyre_crown"] = 2 * half
        out[f"{side}_centre_offset_at_tyre_crown"] = y
    # seatstay spread needed at the seat-tube junction for a straight stay of width w
    return out


# ----------------------------------------------------------------------------------
# 3. loads
# ----------------------------------------------------------------------------------
CASE_IDS = {
    "DB-PEDAL": ["LC-TBIS-MTB-PEDAL-S2-F", "LC-TBIS-RACE-PEDAL-S1-N", "LC-ISO-RACE-PEDAL-CRANK", "LC-ISO-RACE-PEDAL-ANGLE",
                 "LC-ISO-RACE-PEDAL-Q", "LC-ISO-RACE-PEDAL-TILT", "LC-ISO-RACE-PEDAL-RC", "LC-ISO-RACE-PEDAL-TIE"],
    "DB-PEDAL-OVERLOAD": ["LC-EFBE-GRAVITY-PEDAL-MAX", "LC-EFBE-GRAVITY-PEDAL-MAX-CRANK", "LC-EFBE-GRAVITY-PEDAL-MAX-ANGLE",
                          "LC-ISO-RACE-PEDAL-CRANK", "LC-ISO-RACE-PEDAL-Q"],
    "DB-REAR-TRI": ["LC-TBIS-REAR-TRI-FAT-F", "LC-TBIS-REAR-TRI-FAT-N"],
    "DB-HFAT": ["LC-TBIS-MTB-HFAT-S2-FFWD", "LC-TBIS-RACE-HFAT-S2-F", "LC-TBIS-RACE-HFAT-S1-N"],
    "DB-VFAT": ["LC-TBIS-RACE-VFAT-S2-F", "LC-TBIS-RACE-VFAT-S1-N", "LC-ISO-RACE-VFAT-H3", "LC-ISO-RACE-VFAT-OFFSET"],
    "DB-FMASS": ["LC-ISO-RACE-FMASS-MASS", "LC-ISO-MTB-FMASS-DROP"],
    "DB-IMPACT-ENERGY": ["LC-TBIS-MTB-FMASS-S2-E"],
    "DB-FORK-REACTION": ["LC-TBIS-MTB-FORK-FAT-S2", "LC-TBIS-MTB-FORK-FAT-S2-N"],
    "R-SPRINT": ["LC-RIDE-SPRINT-PEDAL-F", "LC-RIDE-SPRINT-TORQUE", "LC-RIDE-SPRINT-TORQUE-SD", "GEO-G01-CRANK", "GEO-G01-CHAINRING"],
    "R-SADDLE": ["LC-RIDE-SEAT-SERVICE"],
    "R-BAR-CURB": ["LC-RIDE-BAR-CURB"],
    "R-FORK-CURB": ["LC-RIDE-FORK-CURB"],
    "R-FRONT-IMPACT": ["LC-RIDE-OFFROAD-FRONT", "GEO-G01-RIDER-POSTURES"],
    "R-REAR-IMPACT": ["LC-RIDE-OFFROAD-REAR", "GEO-G01-RIDER-POSTURES"],
    "R-BRAKE": ["LC-RIDE-BRAKE-DECEL-PITCHOVER", "GEO-G01-BAR-FRACTIONS", "GEO-G01-BIKE-MASS"],
}
CYCLES = {"DB-PEDAL": "LC-TBIS-RACE-PEDAL-S1-N", "DB-HFAT": "LC-TBIS-RACE-HFAT-S1-N", "DB-VFAT": "LC-TBIS-RACE-VFAT-S1-N",
          "DB-REAR-TRI": "LC-TBIS-REAR-TRI-FAT-N", "DB-FORK-REACTION": "LC-TBIS-MTB-FORK-FAT-S2-N"}


def kind(case):
    if case in CYCLES:
        return "fatigue"
    if case in ("DB-FMASS", "DB-IMPACT-ENERGY"):
        return "impact"
    return "static"


def short(cname):
    return cname.split(" (")[0]


def envelopes_from(out):
    env, rng = {}, {}
    for cname, groups in out["envelopes"].items():
        env[short(cname)] = {g: {"N_tension": e.n_tension, "N_compression": e.n_compression, "T": e.torque, "M": e.moment}
                             for g, e in groups.items()}
    for cname, groups in out["ranges"].items():
        rng[short(cname)] = {g: {"N_range": e.n_range, "T_range": e.t_range, "M_range": e.m_range} for g, e in groups.items()}
    return env, rng


def parse_appendix():
    """Tube envelopes as printed in loads-method.md Appendix A (for the consistency check)."""
    txt = LOADS_MD.read_text()
    app = txt.split("## Appendix A")[1]
    env = {}
    for block in re.split(r"\n\*\*", app)[1:]:
        title = block.split("**")[0]
        rows = re.findall(r"\| (HT|TT|DT|ST|SS|CS) \| ([\d.]+) \| ([\d.]+) \| ([\d.]+) \| ([\d.]+) \|", block)
        if "ranges" in title or not rows:
            continue
        env[short(title)] = {r[0]: [float(v) for v in r[1:5]] for r in rows}
    return env


def benchmark_geometry_file(targets, E, G, path):
    """Copy of the geometry with model_sections replaced by round steel sections having the
    benchmark's equivalent EI (OD = benchmark max OD; wall solved for I). Sensitivity only."""
    doc = load_yaml(GEOM)
    for t in TUBES:
        tg = targets[t]
        od = tg["od_max"]
        I_t = tg["EI_v_eq"] / E
        lo, hi = 0.05, od / 2 - 1e-6
        for _ in range(100):
            mid = (lo + hi) / 2
            if sec.round_tube(od, mid).Iy < I_t:
                lo = mid
            else:
                hi = mid
        doc["model_sections"][t] = {"od": {"value": od, "units": "mm"}, "wall": {"value": lo, "units": "mm"},
                                    "E": {"value": E, "units": "MPa"}, "G": {"value": G, "units": "MPa"},
                                    "status": "estimated", "confidence": "low", "source": f"{SCRIPT} (sensitivity rerun only)"}
    path.write_text(yaml.safe_dump(doc, sort_keys=False, allow_unicode=True))


# ----------------------------------------------------------------------------------
# 4. heat scenarios and strain limits
# ----------------------------------------------------------------------------------
SCENARIOS = {
    "SC-RT": dict(desc="Room temperature, dry, LB2 PC80 (test-lab condition; not a riding scenario)",
                  temp="MAT-WL-REF-TEMP", moist=None),
    "SC-DEFAULT": dict(desc="D-020 default: LB2, 80 °C post-cure, light opaque finish, NOMINAL moisture, riding design temperature 60 °C",
                       temp="MAT-HEAT-RIDE-DESIGN-TEMP-REC", moist="MAT-HEAT-RESIN-MOISTURE-NOMINAL"),
    "SC-CONS-60": dict(desc="D-020 conservative as worded in D-020 (design moisture, 40 °C ambient -> 60 °C riding): equals the library HWR records",
                       temp="MAT-HEAT-RIDE-DESIGN-TEMP-REC", moist="MAT-HEAT-RESIN-MOISTURE-DESIGN"),
    "SC-CONS-65": dict(desc="Brief R-007 conservative: design moisture, 65 °C (MAT-HEAT-RIDE-DESIGN-TEMP-CONSERVATIVE)",
                       temp="MAT-HEAT-RIDE-DESIGN-TEMP-CONSERVATIVE", moist="MAT-HEAT-RESIN-MOISTURE-DESIGN"),
    "SC-65-NOMINAL": dict(desc="Information only: nominal moisture at 65 °C",
                          temp="MAT-HEAT-RIDE-DESIGN-TEMP-CONSERVATIVE", moist="MAT-HEAT-RESIN-MOISTURE-NOMINAL"),
}


def ply_scenario(recs, sc, fab, case="low"):
    r = copy.deepcopy(recs)
    r["R007-DRY-MOISTURE"] = {"id": "R007-DRY-MOISTURE", "value": 0.0}
    s = SCENARIOS[sc]
    old = (pm.HWR_TEMP_ID, pm.HWR_MOISTURE_ID)
    pm.HWR_TEMP_ID, pm.HWR_MOISTURE_ID = s["temp"], s["moist"] or "R007-DRY-MOISTURE"
    try:
        ret = pm.kd.chamis_hygrothermal_retention(pm.val(r, "MAT-LB2-TG-ONSET-PC80"), pm.val(r, pm.HWR_MOISTURE_ID),
                                                  pm.val(r, pm.HWR_TEMP_ID), pm.val(r, "MAT-WL-REF-TEMP"))
        if ret <= 0:
            return {"matrix_retention": 0.0, "invalid": True}
        o = pm.ply_case(r, fab, "ST", case, "HWR")
    finally:
        pm.HWR_TEMP_ID, pm.HWR_MOISTURE_ID = old
    return o


def strain_limits(o, kdam, kfat, cap):
    if o.get("invalid"):
        return None
    lim = {
        "eps1_t_ult": min(cap, kdam * o["eps1t_ue"]),
        "eps1_c_ult": min(cap, kdam * o["eps1c_ue"]),
        "gamma12_ult": kdam * o["S12"] / o["G12"] * 1e6,
        "eps2_t_ult": kdam * o["Yt"] / o["E2"] * 1e6,
        "eps2_c_ult": kdam * o["Yc"] / o["E2"] * 1e6,
    }
    for k in list(lim):
        lim[k.replace("_ult", "_fat")] = kfat * lim[k]
    return lim


# ----------------------------------------------------------------------------------
# main
# ----------------------------------------------------------------------------------
def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    P = {p["id"]: p for p in PROPOSALS}
    E, G = P["REQ-G01-BASIS-STEEL-E"]["value"], P["REQ-G01-BASIS-STEEL-G"]["value"]
    rho = GRADE["MAT-STEEL-4130-DENSITY-LIT"]["value"]
    lib = LoadLibrary(LOADS)
    gdoc = load_yaml(GEOM)
    geo_ids = {v["id"] for v in list(gdoc["geometry"].values()) + list(gdoc["model_inputs"].values()) if isinstance(v, dict) and "id" in v}
    for case, ids in CASE_IDS.items():  # every cited ID must exist
        for i in ids:
            assert i in lib.records or i in geo_ids, (case, i)
    log = []

    # ---- stiffness targets
    cands = candidates()
    targets, chosen, cand_table = {}, {}, []
    for t in TUBES:
        best = None
        for c in cands[t]:
            st = section_targets(c, E, G)
            c["st"] = st
            cand_table.append((t, c["label"], st["EI_v_eq"], st["EI_l_eq"], st["GJ_eq"], st["EA_eq"], st["EI_v_min"]))
            if best is None or st["EI_v_eq"] > best["st"]["EI_v_eq"]:
                best = c
        chosen[t], targets[t] = best, best["st"]
    # CS lateral: D-014 also check other candidates' lateral EI
    cs_lat_max = max(c["st"]["EI_l_eq"] for c in cands["CS"])

    # ---- geometry
    g, p, L, u, angles, gids = geometry()
    tyre_hi = P["REQ-G01-TYRE-WIDTH"]["high"]
    tyre_nom = P["REQ-G01-TYRE-WIDTH"]["nominal"]
    clr = P["REQ-G01-CLEARANCE-TYRE"]["value"]
    clear_hi = clearances(g, p, u, tyre_hi, clr)
    clear_nom = clearances(g, p, u, tyre_nom, clr)
    edge = P["REQ-G01-JOINT-EDGE-ALLOWANCE"]["value"]
    # head tube: TT and DT footprints along the HT axis
    def foot(od, a):
        return od / math.sin(math.radians(a))
    ht_free = g["head_tube_length"] - 2 * edge
    foot_bench = foot(targets["TT"]["od_max"], angles["HT-TT"]) + foot(targets["DT"]["od_max"], angles["HT-DT"])

    # ---- loads: reproduce Appendix A, then rerun with benchmark-stiffness sections
    out_base = rb.run(BUILD, GEOM, LOADS)
    env_base, rng_base = envelopes_from(out_base)
    app = parse_appendix()
    repro = []
    for case, tubes in app.items():
        for t, vals in tubes.items():
            mine = [env_base[case][t][k] for k in ("N_tension", "N_compression", "T", "M")]
            for a, b in zip(vals, mine):
                repro.append(abs(a - round(b)))
    max_repro = max(repro)
    bgeom = OUT_DIR / "geometry-benchmark-sections.yaml"
    benchmark_geometry_file(targets, E, G, bgeom)
    out_bm = rb.run(BUILD, bgeom, LOADS)
    env_bm, rng_bm = envelopes_from(out_bm)
    env, rng, ratio = {}, {}, {}
    for case in env_base:
        env[case], ratio[case] = {}, {}
        for t in TUBES:
            a, b = env_base[case][t], env_bm[case][t]
            env[case][t] = {k: max(a[k], b[k]) for k in a}
            ratio[case][t] = {k: (b[k] / a[k] if a[k] > 1e-6 else (math.inf if b[k] > 1e-6 else 1.0)) for k in a}
    for case in rng_base:
        rng[case] = {t: {k: max(rng_base[case][t][k], rng_bm[case][t][k]) for k in rng_base[case][t]} for t in TUBES}
    big_changes = []
    for case in env:
        for t in TUBES:
            for k, r in ratio[case][t].items():
                base = env_base[case][t][k]
                bmax = max(env_base[c][t][k] for c in env_base if kind(c) == kind(case))
                if r > 1.10 and base > 0.05 * bmax:  # ignore tiny components
                    big_changes.append((case, t, k, env_base[case][t][k], env_bm[case][t][k], r))

    # ---- steel calibration: benchmark tubes under the (base) loads at FoS 1.0
    calib = []
    for t in TUBES:
        c = chosen[t]
        st = c["st"]
        i = int(np.argmin(st["Iv"]))
        A, I, J = st["A"][i], min(st["Iv"][i], st["Il"][i]), st["J"][i]
        od = st["od_at_min"]
        if c.get("shape") == "ellipse":
            cdist = od / 2
        else:
            cdist = od / 2
        fy = GRADE[c["grade"]]["value"]
        for case in env_base:
            e = env_base[case][t]
            sig_ = max(e["N_tension"], e["N_compression"]) / A + e["M"] * cdist / I
            tau = e["T"] * (od / 2) / J
            vm = math.sqrt(sig_ ** 2 + 3 * tau ** 2)
            calib.append((t, case, kind(case), vm, fy, vm / fy))

    # ---- scenarios and strain limits
    recs = pm.load_records()
    kdam, kfat, cap = P["REQ-G01-KDAM"]["value"], P["REQ-G01-KFAT"]["value"], P["REQ-G01-STRAIN-CAP"]["value"]
    plies, limits = {}, {}
    for sc in SCENARIOS:
        for fab in ("TW", "UD"):
            o = ply_scenario(recs, sc, fab)
            plies[(sc, fab)] = o
            limits[(sc, fab)] = strain_limits(o, kdam, kfat, cap)
    # consistency: SC-CONS-60 must reproduce the library HWR records; SC-RT vs RTD (PC60) records
    ply_doc = load_yaml(ROOT / "library/materials/ply-estimates-wet-layup.yaml")
    plyrec = {r["id"]: r for r in ply_doc["results"]}
    hwr_check, rtd_diff = [], []
    for fab in ("TW", "UD"):
        for key, pid in (("eps1c_ue", "EPS1C"), ("eps1t_ue", "EPS1T"), ("S12", "S12"), ("G12", "G12")):
            lib_v = plyrec[f"MAT-PLY-{fab}-ST-HWR-{pid}"]["low"]
            lib_b = plyrec[f"MAT-PLY-{fab}-ST-HWR-{pid}"].get("by_case", {}).get("low_property_case", lib_v)
            hwr_check.append((fab, pid, plies[("SC-CONS-60", fab)][key], lib_b))
            rt = plyrec[f"MAT-PLY-{fab}-ST-RTD-{pid}"]
            rt_low = rt.get("by_case", {}).get("low_property_case", rt["low"])
            rtd_diff.append((fab, pid, plies[("SC-RT", fab)][key], rt_low))

    # ---- feasibility indicator: stiffness multiple of the benchmark (same OD) needed to meet
    # the TW compression limit under FoS x load (axial + bending only)
    feas = {}
    FOS = {"static": P["REQ-G01-FOS-STATIC"]["value"], "impact": P["REQ-G01-FOS-IMPACT-SCREEN"]["value"],
           "fatigue": P["REQ-G01-FOS-FATIGUE"]["value"]}
    for sc in SCENARIOS:
        lim = limits[(sc, "TW")]
        for t in TUBES:
            st = targets[t]
            c = st["od_max"] / 2
            worst = (0.0, None)
            for case in env:
                k = kind(case)
                e = env[case][t]
                strain = FOS[k] * (max(e["N_tension"], e["N_compression"]) / st["EA_eq"] + e["M"] * c / min(st["EI_v_eq"], st["EI_l_eq"])) * 1e6
                if lim is None:
                    s = math.inf
                else:
                    allow = lim["eps1_c_fat"] if k == "fatigue" else lim["eps1_c_ult"]
                    s = strain / allow
                if s > worst[0]:
                    worst = (s, case)
            feas[(sc, t)] = worst

    # ---- minimum wall from commercial carbon tubes
    ct = load_yaml(CARBON)["tubes"]
    main_walls = [(x["wall_mm"], x["id"]) for x in ct if x["segment"] in ("Down/Top Tube", "Down Tube", "Top Tube", "Seat Tube")]
    stay_walls = [(x["wall_mm"], x["id"]) for x in ct if x["segment"] in ("Chainstay", "Seatstay")]
    wmin_main, wmin_stay = min(main_walls), min(stay_walls)

    # ------------------------------------------------------------------ write YAML
    R = []
    R += PROPOSALS
    for sc, s in SCENARIOS.items():
        for fab in ("TW", "UD"):
            lim = limits[(sc, fab)]
            o = plies[(sc, fab)]
            base = dict(units="µε", status="estimated", confidence="low",
                        source=f"calc: {SCRIPT} strain_limits(); ply properties calcs/materials/ply_model.py ply_case('{fab}','ST','low','HWR') with temperature {s['temp']} and moisture {s['moist'] or 'dry (0 %)'}, LB2 PC80; factors REQ-G01-KDAM, REQ-G01-KFAT, cap REQ-G01-STRAIN-CAP")
            if lim is None:
                R.append(rec(f"REQ-G01-STRAIN-{sc}-{fab}", f"design strain limits, {fab} ply, scenario {sc}", "µε", "estimated", "low",
                             base["source"], value=None,
                             notes=f"NO ALLOWABLE: scenario temperature is at or above the estimated wet Tg (matrix retention {o['matrix_retention']}); the model gives zero matrix properties. Design cannot be shown safe in this scenario with LB2 PC80. ESCALATED. {s['desc']}"))
                continue
            R.append(rec(f"REQ-G01-STRAIN-{sc}-{fab}", f"design strain limits (ply axes), {fab} ply, scenario {sc}", "µε", "estimated", "low",
                         base["source"], value={k: sig(v, 3) for k, v in lim.items()},
                         notes=(f"{s['desc']}. Matrix retention {sig(o['matrix_retention'], 3)}. '_ult' applies to strains at FoS x static/impact design load; "
                                "'_fat' to strains at the peak of each fatigue cycle. eps1 = fibre direction (for twill, eps2 is also a fibre direction: use eps1 limits for both). "
                                "gamma12 = in-plane ply shear strain. eps2 limits apply to UD only. PROPOSAL (D-003) for owner approval.")))
    for t in TUBES:
        c, st = chosen[t], targets[t]
        src = f"calc: {SCRIPT} section_targets() with calcs/sections/tube.py; benchmark {', '.join(c['ids'])}; moduli REQ-G01-BASIS-STEEL-E/-G"
        method = ("Compliance-equivalent uniform stiffness over the benchmark's full butt/taper profile: EI = max over moment shapes "
                  "{uniform, linear from either end, antisymmetric} (D-014: the shape that weights the thick butts most); GJ and EA use uniform "
                  "torque/axial force. The carbon tube must meet this as its length-equivalent stiffness AND have no section below REQ-..-FLOOR.")
        lateral = st["EI_l_eq"] if t != "CS" else max(st["EI_l_eq"], cs_lat_max)
        R.append(rec(f"REQ-G01-{t}-EI", f"{t} bending stiffness target (in-plane = frame X-Z plane; lateral = out of plane)", "N·mm²", "estimated", "medium", src,
                     value={"in_plane": sig(st["EI_v_eq"]), "lateral": sig(lateral)},
                     notes=f"Benchmark: {c['label']} ({c['basis']}). {method} Shape results in-plane: { {k: sig(v) for k, v in st['EI_v_shapes'].items()} }."))
        R.append(rec(f"REQ-G01-{t}-GJ", f"{t} torsional stiffness target", "N·mm²", "estimated", "medium", src, value=sig(st["GJ_eq"]),
                     notes=f"Benchmark: {c['label']}. Uniform-torque equivalent."))
        R.append(rec(f"REQ-G01-{t}-EA", f"{t} axial stiffness target", "N", "estimated", "medium", src, value=sig(st["EA_eq"]),
                     notes=f"Benchmark: {c['label']}. Uniform-force equivalent."))
        R.append(rec(f"REQ-G01-{t}-STIFFNESS-FLOOR", f"{t} minimum section stiffness anywhere along the tube (benchmark thinnest section)", "N·mm² (EI, GJ); N (EA)",
                     "estimated", "medium", src,
                     value={"EI_in_plane": sig(st["EI_v_min"]), "EI_lateral": sig(st["EI_l_min"]), "GJ": sig(st["GJ_min"]), "EA": sig(st["EA_min"])},
                     notes=f"Benchmark thinnest section at OD {sig(st['od_at_min'], 3)} mm, wall {st['wall_at_min']} mm."))
        R.append(rec(f"REQ-G01-{t}-MASS-REF", f"{t} steel benchmark mass over this build's centre-to-centre length (soft target, priority 3)", "g",
                     "estimated", "low", src + "; density MAT-STEEL-4130-DENSITY-LIT; length REQ-G01-" + t + "-LENGTH",
                     value=sig(st["mass_per_mm"] * rho * L[t] * (2 if t in ("CS", "SS") else 1), 3),
                     notes=("Pair of stays. " if t in ("CS", "SS") else "") + "Mean benchmark mass per mm x c-c length. Weight ranks last (CLAUDE.md); this is NOT a limit and must never be used to relax a strength, stability or wall requirement."))
        R.append(rec(f"REQ-G01-{t}-LENGTH", f"{t} centre-to-centre length in the working geometry", "mm", "estimated", "medium",
                     f"calc: {SCRIPT} geometry() using calcs/frame/geometry.py frame_points; inputs {', '.join(gids[t])}",
                     value=sig(L[t], 4), notes="Node-to-node; free (exposed) length = this minus lug lengths (G3). Junction offsets are 0 in the working geometry."))
        # loads
        for case in env:
            e = env[case][t]
            k = kind(case)
            v = {kk: sig(vv, 3) for kk, vv in e.items()}
            notes = (f"{k} case. Envelope of 13 stiffness variants (Appendix A, loads-method.md) and of a rerun with benchmark-stiffness sections "
                     f"({OUT_DIR.relative_to(ROOT)}/geometry-benchmark-sections.yaml); the larger is kept (D-014). Rerun/AppA ratios: "
                     f"{ {kk: (sig(rr, 3) if math.isfinite(rr) else 'new') for kk, rr in ratio[case][t].items()} }. "
                     "Components may come from different sub-cases; combining them is conservative. M = resultant bending moment at a tube end.")
            if k == "fatigue":
                v.update({kk: sig(vv, 3) for kk, vv in rng[case][t].items()})
                v["cycles"] = int(lib.value(CYCLES[case]))
                notes += f" Ranges include the unloaded state. Cycles = {CYCLES[case]} (accelerated-test count, not service life: REQ-G01-KFAT)."
            R.append(rec(f"REQ-G01-{t}-LOAD-{case}", f"{t} design loads, loads-method case {case}", "N (axial), N·mm (T, M)", "estimated", "low",
                         f"calc: calcs/frame/run_build.py via {SCRIPT}; load records {', '.join(CASE_IDS[case])}", value=v, notes=notes))
        # governing summary
        gov = {}
        for k in ("static", "impact", "fatigue"):
            cases_k = [c_ for c_ in env if kind(c_) == k]
            gov[k] = {comp: [sig(max(env[c_][t][comp] for c_ in cases_k), 3),
                             max(cases_k, key=lambda c_: env[c_][t][comp])] for comp in ("N_tension", "N_compression", "T", "M")}
        R.append(rec(f"REQ-G01-{t}-LOAD-GOVERNING", f"{t} governing design loads by kind [value, case]", "N (axial), N·mm (T, M)", "estimated", "low",
                     f"calc: {SCRIPT} from REQ-G01-{t}-LOAD-*", value=gov,
                     notes="Apply REQ-G01-FOS-STATIC to static, REQ-G01-FOS-IMPACT-SCREEN to impact, REQ-G01-FOS-FATIGUE to fatigue. Sensitivity case: x1.3 on all (README s.3c), report only."))
        # strength requirement statement
        R.append(rec(f"REQ-G01-{t}-STRENGTH", f"{t} strength requirement", "-", "assumed", "medium",
                     "D-003 (strain limit primary, Tsai-Wu secondary); REQ-G01-FOS-*; REQ-G01-STRAIN-*",
                     value=(f"For every case in REQ-G01-{t}-LOAD-* and every scenario SC-DEFAULT and the conservative scenario chosen by the owner: "
                            "ply strains (all plies, critical points around the circumference, butt and centre sections) at FoS x load <= REQ-G01-STRAIN-<scenario>-<TW|UD> "
                            "(_ult for static/impact, _fat for fatigue peaks); Tsai-Wu failure index at FoS x load <= 1 with the scenario's low-case strengths "
                            "(secondary). Report also SC-RT and the x1.3 sensitivity case."),
                     notes="Low-case stiffness of the scenario must be used for strain (lower modulus -> higher strain)."))
        R.append(rec(f"REQ-G01-{t}-BUCKLING", f"{t} local/shell buckling requirement", "-", "assumed", "medium",
                     "REQ-G01-FOS-BUCKLING, REQ-G01-BUCKLING-KNOCKDOWN, skill composite-tube-analysis s.6",
                     value=("Interaction sum N/Ncr + M/Mcr + (T/Tcr)^2 <= 1 at FoS_buckling x load for every static and fatigue-peak case "
                            "(FoS_impact for impact screening), with knocked-down classical critical loads from the scenario's low-case laminate stiffness; "
                            "Brazier ovalisation moment >= FoS x M with the same knockdown."),
                     notes="Interaction form is a conservative linear/quadratic rule (assumed); the tube analyst may use a published interaction with citation."))
        R.append(rec(f"REQ-G01-{t}-WALL", f"{t} minimum wall and impact/outer-ply rules", "mm / plies", "literature", "low",
                     f"library/benchmarks/carbon-tubes.yaml thinnest commercial carbon bicycle tube of the same class ({(wmin_stay if t in ('CS', 'SS') else wmin_main)[1]}); composites practice (10 % rule)",
                     value={"min_cured_wall_mm": (wmin_stay if t in ("CS", "SS") else wmin_main)[0],
                            "outer_ply": "one twill (0/90)f or (±45)f fabric ply outermost over the whole length",
                            "inner_ply": "one fabric ply innermost (mandrel side)",
                            "min_fraction_each_direction": "at least 10 % of plies (by thickness) in each of 0, +45, -45 and 90 directions; a (0/90)f twill ply counts half to 0 and half to 90, a (±45)f ply half to each of ±45",
                            "hoop_content": "hoop (90 or fabric weft) fibres >= 10 % of thickness everywhere (ovalisation, clamp and crush resistance)",
                            "R_over_t": ">= 10 for thin-wall CLT, else thick-tube correction (skill composite-tube-analysis s.2)"},
                     notes=("Wall minimum is the thinnest commercial (prepreg) tube of the class; our wet-layup plies carry less fibre per mm, so this is a floor, not a target. "
                            + ("Rock-strike exposure (underside of DT, CS): add at least one extra fabric ply locally or a sacrificial guard; impact knockdown REQ-G01-KDAM applies regardless. " if t in ("DT", "CS") else "")
                            + ("Seat-clamp zone (top of ST): local reinforcement so the clamp cannot crush the tube; clamp torque and crush check at G2/G3; never clamp the frame in a workstand on any tube (operating rule). " if t == "ST" else "")
                            + ("Bearing seats: the HT bore must stay round under headset preload and fork loads; bearing cups/inserts are a G3 interface. " if t == "HT" else ""))))
    # geometry requirements
    R.append(rec("REQ-G01-GEO-ANGLES", "angles between tube axes (working geometry)", "deg", "estimated", "medium",
                 f"calc: {SCRIPT} geometry(); inputs GEO-G01-*", value={k: sig(v, 4) for k, v in angles.items()},
                 notes="Acute angle between centrelines. Coping and lug design (G3) use these."))
    R.append(rec("REQ-G01-GEO-HT-FOOTPRINT", "head tube: TT + DT footprints along the HT axis must fit the HT length minus two edge allowances", "mm",
                 "estimated", "low", f"calc: {SCRIPT}; GEO-G01-HT-LENGTH, REQ-G01-GEO-ANGLES, REQ-G01-JOINT-EDGE-ALLOWANCE",
                 value={"available": sig(ht_free, 4), "benchmark_TT_plus_DT_footprint": sig(foot_bench, 4),
                        "rule": "OD_TT/sin(HT-TT) + OD_DT/sin(HT-DT) <= available"},
                 notes="Junction offsets in the working geometry are 0 (centrelines meet at the HT ends); real positions follow from the lug design."))
    R.append(rec("REQ-G01-GEO-HT-BORE", "head tube bore", "mm", "assumed", "low", "D-015; REQ-G01-HEADSET-BORES",
                 value="HT bearing seats per the chosen headset standard for a straight 1-1/8 in steerer; HT OD >= bore + 2 x min wall (REQ-G01-HT-WALL)",
                 notes="Q-16."))
    R.append(rec("REQ-G01-GEO-ST-BORE", "seat tube bore at the top", "mm", "assumed", "low", "REQ-G01-SEATPOST-DIA",
                 value="ST bore = seatpost diameter (+ fit clearance per post maker) for at least the seatpost minimum insertion length plus the clamp zone",
                 notes="Q-15. Seat clamp OD must match the ST top OD."))
    R.append(rec("REQ-G01-GEO-CLEARANCE", "tube size limits from tyre clearance", "mm", "estimated", "low",
                 f"calc: {SCRIPT} clearances(); GEO-G01-WHEEL-R, GEO-G01-REAR-OLD, GEO-G01-BB-WIDTH, REQ-G01-TYRE-WIDTH (high and nominal), REQ-G01-CLEARANCE-TYRE",
                 value={"tyre_high": {k: sig(v, 3) for k, v in clear_hi.items()}, "tyre_nominal": {k: sig(v, 3) for k, v in clear_nom.items()}},
                 notes=("Straight stays assumed. *_max_width_at_tyre_crown = allowed stay width (lateral) where the stay passes the tyre's outer radius; "
                        "a negative value means straight stays meeting at the ST centreline (as modelled) cannot clear the tyre: stays must be bent "
                        "or attach to the sides of the ST with a spread. Chainring/chainstay clearance (drive side) and fork-crown/DT clearance are NOT computed (drivetrain not specified, D-010) - G2 check.")))
    R.append(rec("REQ-G01-GEO-BB", "BB shell interface (T47, purchased steel shell, D-010)", "mm", "assumed", "low",
                 "D-010; GEO-G01-BB-WIDTH (assumed 68)",
                 value="DT, ST and both CS must fit on the shell length GEO-G01-BB-WIDTH with lug edge allowances; DT OD at the BB <= shell length minus 2 x REQ-G01-JOINT-EDGE-ALLOWANCE; shell OD from the purchased part drawing (joints specialist, G3)",
                 notes="Owner to supply shell part number/drawing (Q-17)."))
    # interfaces
    R.append(rec("REQ-G01-INTERFACE-JOINTS", "loads handed to the joints specialist", "N, N·mm", "estimated", "low",
                 f"REQ-G01-<tube>-LOAD-* (member-end values)", value="Every tube-end load in REQ-G01-<tube>-LOAD-* is a joint load for the lug at that end (moments are member-end values). Joints presumed weakest (CLAUDE.md): lugs designed for the loads AND for the actual (not benchmark) tube stiffness (D-014 caveat). BB shell: sum of DT, ST, CS end loads plus bearing loads; HT: TT, DT end loads plus headset/fork loads (G3). The 10 mm permanent-set criterion of the EFBe overload (G1 item 7) applies to the frame incl. joints.",
                 notes="No joint allowables are set here."))

    header = {
        "title": "Per-tube requirements, gravel-01",
        "run": "R-007", "gate": "G1", "author_role": "chief-engineer",
        "generated_by": SCRIPT,
        "how_to_regenerate": f"python3 {SCRIPT}  (from the repository root)",
        "status": "PROPOSED for G1. FoS, strain-limit factors and scenario choice need owner approval; values marked assumed need human expert review.",
        "units": "N, mm, MPa, N·mm, g, °C; EI, GJ in N·mm²; EA in N; strain in µε",
        "axes": "Tube x axial; 'in_plane' bending = frame X-Z plane, 'lateral' = frame X-Y plane (docs/glossary.md). Ply axes 1/2/3.",
        "scenarios": {k: v["desc"] for k, v in SCENARIOS.items()},
    }
    OUT_YAML.write_text(yaml.safe_dump({**header, "records": R}, sort_keys=False, allow_unicode=True, width=140))

    # ------------------------------------------------------------------ logs
    def w(name, lines):
        (OUT_DIR / name).write_text("\n".join(lines) + "\n")
    w("candidates.txt", ["tube | candidate | EI_inplane_eq | EI_lateral_eq | GJ_eq | EA_eq | EI_min"] +
      [f"{t} | {lab} | {a:.4g} | {b:.4g} | {c_:.4g} | {d:.4g} | {e:.4g}" for t, lab, a, b, c_, d, e in cand_table])
    w("loads_reproduction.txt", [f"max |AppendixA - rerun| over all printed envelope cells: {max_repro} (N or N·mm, after rounding)",
                                 "Benchmark-section rerun: components that rose > 10 % (and are > 5 % of that tube's max of the same kind):"] +
      [f"{c_} {t} {k}: AppA {a:.0f} -> {b:.0f} (x{r:.2f})" for c_, t, k, a, b, r in big_changes])
    w("steel_calibration.txt", ["Steel benchmark tube (thinnest section) von Mises stress under base loads, FoS 1.0", "tube | case | kind | sigma_vm MPa | yield MPa | ratio"] +
      [f"{t} | {c_} | {k} | {v:.0f} | {fy} | {r:.2f}" for t, c_, k, v, fy, r in calib])
    w("scenario_plies.txt", [f"{sc} {fab}: " + (json.dumps({k: sig(v, 4) for k, v in plies[(sc, fab)].items() if isinstance(v, float)})) for sc in SCENARIOS for fab in ("TW", "UD")] +
      ["", "HWR library check (computed SC-CONS-60 vs library HWR low case):"] + [f"{a} {b}: {c_:.4g} vs {d}" for a, b, c_, d in hwr_check] +
      ["", "SC-RT (PC80) vs library RTD (PC60) low case:"] + [f"{a} {b}: {c_:.4g} vs {d} ({(c_ / d - 1) * 100:+.1f} %)" for a, b, c_, d in rtd_diff])
    w("feasibility.txt", ["Multiple of the benchmark stiffness (same OD) needed to keep TW fibre compression strain within the scenario limit (axial + bending; torsion excluded)",
                          "scenario | tube | multiple | governing case"] +
      [f"{sc} | {t} | {('inf' if not math.isfinite(v[0]) else f'{v[0]:.2f}')} | {v[1]}" for (sc, t), v in feas.items()])

    # ------------------------------------------------------------------ markdown generated block
    md = []
    md.append("### G1. Stiffness targets (steel benchmark, D-008/D-014/D-016)\n")
    md.append("| Tube | Benchmark chosen | EI in-plane (N·mm²) | EI lateral (N·mm²) | GJ (N·mm²) | EA (N) | Section floor EI (N·mm²) | IDs |")
    md.append("|---|---|---|---|---|---|---|---|")
    for t in TUBES:
        st, c = targets[t], chosen[t]
        lat = st["EI_l_eq"] if t != "CS" else max(st["EI_l_eq"], cs_lat_max)
        md.append(f"| {t} | {c['label']} | {sig(st['EI_v_eq'], 3):.3g} | {sig(lat, 3):.3g} | {sig(st['GJ_eq'], 3):.3g} | {sig(st['EA_eq'], 3):.3g} | {sig(st['EI_v_min'], 3):.3g} | REQ-G01-{t}-EI/-GJ/-EA/-STIFFNESS-FLOOR |")
    md.append("\nAll candidates considered (from `runs/R-007/scripts/output/candidates.txt`):\n")
    md.append("| Tube | Candidate | EI in-plane eq | EI lateral eq | GJ eq | EA eq |")
    md.append("|---|---|---|---|---|---|")
    for t, lab, a, b, c_, d, e in cand_table:
        md.append(f"| {t} | {lab} | {a:.3g} | {b:.3g} | {c_:.3g} | {d:.3g} |")
    md.append("\n### G2. Governing design loads per tube (before factors of safety)\n")
    md.append("| Tube | Kind | N tension (N) | N compression (N) | T (N·mm) | M (N·mm) |")
    md.append("|---|---|---|---|---|---|")
    for t in TUBES:
        for k in ("static", "impact", "fatigue"):
            cs_ = [c_ for c_ in env if kind(c_) == k]
            cells = []
            for comp in ("N_tension", "N_compression", "T", "M"):
                v = max(env[c_][t][comp] for c_ in cs_)
                gc = max(cs_, key=lambda c_: env[c_][t][comp])
                cells.append(f"{sig(v, 3):.3g} ({gc})" if v > 0 else "0")
            md.append(f"| {t} | {k} | " + " | ".join(cells) + " |")
    md.append("\nFatigue ranges and cycles (record `REQ-G01-<tube>-LOAD-<case>`):\n")
    md.append("| Tube | Case | N range (N) | T range (N·mm) | M range (N·mm) | Cycles (ID) |")
    md.append("|---|---|---|---|---|---|")
    for t in TUBES:
        for case in rng:
            r_ = rng[case][t]
            md.append(f"| {t} | {case} | {sig(r_['N_range'], 3):.3g} | {sig(r_['T_range'], 3):.3g} | {sig(r_['M_range'], 3):.3g} | {int(lib.value(CYCLES[case]))} ({CYCLES[case]}) |")
    md.append("\n### G3. Design strain limits by heat scenario (ply axes, µε)\n")
    md.append("| Scenario | Ply | Matrix retention | ε1 tension ult | ε1 compression ult | γ12 ult | ε1 tension fatigue | ε1 compression fatigue | γ12 fatigue |")
    md.append("|---|---|---|---|---|---|---|---|---|")
    for sc in SCENARIOS:
        for fab in ("TW", "UD"):
            lim, o = limits[(sc, fab)], plies[(sc, fab)]
            if lim is None:
                md.append(f"| {sc} | {fab} | {sig(o['matrix_retention'], 3)} | NONE | NONE | NONE | NONE | NONE | NONE |")
            else:
                md.append(f"| {sc} | {fab} | {sig(o['matrix_retention'], 3)} | {sig(lim['eps1_t_ult'], 3):.3g} | {sig(lim['eps1_c_ult'], 3):.3g} | {sig(lim['gamma12_ult'], 3):.3g} | "
                          f"{sig(lim['eps1_t_fat'], 3):.3g} | {sig(lim['eps1_c_fat'], 3):.3g} | {sig(lim['gamma12_fat'], 3):.3g} |")
    md.append("\n### G4. Feasibility indicator (information, not a requirement)\n")
    md.append("Multiple of the steel benchmark's stiffness, at the same OD, that a carbon tube would need for its twill fibre-compression strain to stay within the scenario limit under FoS x load (axial + bending). Values well above 1 mean strength, not stiffness, sizes the tube.\n")
    md.append("| Tube | " + " | ".join(SCENARIOS) + " |")
    md.append("|---|" + "---|" * len(SCENARIOS))
    for t in TUBES:
        cells = []
        for sc in SCENARIOS:
            v, c_ = feas[(sc, t)]
            cells.append("no allowable" if not math.isfinite(v) else f"{v:.2g} ({c_})")
        md.append(f"| {t} | " + " | ".join(cells) + " |")
    md.append("\n### G5. Steel benchmark calibration (information)\n")
    md.append("Highest von Mises stress / yield in the chosen steel benchmark tube (thinnest section) under the base loads at FoS 1.0, per kind of case:\n")
    md.append("| Tube | static | impact screening | fatigue peak |")
    md.append("|---|---|---|---|")
    for t in TUBES:
        cells = []
        for k in ("static", "impact", "fatigue"):
            rows = [x for x in calib if x[0] == t and x[2] == k]
            m = max(rows, key=lambda x: x[5])
            cells.append(f"{m[5]:.2f} ({m[1]})")
        md.append(f"| {t} | " + " | ".join(cells) + " |")
    md.append("\n### G6. Geometry\n")
    md.append("| Tube | c-c length (mm) | Benchmark max OD (mm) | Min cured wall (mm) |")
    md.append("|---|---|---|---|")
    for t in TUBES:
        md.append(f"| {t} | {sig(L[t], 4)} | {targets[t]['od_max']} | {(wmin_stay if t in ('CS', 'SS') else wmin_main)[0]} |")
    md.append("\nAngles between tube axes (deg): " + ", ".join(f"{k} {sig(v, 3)}" for k, v in angles.items()) + ".\n")
    md.append(f"Head tube: TT+DT footprint of the benchmark ODs along the HT = {sig(foot_bench, 3)} mm; available after two edge allowances = {sig(ht_free, 3)} mm (REQ-G01-GEO-HT-FOOTPRINT).\n")
    md.append("Tyre clearance (REQ-G01-GEO-CLEARANCE), straight stays:\n")
    md.append("| Quantity | tyre high | tyre nominal |")
    md.append("|---|---|---|")
    for k in clear_hi:
        md.append(f"| {k} | {sig(clear_hi[k], 3)} | {sig(clear_nom[k], 3)} |")
    md.append(f"\nLoad reproduction check: largest difference between Appendix A and this rerun = {max_repro} (rounded units). Benchmark-section rerun: {len(big_changes)} load components rose more than 10 % (listed in `output/loads_reproduction.txt`); the larger value is used.\n")
    if big_changes:
        md.append("| Case | Tube | Component | Appendix A | Benchmark-section rerun | Ratio |")
        md.append("|---|---|---|---|---|---|")
        for c_, t, k, a, b, r in sorted(big_changes, key=lambda x: -x[5])[:25]:
            md.append(f"| {c_} | {t} | {k} | {a:.0f} | {b:.0f} | {r:.2f} |")
        if len(big_changes) > 25:
            md.append(f"\n({len(big_changes) - 25} more in the output file.)")
    block = "\n".join(md)
    text = OUT_MD.read_text() if OUT_MD.exists() else "<!-- BEGIN GENERATED -->\n<!-- END GENERATED -->\n"
    text = re.sub(r"<!-- BEGIN GENERATED -->.*<!-- END GENERATED -->",
                  lambda m_: "<!-- BEGIN GENERATED -->\n" + block + "\n<!-- END GENERATED -->", text, flags=re.S)
    OUT_MD.write_text(text)
    print("ok", len(R), "records; repro", max_repro, "; big changes", len(big_changes))


if __name__ == "__main__":
    main()
