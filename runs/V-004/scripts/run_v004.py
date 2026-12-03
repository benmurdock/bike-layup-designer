"""V-004 independent tube loads for the new cases. Extends V-003 vframe.py (own model).
Units N, mm, N*mm."""
import math, json, numpy as np
import vframe as vf
g, s = vf.load_geo()
V = vf.variants(s)
TUBES = ('HT', 'TT', 'DT', 'ST', 'SS', 'CS')

def show(name, res):
    env = vf.envelope(res)
    print('\n==', name)
    print('tube   N+     N-     |T|      M     driver')
    for t, e in env.items():
        print(f"{t:3s} {e['Np'][0]:7.0f} {e['Nn'][0]:7.0f} {e['T'][0]:9.0f} {e['M'][0]:9.0f}  {e['M'][1]}")
    return env

# ---- DB-REAR-TRI: rear axle pinned (free rotation), front axle roller, 3700 N down at BB
res = []
for lab, f in V:
    m, i = vf.build(g, s, f)
    fixed = {'RAC': vf.PIN, 'FA': [False, True, True, True, False, True]}
    out, R, u, ix = m.solve({'BB': [0, 0, -3700, 0, 0, 0]}, fixed)
    res.append((lab, vf.merge(out)))
    if lab == 'base': print('REAR-TRI reactions', {k: np.round(v[:3], 1) for k, v in R.items()})
show('DB-REAR-TRI 3700 N', res)
# alternative: front axle restrained vertical only (no lateral/ torsion) -- same? and front roller with ry/rz free
res = []
for lab, f in V:
    m, i = vf.build(g, s, f)
    fixed = {'RAC': vf.PIN, 'FA': [False, False, True, False, False, False]}
    # need lateral stability: pin BB laterally with tiny soft support instead
    out, R, u, ix = m.solve({'BB': [0, 0, -3700, 0, 0, 0]}, fixed)
    res.append((lab, vf.merge(out)))
show('DB-REAR-TRI alt FA vertical only (symmetric load -> same)', res)

# ---- pedal cases
def pedal_states(F, ang, rafix):
    """returns {variant: {(side,tilt): merged}} """
    d = {}
    for lab, f in V:
        for side in 'LR':
            for to in (True, False):
                r, R = vf.case_pedal(g, s, f, F, side, to, ang=ang, ra_fix=rafix)
                d[(lab, side, to)] = (r, R)
    return d

def env_of(states):
    return vf.envelope([(f"{k[1]}/{'out' if k[2] else 'in'}|{k[0]}", v[0]) for k, v in states.items()])

def pr(name, env):
    print('\n==', name)
    for t, e in env.items():
        print(f"{t:3s} {e['Np'][0]:7.0f} {e['Nn'][0]:7.0f} {e['T'][0]:9.0f} {e['M'][0]:9.0f}  {e['M'][1]}")

allst = {}
for F, ang, nm in ((1300, 45.0, 'PEDAL'), (2500, 26.0, 'OVL26'), (2500, 45.0, 'OVL45')):
    for rafix in ('pin', 'vert'):
        st = pedal_states(F, ang, rafix)
        allst[(nm, rafix)] = st
        pr(f'{nm} F={F} ang={ang} ra={rafix}', env_of(st))
        r0, R0 = st[('base', 'L', True)]
        print(' tie rod N', round(r0['ROD']['N'], 1), 'reactions', {k: np.round(v[:3], 1) for k, v in R0.items()})

# combined envelopes
def comb(*keys):
    res = []
    for k in keys:
        for kk, v in allst[k].items():
            res.append((f"{k}|{kk}", v[0]))
    return vf.envelope(res)
pr('DB-PEDAL (fatigue) both readings', comb(('PEDAL', 'pin'), ('PEDAL', 'vert')))
pr('DB-PEDAL-OVERLOAD (26+45, both readings)', comb(('OVL26', 'pin'), ('OVL26', 'vert'), ('OVL45', 'pin'), ('OVL45', 'vert')))
pr('  OVL 26 only', comb(('OVL26', 'pin'), ('OVL26', 'vert')))
pr('  OVL 45 only', comb(('OVL45', 'pin'), ('OVL45', 'vert')))
pr('  OVL both angles, pinned only', comb(('OVL26', 'pin'), ('OVL45', 'pin')))
pr('  OVL both angles, link only', comb(('OVL26', 'vert'), ('OVL45', 'vert')))

# ---- fatigue ranges: within one fixture (rafix) and one tilt sense, states {0, L, R}
def end_forces(F, ang, rafix, lab, f, side, to):
    pass
