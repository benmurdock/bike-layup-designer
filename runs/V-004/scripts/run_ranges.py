"""V-004: fatigue ranges within one physical cycle, fork reaction, impact energy, pedal pairing check."""
import math, itertools, numpy as np
import vframe as vf
g, s = vf.load_geo()
V = vf.variants(s)
EL = {'HT': ['HT'], 'TT': ['TT'], 'DT': ['DT'], 'ST': ['ST'], 'SS': ['SSL', 'SSR'], 'CS': ['CSL', 'CSR']}

def vec(out, el):
    f = out[el]['f']
    return dict(N=f[6], T=f[3], Ma=np.array([f[4], f[5]]), Mb=np.array([f[10], f[11]]))

def rng(states):
    """states: list of out dicts (all for same variant). Returns per-tube (N, T, M) range, max over elements and state pairs."""
    r = {t: [0, 0, 0, 0] for t in EL}
    for t, els in EL.items():
        for el in els:
            vs = [vec(o, el) for o in states]
            for a, b in itertools.combinations(vs, 2):
                r[t][0] = max(r[t][0], abs(a['N'] - b['N']))
                r[t][1] = max(r[t][1], abs(a['T'] - b['T']))
                r[t][2] = max(r[t][2], np.linalg.norm(a['Ma'] - b['Ma']), np.linalg.norm(a['Mb'] - b['Mb']))
                r[t][3] = max(r[t][3], abs(np.linalg.norm(a['Ma']) - np.linalg.norm(b['Ma'])), abs(np.linalg.norm(a['Mb']) - np.linalg.norm(b['Mb'])))
    return r

def zero_out():
    m, i = vf.build(g, s, {})
    # zero state: all-zero end forces
    return {el: dict(f=np.zeros(12)) for el in ['HT','TT','DT','ST','SSL','SSR','CSL','CSR']}

def pedal_out(F, ang, ra, f, side, to):
    m, i = vf.build(g, s, f)
    # replicate case_pedal but return raw out. Re-run internals via monkey: copy of case_pedal
    return _pedal_raw(F, ang, ra, f, side, to)

def _pedal_raw(F, ang, ra_fix, fac, side, tilt_out, L=175.0, q=150.0, tiltdeg=7.5, Rc=75.0, tie_y=50.0):
    d2r = math.pi/180
    m, i = vf.build(g, s, fac)
    sg = +1 if side == 'L' else -1
    th = tiltdeg * d2r
    p = np.array([L*math.cos(ang*d2r), sg*q, -L*math.sin(ang*d2r)])
    lat = math.sin(th) * (1 if tilt_out else -1) * sg
    Fv = F*np.array([0, lat, -math.cos(th)])
    m.node('SP', (0, 0, 0))
    sprs = [('BB', 'SP', d, 1e11 if d < 3 else 1e14) for d in (0, 1, 2, 3, 5)]
    m.node('PED', p); m.rigid('crank', 'SP', 'PED')
    ty = -tie_y
    m.node('ARM', (0, ty, Rc)); m.rigid('arm', 'SP', 'ARM')
    m.node('RODR', (i['ra'][0], ty, i['ra'][2])); m.rigid('rodmount', 'RAC', 'RODR')
    tp = dict(E=2e5, G=8e4, A=100.0, Iy=1e-3, Iz=1e-3, J=1e-3)
    m.beam('ROD', 'ARM', 'RODR', tp)
    fixed = {'FA': [True, True, True, True, False, True]}
    fixed['RAC'] = vf.PIN if ra_fix == 'pin' else [False, False, True, False, False, False]
    out, R, u, ix = m.solve({'PED': list(Fv)+[0, 0, 0]}, fixed, springs=sprs)
    return out

def maxr(rs):
    return {t: [max(r[t][k] for r in rs) for k in range(4)] for t in EL}

def show(name, r):
    print('\n==', name, ' (N range, T range, M range vector-diff, M range |M| diff)')
    for t, v in r.items():
        print(f"{t:3s} {v[0]:8.0f} {v[1]:10.0f} {v[2]:10.0f} {v[3]:10.0f}")

# pedal fatigue ranges: states {0, L, R}, same fixture, same tilt sense
per = {}
for ra in ('pin', 'vert'):
    for to in (True, False):
        rs = []
        for lab, f in V:
            oL = _pedal_raw(1300, 45.0, ra, f, 'L', to); oR = _pedal_raw(1300, 45.0, ra, f, 'R', to)
            rs.append(rng([zero_out(), oL, oR]))
        per[(ra, to)] = maxr(rs)
        show(f'PEDAL 1300 fixture={ra} tilt_out={to} pairing {{0,L,R}}', per[(ra, to)])
# envelope over fixtures (max of per-fixture ranges) -> what a correct DB-PEDAL range is
env = maxr(list(per.values()))
show('PEDAL range envelope over fixtures/tilts (each range formed within one cycle)', env)
# wrong pairing (across all 4 sub-cases and both fixtures) for illustration
rs = []
for lab, f in V:
    sts = [zero_out()] + [_pedal_raw(1300, 45.0, ra, f, sd, to) for ra in ('pin','vert') for sd in 'LR' for to in (True, False)]
    rs.append(rng(sts))
show('PEDAL ranges if all fixtures/tilts mixed (NOT physical)', maxr(rs))

# HFAT / VFAT / FORK-REACTION: fork reaction = fork fatigue +-700 N at front axle, horizontal, fully reversed
def case_h(F, sign, fac):
    m, i = vf.build(g, s, fac)
    fixed = {'RAC': vf.PIN, 'FA': [False, True, True, True, False, True]}
    out, R, u, ix = m.solve({'FA': [sign*F, 0, 0, 0, 0, 0]}, fixed)
    return out
rs = []
for lab, f in V:
    rs.append(rng([case_h(700, 1, f), case_h(700, -1, f)]))
show('FORK-REACTION +-700 N horizontal at front axle (fwd vs rwd range)', maxr(rs))
envs = []
for lab, f in V:
    for sg in (1, -1):
        out = case_h(700, sg, f); envs.append((f'{sg}|{lab}', vf.merge(out)))
e = vf.envelope(envs)
print('FORK-REACTION peaks'); 
for t, x in e.items(): print(t, round(x['Np'][0]), round(x['Nn'][0]), round(x['T'][0]), round(x['M'][0]), x['M'][1])
print('RA/FA reaction at 700 fwd:', {k: np.round(v[:3],1) for k, v in vf.Model.solve.__self__.__class__.__name__ and {}.items()} if False else '')
m, i = vf.build(g, s, {})
out, R, u, ix = m.solve({'FA': [700, 0, 0, 0, 0, 0]}, {'RAC': vf.PIN, 'FA': [False, True, True, True, False, True]})
print('reactions fwd 700', {k: np.round(v[:3], 1) for k, v in R.items()})
