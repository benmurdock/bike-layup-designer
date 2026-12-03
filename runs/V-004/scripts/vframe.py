"""Independent 3D frame model for V-003 (written from scratch by the verifier).

Units N, mm, MPa. Euler-Bernoulli beams, 6 DOF/node, rigid-jointed tube ends.
Geometry and model sections are read from the staged placeholder-geometry.yaml.
Axes: X forward, Y left, Z up, origin at BB centre.
"""
import math, itertools, sys
import numpy as np
import yaml

GEO = '/home/claude/worktrees/V-004/builds/gravel-01/requirements/placeholder-geometry.yaml'
d2r = math.pi / 180.0


def load_geo():
    y = yaml.safe_load(open(GEO))
    g = {k: v['value'] for k, v in y['geometry'].items()}
    return g, y['model_sections']


def beam_K(L, E, G, A, Iy, Iz, J):
    k = np.zeros((12, 12))
    EA = E * A / L
    k[0, 0] = k[6, 6] = EA; k[0, 6] = k[6, 0] = -EA
    GJ = G * J / L
    k[3, 3] = k[9, 9] = GJ; k[3, 9] = k[9, 3] = -GJ
    # bending in local xy plane (about z): dofs v(1,7), thz(5,11)
    a = E * Iz / L ** 3
    idx = [1, 5, 7, 11]
    m = a * np.array([[12, 6 * L, -12, 6 * L], [6 * L, 4 * L * L, -6 * L, 2 * L * L],
                      [-12, -6 * L, 12, -6 * L], [6 * L, 2 * L * L, -6 * L, 4 * L * L]])
    for i in range(4):
        for j in range(4):
            k[idx[i], idx[j]] += m[i, j]
    # bending in local xz plane (about y): w(2,8), thy(4,10); sign flips on coupling
    a = E * Iy / L ** 3
    idx = [2, 4, 8, 10]
    m = a * np.array([[12, -6 * L, -12, -6 * L], [-6 * L, 4 * L * L, 6 * L, 2 * L * L],
                      [-12, 6 * L, 12, 6 * L], [-6 * L, 2 * L * L, 6 * L, 4 * L * L]])
    for i in range(4):
        for j in range(4):
            k[idx[i], idx[j]] += m[i, j]
    return k


def rot(p, q):
    ex = q - p; L = np.linalg.norm(ex); ex = ex / L
    ref = np.array([0, 0, 1.0]) if abs(ex[2]) < 0.99 else np.array([0, 1.0, 0])
    ey = np.cross(ref, ex); ey /= np.linalg.norm(ey)
    ez = np.cross(ex, ey)
    R = np.array([ex, ey, ez])
    T = np.zeros((12, 12))
    for i in range(4):
        T[3 * i:3 * i + 3, 3 * i:3 * i + 3] = R
    return L, T


def tube_props(sec):
    od = sec['od']['value']; t = sec['wall']['value']
    di = od - 2 * t
    A = math.pi / 4 * (od ** 2 - di ** 2)
    I = math.pi / 64 * (od ** 4 - di ** 4)
    return dict(E=sec['E']['value'], G=sec['G']['value'], A=A, Iy=I, Iz=I, J=2 * I)


class Model:
    def __init__(self):
        self.nodes = {}
        self.elems = []   # (name, n1, n2, props)
        self.rigid_props = None

    def node(self, name, xyz):
        self.nodes[name] = np.array(xyz, float)

    def beam(self, name, n1, n2, props):
        self.elems.append((name, n1, n2, props))

    def rigid(self, name, n1, n2):
        self.elems.append((name, n1, n2, self.rigid_props))

    def solve(self, loads, fixed, springs=None):
        """loads: {node: [Fx,Fy,Fz,Mx,My,Mz]}; fixed: {node: [bool x6]}"""
        names = list(self.nodes)
        ix = {n: i for i, n in enumerate(names)}
        N = 6 * len(names)
        K = np.zeros((N, N))
        data = []
        for name, a, b, p in self.elems:
            L, T = rot(self.nodes[a], self.nodes[b])
            kl = beam_K(L, p['E'], p['G'], p['A'], p['Iy'], p['Iz'], p['J'])
            kg = T.T @ kl @ T
            dofs = list(range(6 * ix[a], 6 * ix[a] + 6)) + list(range(6 * ix[b], 6 * ix[b] + 6))
            K[np.ix_(dofs, dofs)] += kg
            data.append((name, dofs, kl, T))
        for (na, nb, dof, kk) in (springs or []):
            ia, ib = 6 * ix[na] + dof, 6 * ix[nb] + dof
            K[ia, ia] += kk; K[ib, ib] += kk; K[ia, ib] -= kk; K[ib, ia] -= kk
        F = np.zeros(N)
        for n, f in loads.items():
            F[6 * ix[n]:6 * ix[n] + 6] += f
        fix = np.zeros(N, bool)
        for n, fl in fixed.items():
            for k, v in enumerate(fl):
                if v: fix[6 * ix[n] + k] = True
        free = ~fix
        u = np.zeros(N)
        u[free] = np.linalg.solve(K[np.ix_(free, free)], F[free])
        R = K @ u - F
        out = {}
        for name, dofs, kl, T in data:
            f = kl @ (T @ u[dofs])   # local end forces on element
            out[name] = dict(N=f[6], T=abs(f[3]),
                             M=max(math.hypot(f[4], f[5]), math.hypot(f[10], f[11])), f=f)
        react = {n: R[6 * ix[n]:6 * ix[n] + 6] for n in fixed}
        return out, react, u, ix


def build(g, secs, fac=None, tie=False):
    fac = fac or {}
    m = Model()
    props = {}
    for k, s in secs.items():
        if 'od' in s:
            p = tube_props(s); f = fac.get(k, 1.0)
            for key in ('E', 'G'): p[key] *= f
            props[k] = p
    big = 1e3 * max(p['E'] * p['Iy'] for p in props.values()) / 1.0
    m.rigid_props = dict(E=1e6, G=1e6, A=1e4, Iy=1e6 * 0 + 1e4, Iz=1e4, J=2e4)
    # rigid: EI = 1e10 N mm^2 ... tubes ~ 50000*(2e4..5e4)=1e9-3e9; use bigger
    m.rigid_props = dict(E=5e6, G=5e6, A=1e4, Iy=1e4, Iz=1e4, J=2e4)   # EI=5e10, ~20x DT
    # (checked in test: increasing 10x changes loads < 0.5 %)
    sta, hta = g['seat_tube_angle'] * d2r, g['head_tube_angle'] * d2r
    xr = -math.sqrt(g['chainstay_length'] ** 2 - g['bb_drop'] ** 2); zr = g['bb_drop']
    st_top = np.array([-g['seat_tube_length'] * math.cos(sta), 0, g['seat_tube_length'] * math.sin(sta)])
    ht_top = np.array([g['reach'], 0, g['stack']])
    dax = np.array([math.cos(hta), 0, -math.sin(hta)])   # steering axis direction downward
    ht_bot = ht_top + g['head_tube_length'] * dax
    crown = ht_bot + g['lower_headset_stack'] * dax
    perp = np.array([math.sin(hta), 0, math.cos(hta)])   # forward-up perpendicular
    fa = crown + g['fork_axle_to_crown'] * dax + g['fork_offset'] * perp
    half = g['bb_shell_width'] / 2; hs = g['rear_hub_spacing'] / 2
    m.node('BB', (0, 0, 0)); m.node('BBL', (0, half, 0)); m.node('BBR', (0, -half, 0))
    m.node('STT', st_top); m.node('HTT', ht_top); m.node('HTB', ht_bot); m.node('FA', fa)
    m.node('RAC', (xr, 0, zr)); m.node('RAL', (xr, hs, zr)); m.node('RAR', (xr, -hs, zr))
    m.rigid('bbL', 'BB', 'BBL'); m.rigid('bbR', 'BB', 'BBR')
    m.rigid('axL', 'RAC', 'RAL'); m.rigid('axR', 'RAC', 'RAR')
    m.rigid('fork', 'HTB', 'FA')
    m.beam('HT', 'HTB', 'HTT', props['HT'])
    m.beam('TT', 'HTT', 'STT', props['TT'])
    m.beam('DT', 'HTB', 'BB', props['DT'])
    m.beam('ST', 'BB', 'STT', props['ST'])
    m.beam('CSL', 'BBL', 'RAL', props['CS']); m.beam('CSR', 'BBR', 'RAR', props['CS'])
    m.beam('SSL', 'STT', 'RAL', props['SS']); m.beam('SSR', 'STT', 'RAR', props['SS'])
    info = dict(st_top=st_top, ht_top=ht_top, ht_bot=ht_bot, fa=fa, ra=np.array([xr, 0, zr]), sta=sta,
                useat=np.array([-math.cos(sta), 0, math.sin(sta)]))
    return m, info


def geom_checks(g):
    m, i = build(g, load_geo()[1])
    return i


def merge(out):
    r = {}
    for t in ('HT', 'TT', 'DT', 'ST'):
        r[t] = out[t]
    for t in ('CS', 'SS'):
        a, b = out[t + 'L'], out[t + 'R']
        r[t] = dict(N=a['N'] if abs(a['N']) >= abs(b['N']) else b['N'], T=max(a['T'], b['T']), M=max(a['M'], b['M']), Ns=[a['N'], b['N']])
    return r


ALL = [True] * 6
PIN = [True, True, True, False, False, False]


def case_horizontal(g, secs, fac, F, sign):
    """sign +1 = front axle pulled forward (tension), -1 = pushed rearward."""
    m, i = build(g, secs, fac)
    fixed = {'RAC': PIN, 'FA': [False, True, True, True, False, True]}
    loads = {'FA': [sign * F, 0, 0, 0, 0, 0]}
    out, R, u, ix = m.solve(loads, fixed)
    return merge(out), R


def case_vertical_point(g, secs, fac, F, point_fn):
    m, i = build(g, secs, fac)
    P = point_fn(i)
    m.node('LP', P); m.rigid('post', 'STT', 'LP')
    fixed = {'RAC': PIN, 'FA': [False, True, True, True, False, True]}
    loads = {'LP': [0, 0, -F, 0, 0, 0]}
    out, R, u, ix = m.solve(loads, fixed)
    return merge(out), R


def vfat_point(h3=250.0, off=70.0):
    return lambda i: i['st_top'] + h3 * i['useat'] + np.array([-off, 0, 0])


def saddle_point(ext=180.0):
    return lambda i: i['st_top'] + ext * i['useat']


def case_pedal(g, secs, fac, F, side, tilt_out, L=175.0, ang=45.0, q=150.0, tiltdeg=7.5,
               Rc=75.0, tie_y=50.0, ra_fix='pin', tie_side='drive'):
    m, i = build(g, secs, fac)
    s = +1 if side == 'L' else -1
    th = tiltdeg * d2r
    # pedal point and force
    p = np.array([L * math.cos(ang * d2r), s * q, -L * math.sin(ang * d2r)])
    lat = math.sin(th) * (1 if tilt_out else -1) * s
    Fv = F * np.array([0, lat, -math.cos(th)])
    m.node('SP', (0, 0, 0))      # spindle: tied to BB except rotation about Y (free to turn)
    sprs = [('BB', 'SP', d, 1e11 if d < 3 else 1e14) for d in (0, 1, 2, 3, 5)]
    m.node('PED', p); m.rigid('crank', 'SP', 'PED')
    # tie rod: arm tip above BB at drive side (right = -y), rod to rear axle at same lateral offset
    ty = -tie_y if tie_side == 'drive' else tie_y
    m.node('ARM', (0, ty, Rc)); m.rigid('arm', 'SP', 'ARM')
    m.node('RODR', (i['ra'][0], ty, i['ra'][2])); m.rigid('rodmount', 'RAC', 'RODR')
    tp = dict(E=2e5, G=8e4, A=100.0, Iy=1e-3, Iz=1e-3, J=1e-3)   # rod: axial only
    # rod as a truss-like beam with tiny bending stiffness, pinned effect negligible
    m.beam('ROD', 'ARM', 'RODR', tp)
    fixed = {'FA': [True, True, True, True, False, True]}
    if ra_fix == 'pin':
        fixed['RAC'] = PIN
    else:
        fixed['RAC'] = [False, False, True, False, False, False]
    out, R, u, ix = m.solve({'PED': list(Fv) + [0, 0, 0]}, fixed, springs=sprs)
    r = merge(out)
    r['ROD'] = out['ROD']
    return r, R


def variants(secs):
    keys = ['HT', 'TT', 'DT', 'ST', 'SS', 'CS']
    v = [('base', {})]
    for k in keys:
        for f in (0.5, 2.0):
            v.append((f'{k}x{f}', {k: f}))
    return v


def envelope(results):
    """results: list of (label, merged dict). Return per tube Npos, Nneg, T, M with drivers."""
    env = {}
    for t in ('HT', 'TT', 'DT', 'ST', 'SS', 'CS'):
        e = dict(Np=(0, ''), Nn=(0, ''), T=(0, ''), M=(0, ''))
        for lab, r in results:
            x = r[t]
            for nn in x.get('Ns', [x['N']]):
                if nn > e['Np'][0]: e['Np'] = (nn, lab)
                if -nn > e['Nn'][0]: e['Nn'] = (-nn, lab)
            if x['T'] > e['T'][0]: e['T'] = (x['T'], lab)
            if x['M'] > e['M'][0]: e['M'] = (x['M'], lab)
        env[t] = e
    return env
