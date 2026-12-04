"""Evaluator: end-to-end on a build (reads the build's files by ID; no build numbers typed)."""
import re
import time
from pathlib import Path

import pytest
import yaml

from calcs.tube import design as dsg
from calcs.tube import requirements as rq
from calcs.tube.evaluate import evaluate, format_result, sensitivity, settings

ROOT = Path(__file__).resolve().parents[3]
BUILD = "gravel-01"
EXAMPLE = "builds/gravel-01/designs/example-01.yaml"
pytestmark = pytest.mark.skipif(not (ROOT / EXAMPLE).exists(), reason="example design not present")


@pytest.fixture(scope="module")
def base():
    return evaluate(BUILD, EXAMPLE, "SC-DEFAULT")


def test_runs_fast_and_complete(base):
    t0 = time.perf_counter()
    r = evaluate(BUILD, EXAMPLE, "SC-DEFAULT")
    assert time.perf_counter() - t0 < 1.0          # brief: whole frame < 1 s
    req = rq.load(BUILD)
    assert set(r["tubes"]) == set(req.tubes)
    need = {"STIFF-EI-IN-PLANE", "STIFF-EI-LATERAL", "STIFF-GJ", "STIFF-EA", "STRAIN-ULT", "STRAIN-FAT", "TSAI-WU",
            "BUCKLING-SHELL", "BRAZIER", "WALL-MIN", "WALL-10PCT", "WALL-HOOP"}
    for t in r["tubes"].values():
        assert need <= {c["id"] for c in t["checks"]}
        for c in t["checks"]:
            assert c["pass"] == (c["margin"] >= -1e-12)
        assert t["governing"]["margin"] == min(c["margin"] for c in t["checks"])
    assert "Overall" in format_result(r)


def test_defaults_come_from_requirements(base):
    req = rq.load(BUILD)
    s = base["settings"]
    for key, sfx in (("fos_static", "FOS-STATIC"), ("fos_impact", "FOS-IMPACT-SCREEN"), ("fos_fatigue", "FOS-FATIGUE"),
                     ("fos_buckling", "FOS-BUCKLING"), ("kdam", "KDAM"), ("kfat", "KFAT"), ("strain_cap", "STRAIN-CAP")):
        assert s[key] == req.value(sfx)
        assert s["sources"][key] == req.rid(sfx)


def test_strain_limits_reproduce_requirement_records():
    """Default settings must reproduce REQ-*-STRAIN-<scenario>-<TW|UD> (the evaluator warns otherwise)."""
    for sc in ("SC-RT", "SC-DEFAULT", "SC-CONS-60", "SC-65-NOMINAL"):
        r = evaluate(BUILD, EXAMPLE, sc)
        assert not [w for w in r["warnings"] if "differs from" in w], sc


def test_load_factor_scales_strain_margins(base):
    r = evaluate(BUILD, EXAMPLE, "SC-DEFAULT", {"load_factor": 1.3})
    for n, t in base["tubes"].items():
        a = {c["id"]: c["margin"] for c in t["checks"]}
        b = {c["id"]: c["margin"] for c in r["tubes"][n]["checks"]}
        assert b["STRAIN-ULT"] + 1 == pytest.approx((a["STRAIN-ULT"] + 1) / 1.3)
        assert b["STIFF-GJ"] == pytest.approx(a["STIFF-GJ"])


def test_overrides_move_margins_the_right_way(base):
    hi = evaluate(BUILD, EXAMPLE, "SC-DEFAULT", {"kdam": 1.0, "fos_static": 1.0})
    nom = evaluate(BUILD, EXAMPLE, "SC-DEFAULT", {"property_case": "nominal"})
    for n, t in base["tubes"].items():
        g = lambda res, cid: next(c["margin"] for c in res["tubes"][n]["checks"] if c["id"] == cid)
        assert g(hi, "STRAIN-ULT") > g(base, "STRAIN-ULT")
        # the default envelope is never less conservative than any single case
        for cid in ("STIFF-EI-IN-PLANE", "STIFF-GJ", "STRAIN-ULT", "BUCKLING-SHELL", "BRAZIER"):
            assert g(nom, cid) >= g(base, cid) - 1e-12
    assert hi["settings"]["sources"]["kdam"] == "OVERRIDE"
    with pytest.raises(ValueError):
        evaluate(BUILD, EXAMPLE, "SC-DEFAULT", {"not_a_setting": 1})


def test_envelope_is_min_of_cases(base):
    per = {c: evaluate(BUILD, EXAMPLE, "SC-DEFAULT", {"property_case": c}) for c in ("low", "nominal", "high")}
    for n, t in base["tubes"].items():
        for i, ch in enumerate(t["checks"]):
            assert ch["margin"] == pytest.approx(min(per[c]["tubes"][n]["checks"][i]["margin"] for c in per))


def test_hotter_scenario_is_worse(base):
    rt = evaluate(BUILD, EXAMPLE, "SC-RT")
    cons = evaluate(BUILD, EXAMPLE, "SC-CONS-60")
    for n in base["tubes"]:
        m = lambda r: r["tubes"][n]["governing"]["margin"]
        assert m(rt) > m(base) > m(cons)


def test_no_allowable_scenario_fails_everything():
    r = evaluate(BUILD, EXAMPLE, "SC-CONS-65")
    assert r["no_allowable"] and not r["pass"]
    assert all(not t["pass"] for t in r["tubes"].values())


def test_steel_benchmark_section_reproduces_floor(tmp_path):
    """A steel tube of each benchmark's thinnest section, through the same evaluator path,
    must reproduce REQ-*-STIFFNESS-FLOOR (records rounded to 4 significant figures)."""
    req = rq.load(BUILD)
    E, G = req.value("BASIS-STEEL-E"), req.value("BASIS-STEEL-G")
    tubes = {}
    for n, t in req.tubes.items():
        note = req.records[t.ids["STIFFNESS-FLOOR"]].get("notes", "")
        m = re.search(r"OD ([\d.]+) mm, wall ([\d.]+) mm", note)
        if not m or t.EI["in_plane"] != t.EI["lateral"]:      # round benchmarks only
            continue
        od, w = float(m.group(1)), float(m.group(2))
        tubes[n] = {"mandrel": {"shape": "round", "od": od - 2 * w}, "plies": [["ST", 0]]}
        tubes[n]["_t"] = w
    assert len(tubes) >= 4
    for n, spec in tubes.items():
        d = {"design_id": "TEST-STEEL", "materials": {"ST": {"properties": {
            "E1": E, "E2": E, "G12": G, "nu12": E / (2 * G) - 1, "t": spec.pop("_t"), "kind": "ISO", "density": 7.85e-3}}},
            "scenario_definitions": {"SC-RT": {"temp_id": "MAT-WL-REF-TEMP", "moisture_id": None}},
            "tubes": {n: spec}}
        p = tmp_path / f"steel-{n}.yaml"
        p.write_text(yaml.safe_dump(d))
        r = evaluate(BUILD, p, "SC-RT", tubes=[n])
        cmp = r["tubes"][n]["comparison"]
        for k in ("EI_in_plane", "GJ", "EA"):
            assert cmp[k]["ratio_floor"] == pytest.approx(1.0, rel=1e-3), (n, k)


def test_design_notation_and_expansion():
    mats = {"TW": {}, "UD": {}}
    pe = dsg.expand_plies([["TW", 0], ["TW", 45], ["UD", 0, 3], {"material": "TW", "angle": 0}], mats)
    assert len(pe) == 6
    assert dsg.notation(pe, {"TW": "FABRIC", "UD": "UD"}) == "[(0/90)f/(±45)f/0₃/(0/90)f]"
    with pytest.raises(dsg.DesignError):
        dsg.expand_plies([["XX", 0]], mats)


def test_sensitivity_rows():
    rows = sensitivity(BUILD, EXAMPLE, scenarios=["SC-DEFAULT"], cases=("low", "high"), load_factors=(1.0,))
    assert len(rows) == 2 * len(rq.load(BUILD).tubes)
