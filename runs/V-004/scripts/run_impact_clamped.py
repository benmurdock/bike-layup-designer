"""V-004: falling-mass energy method, alternative reading: rear dropouts clamped (all 6 DOF at rear-axle centre), front axle free in X and Z
(only lateral / x-rotation / z-rotation fixed), horizontal rearward force at front axle."""
import math, numpy as np
import vframe as vf
g, s = vf.load_geo()
V = vf.variants(s)
G = 9.80665
FIXED = {'RAC': [True]*6, 'FA': [False, True, False, True, False, True]}

def solve(fac, F):
    m, i = vf.build(g, s, fac)
    out, R, u, ix = m.solve({'FA': [-F, 0, 0, 0, 0, 0]}, FIXED)
    return out, R, F/abs(u[6*ix['FA']])

for E, nm in ((92300.0, 'TBIS S2 MTB 92.3 J'), (22.5*G*360, 'ISO MTB 360 mm (79.4 J)')):
    res = []
    for lab, f in V:
        o, R, k = solve(f, 1.0)
        F = math.sqrt(2*E*k)
        o, R, k2 = solve(f, F)
        res.append((f'{lab} k={k:.1f} F={F:.0f}', vf.merge(o)))
        if lab == 'base': print('base k', round(k, 2), 'F', round(F, 1), 'reactions', {kk: np.round(v, 1) for kk, v in R.items()})
    env = vf.envelope(res)
    print('\n==', nm)
    for t, e in env.items():
        print(f"{t:3s} {e['Np'][0]:7.0f} {e['Nn'][0]:7.0f} {e['T'][0]:9.0f} {e['M'][0]:9.0f}  {e['M'][1]}")
