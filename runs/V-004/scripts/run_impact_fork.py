"""V-004: quasi-static energy method for the falling-mass screening, and fork-reaction load direction check."""
import math, numpy as np
import vframe as vf
g, s = vf.load_geo()
V = vf.variants(s)
FIX = {'RAC': vf.PIN, 'FA': [False, True, True, True, False, True]}
G = 9.80665

def stiff(fac):
    m, i = vf.build(g, s, fac)
    out, R, u, ix = m.solve({'FA': [-1.0, 0, 0, 0, 0, 0]}, FIX)   # 1 N rearward
    return 1.0 / abs(u[6*ix['FA']])

print('k base N/mm', round(stiff({}), 2))
for E, nm in ((22.5*G*360, 'ISO MTB 360 mm drop (79.4 J)'), (92300.0, 'TBIS S2 MTB 92.3 J'), (22.5*G*212, 'ISO race 212 mm')):
    res = []
    for lab, f in V:
        k = stiff(f)
        F = math.sqrt(2*E*k)
        m, i = vf.build(g, s, f)
        out, R, u, ix = m.solve({'FA': [-F, 0, 0, 0, 0, 0]}, FIX)
        res.append((f'{lab} k={k:.1f} F={F:.0f}', vf.merge(out)))
    env = vf.envelope(res)
    print('\n==', nm, 'E =', round(E))
    for t, e in env.items():
        print(f"{t:3s} {e['Np'][0]:7.0f} {e['Nn'][0]:7.0f} {e['T'][0]:9.0f} {e['M'][0]:9.0f}  {e['M'][1]}")

# Fork reaction with the 700 N applied perpendicular to the steering axis (component along x = 700 cos(90-hta))
hta = g['head_tube_angle']*math.pi/180
perp = np.array([math.sin(hta), 0, math.cos(hta)])
print('\nperp direction', perp, ' x-comp 700 ->', 700*perp[0])
for lab_, vec in (('horizontal 700', np.array([1.0, 0, 0])), ('perpendicular to steering axis 700', perp)):
    res = []
    for lab, f in V:
        for sg in (1, -1):
            m, i = vf.build(g, s, f)
            out, R, u, ix = m.solve({'FA': list(sg*700*vec)+[0, 0, 0]}, FIX)
            res.append((f'{sg}|{lab}', vf.merge(out)))
            if lab == 'base' and sg == 1: print(lab_, 'reactions', {k: np.round(v[:3], 1) for k, v in R.items()})
    env = vf.envelope(res)
    print('==', lab_)
    for t, e in env.items():
        print(f"{t:3s} {e['Np'][0]:7.0f} {e['Nn'][0]:7.0f} {e['T'][0]:9.0f} {e['M'][0]:9.0f}  {e['M'][1]}")
