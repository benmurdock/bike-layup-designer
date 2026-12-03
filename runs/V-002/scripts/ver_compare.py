"""Compare own ply model (ver_ply) with claimed results. Usage: ver_compare.py <yaml>"""
import sys, math, yaml
sys.path.insert(0, '/home/claude/worktrees/V-002/runs/V-002/scripts')
import ver_ply as V
Rres = V.R
def nu_f(Vf, num): return Vf*V.nuf+(1-Vf)*num
def run(kind, case, hw, model='HT', ret=None, retxc=True):
    r = ret if hw else 1.0
    Em0, Gm0 = V.Em, V.Gm
    V.Em = Em0*r; V.Gm = Gm0*r
    sm = (V.Smt, V.Smc, V.Sms)
    V.Smt, V.Smc, V.Sms = [s*r for s in sm]
    p = V.ply(kind, case, model=model)
    V.Em, V.Gm = Em0, Gm0; V.Smt, V.Smc, V.Sms = sm
    return p
def twill(case, hw, model='HT', ret=None):
    p = run('TW', case, hw, model, ret)
    hi = {'low':'high','nominal':'nominal','high':'low'}[case]
    cm = V.g('MAT-WL-CRIMP-MODULUS-TW', case)
    ct = V.g('MAT-WL-CRIMP-TENSION-TW', case)
    cc = V.g('MAT-WL-CRIMP-COMPRESSION-TW', case)
    E1, E2 = p['E1'], p['E2']
    nu12 = nu_f(p['Vf'], 0.35)
    nu21 = nu12*E2/E1
    d = 1-nu12*nu21
    Q11, Q22, Q12 = E1/d, E2/d, nu12*E2/d
    A11 = (Q11+Q22)/2; Ex = (A11**2-Q12**2)/A11*cm
    out = dict(E1=Ex, E2=Ex)
    out['G12'] = p['G12']
    # twill strengths: fibre-direction (sub-ply) strength * 0.5 fibre share? try variants
    out['Xt_sub'] = p['Xt']; out['Xc_sub'] = p['Xc']
    out['Yt'] = p['Yt']; out['S12'] = p['S12']
    return out, p

def claimed(kind, hw, k):
    r = Rres['MAT-PLY-%s-ST-%s-%s' % (kind, 'HW' if hw else 'RTD', k)]
    return [r['low'], r['nominal'], r['high']]
def tw_full(case, hw, ret=0.474):
    o, p = twill(case, hw, ret=ret)
    ct = V.g('MAT-WL-CRIMP-TENSION-TW', case); cc = V.g('MAT-WL-CRIMP-COMPRESSION-TW', case)
    # Twill strength: fibre-direction strength of sub-ply x crimp (no 0.5 fibre-share: fabric 'Xt' per tow direction treated at laminate level)
    sh = 0.5*(1+p['E2']/p['E1'])   # strain-compatible cross-ply: 0 ply fails at its strength, 90 ply carries E2*eps
    o['XT'] = p['Xt']*ct*sh; o['XC'] = p['Xc']*cc*sh
    o['XT_a'] = p['Xt']*ct          # sub-ply strength x crimp, as a per-direction fabric strength
    o['XT_b'] = p['Xt']*ct*0.5      # fibre-share halved
    o['XC_a'] = p['Xc']*cc
    
    return o

import json
def cmp(tag, claimed_v, mine_v, tol):
    d = (mine_v-claimed_v)/claimed_v*100
    return dict(item=tag, claimed=claimed_v, mine=round(mine_v,4), diff_pct=round(d,2), tol=tol, ok=abs(d)<=tol)
if __name__ == '__main__':
    rows = []
    cases = ('low','nominal','high')
    for kind in ('TW','UD'):
        for hw in (False, True):
            for case_i, case in enumerate(cases):
                if kind == 'TW':
                    o = tw_full(case, hw); p = None
                    mine = dict(E1=o['E1'], E2=o['E2'], G12=o['G12'], XT=o['XT'], XC=o['XC'], YT=o['XT'], YC=o['XC'], S12=o['S12'])
                else:
                    p = run('UD', case, hw, ret=0.474)
                    mine = dict(E1=p['E1'], E2=p['E2'], G12=p['G12'], XT=p['Xt'], XC=p['Xc'], YT=p['Yt'], YC=p['Yc'], S12=p['S12'])
                for k, v in mine.items():
                    cl = claimed(kind, hw, k)[case_i]
                    tol = 2 if k in ('E1','E2','G12') else 5
                    rows.append(cmp('MAT-PLY-%s-ST-%s-%s/%s' % (kind, 'HW' if hw else 'RTD', k, case), cl, v, tol))
    bad = [r for r in rows if not r['ok']]
    print(len(rows), 'rows;', len(bad), 'outside tolerance')
    for r in rows: print(('  ' if r['ok'] else '!!'), r['item'], r['claimed'], r['mine'], r['diff_pct'])
