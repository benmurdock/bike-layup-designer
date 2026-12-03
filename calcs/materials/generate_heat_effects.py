"""Regenerate the 'results' section of library/materials/heat-effects.yaml.

Usage (from repository root):  python3 calcs/materials/generate_heat_effects.py

Reads input records by ID from library/materials/heat-effects.yaml and
lb2-resin.yaml / ply-estimates-wet-layup.yaml (via ply_model.load_records).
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
from calcs.materials import solar_heating as sh

SCRIPT = "calcs/materials/generate_heat_effects.py"
HEAT_FILE = pm.MAT_DIR / "heat-effects.yaml"


def sig(x: float, n: int = 3) -> float:
    if x == 0 or not math.isfinite(x):
        return float(x)
    d = n - int(math.floor(math.log10(abs(x)))) - 1
    return float(round(x, d))


def r1(x: float) -> float:
    return float(round(x, 1))


def rec(rid, qty, value, units, source, conf="low", status="estimated", **extra):
    out = {"id": rid, "quantity": qty, "value": value, "units": units, "status": status,
           "confidence": conf, "source": f"calc: {SCRIPT} {source}"}
    out.update(extra)
    return out


def solar_common(recs: dict) -> dict:
    g = pm.val(recs, "MAT-HEAT-IRRADIANCE")
    gd = pm.val(recs, "MAT-HEAT-IRRADIANCE-DIFFUSE")
    return {"g_beam": g - gd, "g_diffuse": gd, "albedo": pm.val(recs, "MAT-HEAT-GROUND-ALBEDO"),
            "emittance": pm.val(recs, "MAT-HEAT-EMITTANCE")}


def worst_crown(recs: dict, absorptance: float, ta_c: float, v: float, k_hoop: float,
                h_in: float | None = None) -> dict:
    """Hottest crown over the OD x wall sweep; also returns the geometry that gave it."""
    c = solar_common(recs)
    dsky = pm.val(recs, "MAT-HEAT-SKY-DEPRESSION")
    best = None
    for d in pm.val(recs, "MAT-HEAT-TUBE-OD-SWEEP"):
        for t in pm.val(recs, "MAT-HEAT-TUBE-WALL-SWEEP"):
            r = sh.tube_temperature(d, t, k_hoop, absorptance, c["emittance"], c["g_beam"],
                                    c["g_diffuse"], c["albedo"], ta_c, ta_c - dsky, v, h_in=h_in)
            if best is None or r["crown_c"] > best["crown_c"]:
                best = dict(r, d_mm=d, t_mm=t)
    return best


def solar_records(recs: dict) -> list:
    out = []
    e = pm.val(recs, "MAT-HEAT-EMITTANCE")
    # --- validation against ASTM E1980 / Akbari and Davis & Sakata ---------
    tb = sh.flat_surface_temp_k(0.95, e, 1000.0, 310.0, 300.0, 12.0)
    tw = sh.flat_surface_temp_k(0.20, e, 1000.0, 310.0, 300.0, 12.0)
    out.append(rec("MAT-HEAT-CHECK-E1980-BLACK", "model check: E1980 reference black at standard conditions, medium wind",
                   sig(tb, 5), "K", "solar_heating.flat_surface_temp_k(0.95, MAT-HEAT-EMITTANCE, 1000, 310, 300, 12)",
                   conf="high", notes="Compare MAT-HEAT-E1980-REF-BLACK-T."))
    out.append(rec("MAT-HEAT-CHECK-E1980-WHITE", "model check: E1980 reference white at standard conditions, medium wind",
                   sig(tw, 5), "K", "solar_heating.flat_surface_temp_k(0.20, MAT-HEAT-EMITTANCE, 1000, 310, 300, 12)",
                   conf="high", notes="Compare MAT-HEAT-E1980-REF-WHITE-T."))
    tds = sh.flat_surface_temp_k(0.8, e, pm.val(recs, "MAT-HEAT-IRRADIANCE"), 318.0, 308.0, 5.0)
    out.append(rec("MAT-HEAT-CHECK-DAVIS-SAKATA", "model check: flat insulated panel, absorptance 0.8, ambient 318 K, still air (hc 5)",
                   sig(tds, 4), "K", "solar_heating.flat_surface_temp_k(0.8, MAT-HEAT-EMITTANCE, MAT-HEAT-IRRADIANCE, 318, 308, 5)",
                   conf="medium",
                   notes="Compare MAT-HEAT-DAVIS-SAKATA-CROWN-T (their analysis: higher by a few K; their irradiance and sky are not stated in the text read)."))

    # --- tube crown temperatures -------------------------------------------
    ta_design = pm.val(recs, "MAT-HEAT-AMBIENT-DESIGN-DEFAULT")
    k_low = recs["MAT-HEAT-K-HOOP"]["low"]
    k_nom = recs["MAT-HEAT-K-HOOP"]["nominal"]
    finishes = {"BLACK": (pm.val(recs, "MAT-HEAT-ABSORPTANCE-BLACK"), "MAT-HEAT-ABSORPTANCE-BLACK"),
                "LIGHT": (recs["MAT-HEAT-ABSORPTANCE-LIGHT"]["high"], "MAT-HEAT-ABSORPTANCE-LIGHT high")}
    cases = {"PARKED": (0.0, "parked in full sun, natural convection only"),
             "RIDE": (pm.val(recs, "MAT-HEAT-RIDE-MIN-AIRSPEED"), "riding, relative airspeed MAT-HEAT-RIDE-MIN-AIRSPEED"),
             "RIDE-TYPICAL": (pm.val(recs, "MAT-HEAT-RIDE-TYPICAL-AIRSPEED"), "riding, relative airspeed MAT-HEAT-RIDE-TYPICAL-AIRSPEED")}
    for fin, (a, aid) in finishes.items():
        for case, (v, text) in cases.items():
            table = {}
            for ta in pm.val(recs, "MAT-HEAT-AMBIENT-SWEEP"):
                table[f"{ta:g} °C"] = r1(worst_crown(recs, a, ta, v, k_low)["crown_c"])
            w = worst_crown(recs, a, ta_design, v, k_low)
            wn = worst_crown(recs, a, ta_design, v, k_nom)
            out.append(rec(
                f"MAT-HEAT-TUBE-CROWN-{fin}-{case}",
                f"hottest (sun-facing crown) tube wall temperature, {fin.lower()} finish, {text}, at MAT-HEAT-AMBIENT-DESIGN-DEFAULT",
                r1(w["crown_c"]), "°C",
                f"solar_heating.tube_temperature, worst over MAT-HEAT-TUBE-OD-SWEEP x MAT-HEAT-TUBE-WALL-SWEEP, k = MAT-HEAT-K-HOOP low, absorptance {aid}, MAT-HEAT-IRRADIANCE, -DIFFUSE, -GROUND-ALBEDO, -SKY-DEPRESSION, -EMITTANCE",
                conditions=f"sun perpendicular to tube axis; ambient MAT-HEAT-AMBIENT-DESIGN-DEFAULT; relative air {v:g} m/s",
                by_ambient=table,
                notes=(f"Worst geometry OD {w['d_mm']:g} mm, wall {w['t_mm']:g} mm; tube mean {r1(w['mean_c'])} °C; "
                       f"with MAT-HEAT-K-HOOP nominal the crown is {r1(wn['crown_c'])} °C. Outside h = {sig(w['h_conv'], 3)} W/m²K; "
                       f"inner-wall h_in (MAT-HEAT-H-INNER) = {sig(w['h_in'], 3)} W/m²K. "
                       "by_ambient gives the worst crown at each ambient in MAT-HEAT-AMBIENT-SWEEP.")))

    # --- inner-wall sensitivity (R-004 rework-1) ----------------------------
    for fin, (a, aid) in finishes.items():
        for hin in pm.val(recs, "MAT-HEAT-H-INNER-SENSITIVITY"):
            tag = "HINADIABATIC" if hin == 0 else f"HIN{hin:g}"
            w = worst_crown(recs, a, ta_design, 0.0, k_low, h_in=hin)
            out.append(rec(
                f"MAT-HEAT-TUBE-CROWN-{fin}-PARKED-{tag}",
                f"sensitivity: {fin.lower()} parked crown with inner-wall h_in = {hin:g} W/m²K"
                + (" (adiabatic bore)" if hin == 0 else ""),
                r1(w["crown_c"]), "°C",
                f"solar_heating.tube_temperature(..., h_in={hin:g}) as MAT-HEAT-TUBE-CROWN-{fin}-PARKED otherwise; "
                "value from MAT-HEAT-H-INNER-SENSITIVITY",
                conditions="ambient MAT-HEAT-AMBIENT-DESIGN-DEFAULT; parked; worst geometry",
                notes=f"Worst geometry OD {w['d_mm']:g} mm, wall {w['t_mm']:g} mm. Compare MAT-HEAT-TUBE-CROWN-{fin}-PARKED (base MAT-HEAT-H-INNER)."))

    # --- thermal time constants ---------------------------------------------
    rho = pm.val(recs, "MAT-HEAT-WALL-DENSITY")
    cp = pm.val(recs, "MAT-HEAT-WALL-CP")
    tmax = max(pm.val(recs, "MAT-HEAT-TUBE-WALL-SWEEP"))
    d_mid = sorted(pm.val(recs, "MAT-HEAT-TUBE-OD-SWEEP"))[1]
    a_blk = pm.val(recs, "MAT-HEAT-ABSORPTANCE-BLACK")
    c = solar_common(recs)
    for case, v in (("PARKED", 0.0), ("RIDE-TYPICAL", pm.val(recs, "MAT-HEAT-RIDE-TYPICAL-AIRSPEED"))):
        r = sh.tube_temperature(d_mid, tmax, k_nom, a_blk, c["emittance"], c["g_beam"], c["g_diffuse"],
                                c["albedo"], ta_design, ta_design - pm.val(recs, "MAT-HEAT-SKY-DEPRESSION"), v)
        h_tot = r["h_conv"] + sh.radiative_h(c["emittance"], r["mean_c"], ta_design)
        tau = sh.lumped_time_constant_s(rho, cp, tmax, h_tot)
        out.append(rec(f"MAT-HEAT-TAU-{case}", f"thermal time constant of the thickest swept wall, {case.lower()}",
                       sig(tau, 2), "s",
                       "solar_heating.lumped_time_constant_s(MAT-HEAT-WALL-DENSITY, MAT-HEAT-WALL-CP, max MAT-HEAT-TUBE-WALL-SWEEP, h_conv + h_rad)",
                       conditions=f"OD {d_mid:g} mm, wall {tmax:g} mm, black, ambient MAT-HEAT-AMBIENT-DESIGN-DEFAULT",
                       notes="About 95 % of a temperature change is complete after 3 time constants. Thinner walls respond faster. "
                             "Time unit s (not in the internal unit table)."))
    return out


def moisture_records(recs: dict) -> list:
    out = []
    rh = pm.val(recs, "MAT-HEAT-DESIGN-RH")
    for name in ("GIBHARDT", "LEGUEN", "HASSANPOUR"):
        m = kd.moisture_at_rh(pm.val(recs, f"MAT-HEAT-MSAT-{name}"), rh, 1.0)
        out.append(rec(f"MAT-HEAT-M85-{name}", f"estimated equilibrium resin moisture at MAT-HEAT-DESIGN-RH, analogue {name.title()}",
                       sig(m, 3), "% by weight of resin",
                       f"knockdowns.moisture_at_rh(MAT-HEAT-MSAT-{name}, MAT-HEAT-DESIGN-RH, exponent 1)",
                       notes="Henry's law (exponent 1). Measured epoxies sit at or below it, so this is the higher estimate."))
    # check of exponent-1 assumption against Le Guen RH data
    b = math.log(pm.val(recs, "MAT-HEAT-M75RH-LEGUEN") / pm.val(recs, "MAT-HEAT-M50RH-LEGUEN")) / math.log(0.75 / 0.50)
    out.append(rec("MAT-HEAT-RH-EXPONENT-LEGUEN", "sorption exponent b fitted to the 50 % and 75 % RH data of Le Guen-Geffroy",
                   sig(b, 3), "-", "ln(MAT-HEAT-M75RH-LEGUEN / MAT-HEAT-M50RH-LEGUEN) / ln(0.75/0.50)", conf="medium",
                   notes="b > 1 confirms that exponent 1 over-predicts moisture at RH < 1 (conservative)."))
    # Chamis check against Gibhardt measured wet Tg
    tgw = kd.chamis_wet_tg_c(pm.val(recs, "MAT-HEAT-TG-DRY-GIBHARDT"), pm.val(recs, "MAT-HEAT-MSAT-GIBHARDT"))
    out.append(rec("MAT-HEAT-CHECK-CHAMIS-GIBHARDT", "Chamis wet Tg predicted for the Gibhardt resin at its saturation moisture",
                   sig(tgw, 3), "°C", "knockdowns.chamis_wet_tg_c(MAT-HEAT-TG-DRY-GIBHARDT, MAT-HEAT-MSAT-GIBHARDT)", conf="medium",
                   notes="Compare MAT-HEAT-TG-WET-GIBHARDT (measured). Agreement supports using Chamis with DMA-onset Tg for LB2."))

    tg80 = pm.val(recs, "MAT-LB2-TG-ONSET-PC80")
    tref = pm.val(recs, "MAT-WL-REF-TEMP")
    t_ride = pm.val(recs, "MAT-HEAT-RIDE-DESIGN-TEMP-REC")
    t_cons = pm.val(recs, "MAT-HEAT-RIDE-DESIGN-TEMP-CONSERVATIVE")
    t_surv = pm.val(recs, "MAT-HEAT-SURVIVAL-TEMP-REC")
    for tag, mid in (("DESIGN", "MAT-HEAT-RESIN-MOISTURE-DESIGN"), ("NOMINAL", "MAT-HEAT-RESIN-MOISTURE-NOMINAL")):
        M = pm.val(recs, mid)
        tgw = kd.chamis_wet_tg_c(tg80, M)
        mol = kd.material_operating_limit_c(tgw)
        conf_note = " DESIGN value (D-014)." if tag == "DESIGN" else " Comparison only; not a design value."
        out.append(rec(f"MAT-HEAT-LB2-TG-WET-PC80-{tag}", f"estimated wet Tg onset, LB2 post-cure PC80, moisture {mid}",
                       sig(tgw, 3), "°C", f"knockdowns.chamis_wet_tg_c(MAT-LB2-TG-ONSET-PC80, {mid})",
                       notes="Chamis, evaluated in °F (see METHOD.md section 5)." + conf_note))
        out.append(rec(f"MAT-HEAT-LB2-MOL-PC80-{tag}", f"material operating limit (wet Tg - 28 °C), LB2 PC80, moisture {mid}",
                       sig(mol, 3), "°C", f"knockdowns.material_operating_limit_c(MAT-HEAT-LB2-TG-WET-PC80-{tag})",
                       notes="28 °C margin: SRC-CW-ENV general guide; smaller margins only with elevated-temperature test data." + conf_note))
        table = {f"{t:g} °C": sig(kd.chamis_hygrothermal_retention(tg80, M, t, tref), 3)
                 for t in (30.0, 40.0, 45.0, 50.0, 55.0, 60.0, 65.0, 70.0)}
        out.append(rec(f"MAT-HEAT-LB2-RETENTION-RIDE-PC80-{tag}",
                       f"matrix property retention at MAT-HEAT-RIDE-DESIGN-TEMP-REC, LB2 PC80, moisture {mid}",
                       sig(kd.chamis_hygrothermal_retention(tg80, M, t_ride, tref), 3), "-",
                       f"knockdowns.chamis_hygrothermal_retention(MAT-LB2-TG-ONSET-PC80, {mid}, MAT-HEAT-RIDE-DESIGN-TEMP-REC, MAT-WL-REF-TEMP)",
                       retention_by_temperature=table,
                       notes="Applied to resin modulus and strengths before micromechanics. Above the MOL the Chamis formula is an extrapolation." + conf_note))
        out.append(rec(f"MAT-HEAT-LB2-RETENTION-RIDECONS-PC80-{tag}",
                       f"matrix property retention at MAT-HEAT-RIDE-DESIGN-TEMP-CONSERVATIVE, LB2 PC80, moisture {mid}",
                       sig(kd.chamis_hygrothermal_retention(tg80, M, t_cons, tref), 3), "-",
                       f"knockdowns.chamis_hygrothermal_retention(MAT-LB2-TG-ONSET-PC80, {mid}, MAT-HEAT-RIDE-DESIGN-TEMP-CONSERVATIVE, MAT-WL-REF-TEMP)",
                       notes="Scenario output. 0 means at or above the estimated wet Tg." + conf_note))
        out.append(rec(f"MAT-HEAT-SURVIVAL-MARGIN-WET-TG-{tag}",
                       f"estimated wet Tg minus MAT-HEAT-SURVIVAL-TEMP-REC, moisture {mid}",
                       sig(tgw - t_surv, 3), "°C", f"MAT-HEAT-LB2-TG-WET-PC80-{tag} - MAT-HEAT-SURVIVAL-TEMP-REC",
                       notes="Negative means the survival temperature is above the estimated wet Tg: thermal-spike damage possible (MAT-HEAT-REV-THERMAL-SPIKE)." + conf_note))
        t_half = kd.temperature_for_retention_c(tg80, M, 0.5, tref)
        out.append(rec(f"MAT-HEAT-LB2-T-RET50-PC80-{tag}", f"temperature at which LB2 PC80 matrix retention falls to 0.5, moisture {mid}",
                       sig(t_half, 3), "°C", f"knockdowns.temperature_for_retention_c(MAT-LB2-TG-ONSET-PC80, {mid}, 0.5, MAT-WL-REF-TEMP)",
                       notes="Orientation only." + conf_note))
    m15 = pm.val(recs, "MAT-WL-HOTWET-MOISTURE")
    out.append(rec("MAT-HEAT-LB2-RETENTION-RIDE-PC80-M15", "matrix retention at MAT-HEAT-RIDE-DESIGN-TEMP-REC, LB2 PC80, R-001 moisture MAT-WL-HOTWET-MOISTURE",
                   sig(kd.chamis_hygrothermal_retention(tg80, m15, t_ride, tref), 3), "-",
                   "knockdowns.chamis_hygrothermal_retention(MAT-LB2-TG-ONSET-PC80, MAT-WL-HOTWET-MOISTURE, MAT-HEAT-RIDE-DESIGN-TEMP-REC, MAT-WL-REF-TEMP)",
                   notes="For comparison with R-001; the 1.5 % moisture is superseded for design by MAT-HEAT-RESIN-MOISTURE-DESIGN."))
    margin = tg80 - t_surv
    out.append(rec("MAT-HEAT-SURVIVAL-MARGIN-DRY-TG-ACTUAL", "dry Tg onset (PC80) minus MAT-HEAT-SURVIVAL-TEMP-REC",
                   sig(margin, 3), "°C", "MAT-LB2-TG-ONSET-PC80 - MAT-HEAT-SURVIVAL-TEMP-REC",
                   notes="Compare MAT-HEAT-SURVIVAL-MARGIN-DRY-TG (required)."))
    return out


def build_results() -> list:
    recs = pm.load_records()
    return solar_records(recs) + moisture_records(recs)


def main() -> None:
    data = yaml.safe_load(HEAT_FILE.read_text())
    data["results_note"] = "Generated by calcs/materials/generate_heat_effects.py. Do not edit by hand."
    data["results"] = build_results()
    HEAT_FILE.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True, width=120))
    print(f"wrote {len(data['results'])} result records to {HEAT_FILE}")


if __name__ == "__main__":
    main()
