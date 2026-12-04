"""R-009 diagnostic: is Rock West's 'Avg EX/EY/GXY' order-dependent?

Membrane CLT (A matrix) cannot depend on stacking order. 45265 and 45242 have the
same ply set (8 x +/-45, 3 x 0, same wall, same fibre/resin) in different orders,
so any difference in their maker values shows the maker's numbers are not pure
A-matrix values. This script prints the ratios and, for illustration only, the
membrane and flexural (D-matrix) moduli for both orders using ASSUMED generic
lamina properties (not Rock West's, which are unpublished).

Inputs: maker values from library/benchmarks/carbon-tubes.yaml (psi), re-read in
R-009 (2026-12-03). Assumed lamina: E1=135 GPa, E2=8.5 GPa, G12=4.5 GPa, nu12=0.3,
equal ply thickness. Output is diagnostic only; no number is recorded from it.
"""
import numpy as np

maker = {  # psi, from product pages (re-read 2026-12-03)
    "45265": dict(Ex=5961000, Ey=3527000, Gxy=3615000, layup=[45,-45]*4+[0]*3),
    "45242": dict(Ex=5873000, Ey=3443000, Gxy=3433000, layup=[45,45,-45,-45]*2+[0]*3),
}

def qbar(E1, E2, G12, nu12, th):
    nu21 = nu12 * E2 / E1
    d = 1 - nu12 * nu21
    Q = np.array([[E1/d, nu12*E2/d, 0], [nu12*E2/d, E2/d, 0], [0, 0, G12]])
    c, s = np.cos(np.radians(th)), np.sin(np.radians(th))
    T = np.array([[c*c, s*s, 2*c*s], [s*s, c*c, -2*c*s], [-c*s, c*s, c*c-s*s]])
    R = np.diag([1, 1, 2])
    return np.linalg.inv(T) @ Q @ R @ T @ np.linalg.inv(R)

def moduli(layup, t=1.0, props=(135e3, 8.5e3, 4.5e3, 0.3)):
    n = len(layup); h = n*t
    z = np.linspace(-h/2, h/2, n+1)
    A = np.zeros((3,3)); D = np.zeros((3,3))
    for k, th in enumerate(layup):
        Qb = qbar(*props, th)
        A += Qb*(z[k+1]-z[k]); D += Qb*(z[k+1]**3-z[k]**3)/3
    a = np.linalg.inv(A); d = np.linalg.inv(D)
    mem = (1/(h*a[0,0]), 1/(h*a[1,1]), 1/(h*a[2,2]))
    flx = (12/(h**3*d[0,0]), 12/(h**3*d[1,1]), 12/(h**3*d[2,2]))
    return mem, flx

print("maker ratios 45242/45265: Ex %.3f  Ey %.3f  Gxy %.3f" % tuple(
    maker["45242"][k]/maker["45265"][k] for k in ("Ex","Ey","Gxy")))
for sku, m in maker.items():
    for label, lay in (("listed (inside->out)", m["layup"]), ("reversed", m["layup"][::-1])):
        mem, flx = moduli(lay)
        print(f"{sku} {label:22s} membrane Ex/Ey/G = {mem[0]/1e3:5.1f}/{mem[1]/1e3:5.1f}/{mem[2]/1e3:5.1f} GPa ;"
              f" flexural = {flx[0]/1e3:5.1f}/{flx[1]/1e3:5.1f}/{flx[2]/1e3:5.1f} GPa")
psi = 0.006894757
for sku, m in maker.items():
    print(f"{sku} maker Ex/Ey/G = {m['Ex']*psi/1e3:5.1f}/{m['Ey']*psi/1e3:5.1f}/{m['Gxy']*psi/1e3:5.1f} GPa")
