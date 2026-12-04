"""R-009 unit conversions for library/benchmarks/steel-road-mtb.yaml.
1 psi = 0.006894757 MPa (glossary: 1 ksi = 6.895 MPa)."""
PSI_TO_MPA = 0.006894757
conv = {
    "MAT-STEEL-4130-TUBE-YIELD-LIT (70,000 psi)": 70000 * PSI_TO_MPA,
    "MAT-STEEL-4130-TUBE-UTS-LIT check (95.0 ksi; SAE title says 655 MPa)": 95000 * PSI_TO_MPA,
    "MAT-REYNOLDS-531-UTS-1990 check (120,000 psi; brochure says 802 N/mm2)": 120000 * PSI_TO_MPA,
    "MAT-REYNOLDS-753-UTS-1990 check (195,000 psi; brochure says 1315 N/mm2)": 195000 * PSI_TO_MPA,
}
for k, v in conv.items():
    print(f"{k}: {v:.1f} MPa")
# BM-SRM-BFD-CMHT3634-1000: catalogue gives OD 36.4, ID 34.0
od, idm = 36.4, 34.0
print(f"BM-SRM-BFD-CMHT3634-1000 wall = (OD-ID)/2 = {(od - idm) / 2:.2f} mm")
# Reynolds 1990 brochure prints UTS in long tons/in2, N/mm2 and psi. 1 long ton-force/in2 = 15.4443 MPa
TONS_TO_MPA = 15.4443
for name, tons in (("531", 52), ("753", 85)):
    print(f"Reynolds {name}: {tons} tons/in2 = {tons * TONS_TO_MPA:.0f} MPa")
