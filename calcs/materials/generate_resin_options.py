"""Wet Tg, operating limit and heat checks for alternative resins (run R-006).

Usage (from repository root):  python3 calcs/materials/generate_resin_options.py

Reads resin records from library/materials/resin-options-high-tg.yaml and the
moisture / temperature records from heat-effects.yaml and lb2-resin.yaml (via
ply_model.load_records). Writes the generated `results:` block at the end of
resin-options-high-tg.yaml, below MARKER; everything above MARKER is hand-written
and preserved verbatim. Same models as R-004 (knockdowns.chamis_*), so results are
directly comparable with MAT-HEAT-LB2-* records.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import yaml

from calcs.materials import knockdowns as kd
from calcs.materials import ply_model as pm

SCRIPT = "calcs/materials/generate_resin_options.py"
RESIN_FILE = pm.MAT_DIR / "resin-options-high-tg.yaml"
MARKER = "# ==== GENERATED RESULTS BELOW (calcs/materials/generate_resin_options.py). Do not edit by hand. ===="

# (case tag, dry Tg onset record, post-cure temperature in °C or record ID giving it, note)
# The post-cure temperature is a schedule property; where no record holds it as a number,
# the record ID of the schedule is cited and the number is the schedule's stated temperature.
CASES = [
    ("LB2-PC80", "MAT-LB2-TG-ONSET-PC80", 80.0, "MAT-LB2-CURE-CYCLE-2", "baseline (R-004 values reproduced)"),
    ("LY5052-PC60-15H", "MAT-LY5052-TG-ONSET-PC60-15H", 60.0, "MAT-LY5052-TG-ONSET-PC60-15H", ""),
    ("LY5052-PC80-8H", "MAT-LY5052-TG-ONSET-PC80-8H", 80.0, "MAT-LY5052-TG-ONSET-PC80-8H", ""),
    ("LY5052-PC90-4H", "MAT-LY5052-TG-ONSET-PC90-4H", 90.0, "MAT-LY5052-TG-ONSET-PC90-4H", ""),
    ("LY5052-PC100-4H", "MAT-LY5052-TG-ONSET-PC100-4H", 100.0, "MAT-LY5052-TG-ONSET-PC100-4H", ""),
    ("HTP286-PC135", "MAT-HTP286-TG-DMA-ONSET-PC135", None, "MAT-HTP286-POSTCURE-MAX-TEMP", ""),
    ("EL160-PC160", "MAT-EL160-TG-MAX-TMA", None, "MAT-EL160-POSTCURE-MAX-TEMP",
     "The 170 °C TMA MAXIMUM Tg (MAT-EL160-TG-MAX-TMA) is used here as if it were an onset. A true onset is lower, "
     "so this case's wet Tg and MOL are OVERSTATED. Orientation only; not a design value."),
]


def sig(x: float, n: int = 3) -> float:
    if x == 0 or not math.isfinite(x):
        return float(x)
    d = n - int(math.floor(math.log10(abs(x)))) - 1
    return float(round(x, d))


def load_all() -> dict:
    recs = pm.load_records()
    data = yaml.safe_load(RESIN_FILE.read_text())
    items = [r for s in data["systems"] for r in s["records"]] + data["comparison_inputs"]
    for r in items:
        if r["id"] in recs:
            raise ValueError(f"duplicate id {r['id']}")
        recs[r["id"]] = r
    return recs


def tg_design(recs: dict, rid: str) -> float:
    """Dry Tg used in calculations: the record's `value` (= low end of a TDS range, D-014)."""
    return float(pm.val(recs, rid))


def case_results(recs: dict, tag: str, tg_id: str, pc_temp, pc_id: str, note: str) -> dict:
    tgd = tg_design(recs, tg_id)
    pc = float(pc_temp) if pc_temp is not None else float(pm.val(recs, pc_id))
    tref = pm.val(recs, "MAT-WL-REF-TEMP")
    t_ride = pm.val(recs, "MAT-HEAT-RIDE-DESIGN-TEMP-REC")
    t_surv = pm.val(recs, "MAT-HEAT-SURVIVAL-TEMP-REC")
    dry_margin_req = pm.val(recs, "MAT-HEAT-SURVIVAL-MARGIN-DRY-TG")
    oven = pm.val(recs, "MAT-RESOPT-OVEN-POLYISO-RATING")
    oven_margin = pm.val(recs, "MAT-RESOPT-OVEN-MARGIN")
    out = {"case": tag, "dry_tg_onset_id": tg_id, "dry_tg_onset_c": tgd,
           "postcure_max_c": pc, "postcure_source": pc_id}
    for m_tag, mid in (("design", "MAT-HEAT-RESIN-MOISTURE-DESIGN"), ("nominal", "MAT-HEAT-RESIN-MOISTURE-NOMINAL")):
        M = pm.val(recs, mid)
        tgw = kd.chamis_wet_tg_c(tgd, M)
        mol = kd.material_operating_limit_c(tgw)
        ret = kd.chamis_hygrothermal_retention(tgd, M, t_ride, tref)
        out[m_tag] = {
            "moisture_id": mid,
            "wet_tg_c": sig(tgw),
            "mol_c": sig(mol),
            "mol_minus_ride_temp_c": sig(mol - t_ride),
            "retention_at_ride_temp": sig(ret),
            "wet_tg_minus_survival_temp_c": sig(tgw - t_surv),
        }
    out["checks"] = {
        "ride_temp_le_mol_design": bool(out["design"]["mol_c"] >= t_ride),
        "ride_temp_le_mol_nominal": bool(out["nominal"]["mol_c"] >= t_ride),
        "survival_below_wet_tg_design": bool(out["design"]["wet_tg_minus_survival_temp_c"] > 0),
        "survival_below_postcure_temp": bool(t_surv < pc),
        "survival_dry_tg_margin_ok": bool(tgd - t_surv >= dry_margin_req),
        "postcure_fits_polyiso_oven_with_margin": bool(pc + oven_margin <= oven),
    }
    # Rating minus post-cure temperature; MAT-RESOPT-OVEN-MARGIN is NOT subtracted here
    # (it is applied only in checks.postcure_fits_polyiso_oven_with_margin).
    out["oven_rating_minus_postcure_c_margin_not_subtracted"] = sig(oven - pc) if oven != pc else 0.0
    if note:
        out["note"] = note
    return out


def build_results() -> list:
    recs = load_all()
    res = []
    for tag, tg_id, pc_temp, pc_id, note in CASES:
        r = case_results(recs, tag, tg_id, pc_temp, pc_id, note)
        res.append({
            "id": f"MAT-RESOPT-HEAT-{tag}",
            "quantity": f"wet Tg, operating limit and heat checks, {tag}",
            "units": "°C (retention: -)",
            "status": "estimated",
            "confidence": "low",
            "source": (f"calc: {SCRIPT}; knockdowns.chamis_wet_tg_c / material_operating_limit_c / "
                       f"chamis_hygrothermal_retention with {tg_id}, MAT-HEAT-RESIN-MOISTURE-DESIGN/-NOMINAL, "
                       "MAT-HEAT-RIDE-DESIGN-TEMP-REC, MAT-HEAT-SURVIVAL-TEMP-REC, MAT-HEAT-SURVIVAL-MARGIN-DRY-TG, "
                       "MAT-WL-REF-TEMP, MAT-RESOPT-OVEN-POLYISO-RATING, MAT-RESOPT-OVEN-MARGIN"),
            "result": r,
            "notes": ("Moisture assumptions are LB2's (no data for this resin). Chamis is evaluated in °F as in R-004; "
                      "it depresses a higher dry Tg by more °C at the same moisture. Above the MOL the retention is an extrapolation."),
        })
    return res


def write() -> int:
    text = RESIN_FILE.read_text()
    head = text.split(MARKER)[0].rstrip() + "\n\n"
    body = yaml.safe_dump({"results": build_results()}, sort_keys=False, allow_unicode=True, width=120)
    RESIN_FILE.write_text(head + MARKER + "\n" + body)
    return len(build_results())


if __name__ == "__main__":
    print(f"wrote {write()} result records to {RESIN_FILE}")
