# Independent unit conversions for V-008 (psi/ksi/tsi -> MPa; in -> mm)
psi=6894.757e-6  # MPa per psi
print("70 ksi", 70000*psi); print("95 ksi", 95000*psi)
print("52 tsi", 52*2240*psi, "120000 psi", 120000*psi)
print("85 tsi", 85*2240*psi, "195000 psi", 195000*psi)
for n,v in dict(id=1.125,od=1.248,wall=0.062,len=49).items(): print(n, v*25.4)
