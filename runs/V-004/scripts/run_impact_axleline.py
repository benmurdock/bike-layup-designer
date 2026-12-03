"""V-004: falling-mass energy method with force along the line from front axle to rear axle (axle line horizontal in the ISO rig),
rear axle pinned, front axle guided perpendicular to the axle line (roller)."""
import math, numpy as np
import vframe as vf
g, s = vf.load_geo()
V = vf.variants(s)
G = 9.80665
FIXL = [False, True, False, True, False, True]   # FA: uy, rx, rz fixed; guidance perpendicular to line via a stiff strut

def solve(fac, F, unit=False):
    m, i = vf.build(g, s, fac)
    fa, ra = i['fa'], i['ra']
    d = (ra - fa); d = d/np.linalg.norm(d)               # rearward along axle line
    n = np.array([-d[2], 0, d[0]])                      # perpendicular in XZ plane
    m.node('GND', fa + n*1000.0)
    m.beam('STRUT', 'FA', 'GND', dict(E=2e8, G=1e6, A=1e4, Iy=1e-3, Iz=1e-3, J=1e-3))
    fixed = {'RAC': vf.PIN, 'FA': FIXL, 'GND': [True]*6}
    out, R, u, ix = m.solve({'FA': list(F*d)+[0, 0, 0]}, fixed)
    k = F/abs(np.dot(u[6*ix['FA']:6*ix['FA']+3], d))
    return out, R, k, d

for E, nm in ((92300.0, 'TBIS S2 MTB 92.3 J'), (22.5*G*360, 'ISO MTB 360 mm')):
    res = []
    for lab, f in V:
        o, R, k, d = solve(f, 1.0)
        F = math.sqrt(2*E*k)
        o, R, k2, d = solve(f, F)
        res.append((f'{lab} k={k:.1f} F={F:.0f}', vf.merge(o)))
        if lab == 'base': print('axle-line dir', np.round(d, 4), 'reactions', {kk: np.round(v[:3], 1) for kk, v in R.items() if kk != 'GND'})
    env = vf.envelope(res)
    print('\n==', nm)
    for t, e in env.items():
        print(f"{t:3s} {e['Np'][0]:7.0f} {e['Nn'][0]:7.0f} {e['T'][0]:9.0f} {e['M'][0]:9.0f}  {e['M'][1]}")
