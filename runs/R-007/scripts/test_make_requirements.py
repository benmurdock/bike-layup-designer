"""Checks on the R-007 outputs. Run: python3 -m pytest runs/R-007/scripts -q (from repo root)."""
import importlib.util
import math
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "calcs"))
spec = importlib.util.spec_from_file_location("mr", Path(__file__).with_name("make_requirements.py"))
mr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mr)

DOC = yaml.safe_load(mr.OUT_YAML.read_text())
RECS = {r["id"]: r for r in DOC["records"]}
FIELDS = ("id", "quantity", "units", "status", "confidence", "source", "notes")


def test_record_shape():
    assert len(RECS) == len(DOC["records"])  # unique IDs
    for r in DOC["records"]:
        for f in FIELDS:
            assert f in r, (r["id"], f)
        assert r["id"].startswith("REQ-G01-")
        assert r["status"] in ("datasheet", "literature", "estimated", "measured", "assumed")
        assert r["confidence"] in ("high", "medium", "low")
        assert ("value" in r) or ("nominal" in r)


def test_every_tube_has_full_set():
    for t in mr.TUBES:
        for s in ("EI", "GJ", "EA", "STIFFNESS-FLOOR", "LENGTH", "MASS-REF", "LOAD-GOVERNING", "STRENGTH", "BUCKLING", "WALL"):
            assert f"REQ-G01-{t}-{s}" in RECS
        for case in mr.CASE_IDS:
            assert f"REQ-G01-{t}-LOAD-{case}" in RECS


def test_targets_not_below_centre_section():
    # equivalent stiffness must sit at or above the thinnest section (D-014 direction)
    for t in mr.TUBES:
        ei = RECS[f"REQ-G01-{t}-EI"]["value"]["in_plane"]
        floor = RECS[f"REQ-G01-{t}-STIFFNESS-FLOOR"]["value"]["EI_in_plane"]
        assert ei >= floor * 0.999


def test_dt_hand_check_centre_section():
    # DT floor = E * pi/64 * (42^4 - 41^4) for the 42 x 0.5 centre (BM-COL-TZ420D670C157)
    E = mr.PROPOSALS[0]["value"]
    hand = E * math.pi / 64 * (42 ** 4 - 41 ** 4)
    assert RECS["REQ-G01-DT-STIFFNESS-FLOOR"]["value"]["EI_in_plane"] == pytest.approx(hand, rel=1e-3)


def test_strain_limit_formula_default_tw():
    lim = RECS["REQ-G01-STRAIN-SC-DEFAULT-TW"]["value"]
    assert lim["eps1_c_fat"] == pytest.approx(0.5 * lim["eps1_c_ult"], rel=0.01)
    assert lim["eps1_t_ult"] <= 3000


def test_cons60_matches_library_hwr():
    recs = mr.pm.load_records()
    o = mr.ply_scenario(recs, "SC-CONS-60", "TW")
    ply = {r["id"]: r for r in yaml.safe_load((ROOT / "library/materials/ply-estimates-wet-layup.yaml").read_text())["results"]}
    assert o["eps1c_ue"] == pytest.approx(ply["MAT-PLY-TW-ST-HWR-EPS1C"]["low"], rel=0.01)


def test_cons65_has_no_allowable():
    assert RECS["REQ-G01-STRAIN-SC-CONS-65-TW"]["value"] is None


def test_loads_not_below_appendix():
    app = mr.parse_appendix()
    keys = ("N_tension", "N_compression", "T", "M")
    for case, tubes in app.items():
        for t, vals in tubes.items():
            v = RECS[f"REQ-G01-{t}-LOAD-{case}"]["value"]
            for k, a in zip(keys, vals):
                assert v[k] >= a * 0.995 - 1, (case, t, k)


def test_angles_hand_check():
    # HT-TT angle: TT runs from HT top to ST top; check against direct vector maths
    g, p, L, u, ang, _ = mr.geometry()
    v = p["TT_ST"] - p["TT_HT"]
    a = p["HT_BOT"] - p["HT_TOP"]
    d = math.degrees(math.acos(abs(v @ a) / (math.hypot(*v) * math.hypot(*a))))
    assert ang["HT-TT"] == pytest.approx(d)
    assert L["ST"] == pytest.approx(g["seat_tube_length"])
    assert L["HT"] == pytest.approx(g["head_tube_length"])
