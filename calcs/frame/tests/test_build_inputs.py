"""Checks on build and library input files (reads files; contains no build numbers)."""
import glob
import os

import pytest
import yaml

from frame.geometry import geometry_checks, load_build_geometry
from frame.loadlib import LoadLibrary, MissingValue

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
LIB = os.path.join(ROOT, "library", "standards", "load-cases.yaml")
GEOS = sorted(glob.glob(os.path.join(ROOT, "builds", "*", "requirements", "placeholder-geometry.yaml")))
REQUIRED = ("id", "units", "status", "confidence", "source")


def test_every_library_record_has_provenance():
    lib = LoadLibrary(LIB)
    for rid, rec in lib.records.items():
        for k in REQUIRED:
            assert k in rec, f"{rid} lacks {k}"
        if rec["status"] == "missing":
            assert rec.get("value") is None
        else:
            assert any(rec.get(k) is not None for k in ("value", "low", "nominal", "high")), rid
        assert rec["status"] in ("datasheet", "literature", "estimated", "measured", "assumed", "missing")


def test_missing_values_raise():
    lib = LoadLibrary(LIB)
    missing = [r for r, rec in lib.records.items() if rec["status"] == "missing"]
    assert missing
    with pytest.raises(MissingValue):
        lib.value(missing[0])


@pytest.mark.parametrize("path", GEOS)
def test_build_geometry_matches_reference_frame(path):
    """With the reference frame's own fork, the model must reproduce the published
    trail, wheelbase, effective top tube and BB height of that frame."""
    geo, _, doc = load_build_geometry(path)
    ref = {k: v["value"] for k, v in doc.get("reference_checks", {}).items()}
    if not ref:
        pytest.skip("no reference checks")
    g = dict(geo)
    g.pop("fork_axle_to_crown", None)  # use front_center placement, as published
    g["fork_offset"] = ref["checkpoint_fork_offset"]
    c = geometry_checks(g)
    assert c["fork_offset_from_points"] == pytest.approx(ref["checkpoint_fork_offset"], abs=1.0)
    assert c["trail"] == pytest.approx(ref["checkpoint_trail"], abs=1.0)
    assert c["wheelbase"] == pytest.approx(ref["checkpoint_wheelbase"], abs=3.0)
    assert c["bb_height"] == pytest.approx(ref["checkpoint_bb_height"], abs=1.0)
    assert c["effective_top_tube"] == pytest.approx(ref["checkpoint_effective_top_tube"], abs=10.0)


@pytest.mark.parametrize("path", GEOS)
def test_geometry_records_have_provenance(path):
    with open(path) as fh:
        doc = yaml.safe_load(fh)
    for key, rec in list(doc["geometry"].items()) + list(doc.get("model_inputs", {}).items()):
        for k in REQUIRED:
            assert k in rec, f"{key} lacks {k}"


@pytest.mark.parametrize("path", GEOS)
def test_run_build_end_to_end(path):
    from frame.run_build import run, to_markdown
    build = os.path.join(os.path.dirname(os.path.dirname(path)), "build.yaml")
    out = run(build, path, LIB)
    md = to_markdown(out)
    assert "Design basis" in md
    # design basis is never below the ISO racing value it enveloped (D-014)
    lib = LoadLibrary(LIB)
    assert out["design_basis"]["pedal_force"][0] >= lib.value("LC-ISO-RACE-PEDAL-F")
    assert out["design_basis"]["hfat_forward"][0] >= lib.value("LC-ASTM-C2-HFAT-FTEN")
    # rework-1: governing impact energy is the most demanding candidate (TBIS MTB S2)
    assert out["design_basis"]["impact_energy_Nmm"][0] == pytest.approx(lib.value("LC-TBIS-MTB-FMASS-S2-E"))
    assert out["design_basis"]["fork_fatigue"][0] == lib.value("LC-TBIS-MTB-FORK-FAT-S2")
    for c in ("DB-REAR-TRI (fatigue peak)", "DB-PEDAL-OVERLOAD (static)",
              "DB-FORK-REACTION (fatigue peak)", "DB-IMPACT-ENERGY (impact screening, governing)"):
        assert c in out["envelopes"]
    assert "DB-REAR-TRI (fatigue peak)" in out["ranges"]
    # pedalling envelope covers both rear-restraint readings
    tags = {t for (c, t) in out["infos"] if c == "DB-PEDAL (fatigue peak)"}
    assert any(t.endswith("/link") for t in tags) and any(t.endswith("/pinned") for t in tags)
    # rework-2: impact cases run both rear readings; overload has no crank-angle variants
    for c in ("DB-FMASS (impact screening)", "DB-IMPACT-ENERGY (impact screening, governing)"):
        tags = {t for (cc, t) in out["infos"] if cc == c}
        assert any(t.endswith("/clamped") for t in tags) and any(t.endswith("/pinned") for t in tags)
    ov = [t for (cc, t) in out["infos"] if cc == "DB-PEDAL-OVERLOAD (static)"]
    assert len(ov) == 8 and not any("deg" in t for t in ov)
    # every tube group sees load in the pedalling case
    env = out["envelopes"]["DB-PEDAL (fatigue peak)"]
    assert all(e.moment > 0 for e in env.values())


def test_cycle_group_pairs_only_alternating_pedals():
    from frame.run_build import cycle_group
    assert cycle_group("L/out/link") == cycle_group("R/out/link")
    assert cycle_group("L/out/link") != cycle_group("L/out/pinned")
    assert cycle_group("L/out/link") != cycle_group("R/in/link")
    assert cycle_group("forward") == cycle_group("rearward") == "all"
