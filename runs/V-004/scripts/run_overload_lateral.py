"""V-004: DB-PEDAL-OVERLOAD under the reading found in the POLE source: single-sided 2500 N static at a LATERAL angle of 26 deg
to a dummy crank at the 6 o'clock position (crank vertical, pointing down). Tilt = 26 deg from vertical in the lateral direction (in or out).
Reuses vframe.case_pedal with ang=90 (crank straight down) and tiltdeg=26."""
import numpy as np
import vframe as vf
g, s = vf.load_geo()
V = vf.variants(s)
def run(ang, tilt, rafixes=('pin', 'vert'), F=2500):
    res = []
    for ra in rafixes:
        for lab, f in V:
            for side in 'LR':
                for to in (True, False):
                    r, R = vf.case_pedal(g, s, f, F, side, to, ang=ang, tiltdeg=tilt, ra_fix=ra)
                    res.append((f"{ra}/{side}/{'out' if to else 'in'}|{lab}", r))
    return vf.envelope(res)
def pr(n, env):
    print('\n==', n)
    for t, e in env.items():
        print(f"{t:3s} {e['Np'][0]:7.0f} {e['Nn'][0]:7.0f} {e['T'][0]:9.0f} {e['M'][0]:9.0f}  {e['M'][1]}")
e_lat = run(90.0, 26.0); pr('6 o clock, lateral 26 deg, 2500 N, both rear readings', e_lat)
pr('6 o clock, lateral 26, pinned only', run(90.0, 26.0, ('pin',)))
pr('6 o clock, lateral 26, link only', run(90.0, 26.0, ('vert',)))
claimed = {'HT': (0, 417, 195372, 275082), 'TT': (0, 1624, 126269, 221422), 'DT': (2257, 0, 276433, 488107),
           'ST': (1792, 0, 102715, 271934), 'SS': (0, 2031, 4517, 44580), 'CS': (658, 4856, 43997, 90911)}
print('\nratio mine(lateral reading)/claimed overload envelope  [N+, N-, T, M]')
for t, e in e_lat.items():
    mine = (e['Np'][0], e['Nn'][0], e['T'][0], e['M'][0])
    print(t, [round(a/b, 2) if b > 0 else None for a, b in zip(mine, claimed[t])])
