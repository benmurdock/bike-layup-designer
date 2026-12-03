"""V-001 check 4: Rock West tube conversions, mass/density consistency, and a units sanity check
of the maker's CLT moduli with an independent laminate calc.
Usage: python3 -I v001_rockwest_check.py <path to carbon-tubes.yaml>
Independent CLT: plane-stress A-matrix, equal ply thickness, symmetric not required for A.
Assumed ply props (typical standard-modulus prepreg, my own assumption, not Rock West's):
E1=135 GPa, E2=8.5 GPa, G12=4.6 GPa, nu12=0.30."""
import sys, yaml, math
import numpy as np
IN=25.4; LB=453.6; PSI=0.006894757
def Qbar(th, E1=135e3, E2=8.5e3, G12=4.6e3, n12=0.30):
    n21=n12*E2/E1; d=1-n12*n21
    Q=np.array([[E1/d,n12*E2/d,0],[n12*E2/d,E2/d,0],[0,0,G12]])
    t=math.radians(th); c,s=math.cos(t),math.sin(t)
    T=np.array([[c*c,s*s,2*c*s],[s*s,c*c,-2*c*s],[-c*s,c*s,c*c-s*s]])
    R=np.diag([1,1,2.0]); 
    return np.linalg.inv(T)@Q@R@T@np.linalg.inv(R)
def eff(layup):
    A=sum(Qbar(a) for a in layup)/len(layup)   # per unit thickness
    a=np.linalg.inv(A)
    return 1/a[0,0],1/a[1,1],1/a[2,2]
d=yaml.safe_load(open(sys.argv[1]))
for t in d['tubes']:
    i=t['imperial']; bad=[]
    for k_in,k_mm in (('id_in','id_mm'),('od_in','od_mm'),('wall_in','wall_mm'),('length_in','length_mm')):
        v=i[k_in]*IN
        if abs(v-t[k_mm])>0.0015*max(1,t[k_mm])*0+0.0015: bad.append(f"{k_mm} {t[k_mm]} vs {v:.4f}")
    if abs((t['od_mm']-t['id_mm'])/2-t['wall_mm'])>0.02: bad.append(f"wall vs (OD-ID)/2: {(t['od_mm']-t['id_mm'])/2:.4f}")
    w=i.get('weight_lb')
    if isinstance(w,(int,float)):
        m=w*LB
        if abs(m-t['mass_g'])>0.06: bad.append(f"mass {t['mass_g']} vs {m:.2f}")
        ld=i.get('linear_density_lb_per_ft')
        if ld and abs(ld*i['length_in']/12-w)/w>0.01: bad.append(f"lin.density*L {ld*i['length_in']/12:.3f} vs weight {w}")
        vol=math.pi/4*(i['od_in']**2-i['id_in']**2)*i['length_in']
        print(f"  {t['id']} implied density {w/vol:.4f} lb/in3 = {w*LB/(vol*IN**3/1000):.3f} g/cm3")
    psi=t.get('clt_maker_psi'); mp=t.get('clt_maker_mpa')
    if psi and mp:
        for k in psi:
            if isinstance(psi[k],str) or isinstance(mp[k],str):
                bad.append(f"YAML-TYPE: {k} loads as str ({psi[k]!r}) - PyYAML needs '1.333e+7' or 13330000")
            exp=float(psi[k])*PSI
            if abs(exp-float(mp[k]))>0.5+0.0005*float(mp[k]): bad.append(f"{k}: psi->MPa {exp:.1f} vs {mp[k]}")
    if t['id']=='BM-RWC-45277':
        v=5.984e6*PSI
        if abs(v-t['maker_tensile_modulus_mpa'])>1: bad.append(f"45277 modulus {v:.0f}")
    if t['id']=='BM-RWC-45276':
        v=6.879e6*PSI
        if abs(v-t['maker_tensile_modulus_mpa'])>1: bad.append(f"45276 modulus {v:.0f}")
    lay=t.get('layup')
    line=""
    if lay and all(isinstance(x,(int,float)) for x in lay) and psi:
        ex,ey,gxy=eff([float(x) for x in lay])
        mp={k:float(v) for k,v in mp.items()}
        line=f" | my CLT Ex={ex/1e3:.1f} Ey={ey/1e3:.1f} Gxy={gxy/1e3:.1f} GPa vs maker {mp['Ex']/1e3:.1f}/{mp['Ey']/1e3:.1f}/{mp['Gxy']/1e3:.1f}"
        if len(lay)!=t['n_plies']: bad.append("n_plies mismatch")
    print(("OK   " if not bad else "DIFF ")+t['id'],"; ".join(bad),line)
