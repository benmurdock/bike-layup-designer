"""Unit conversions behind values recorded in library/materials/resin-options-high-tg.yaml (R-006).

Run: python3 runs/R-006/scripts/conversions.py
"""
KSI_TO_MPA = 6.895


def f_to_c(f):
    return (f - 32.0) * 5.0 / 9.0


def f_per_h_to_c_per_h(r):
    return r * 5.0 / 9.0


if __name__ == "__main__":
    print("PRO-SET ramp 12 °F/h =", round(f_per_h_to_c_per_h(12.0), 1), "°C/h")
    print("ramp 60 -> 135 °C at that rate:", round((135 - 60) / f_per_h_to_c_per_h(12.0), 1), "h")
    print("HTP-182/286 weight ratio 4.70:1 = 100:%.1f" % (100 / 4.70))
    for f in (306, 307, 329, 289, 275):
        print(f"{f} °F = {f_to_c(f):.1f} °C")
    for k in (63.8, 71.1, 55.1, 58.0):
        print(f"{k} ksi = {k * KSI_TO_MPA:.0f} MPa  (LY5052 GFRP flexural)")
    for psi in (15070, 9000, 16100):
        print(f"{psi} psi = {psi * KSI_TO_MPA / 1000:.0f} MPa  (HTP-286)")
