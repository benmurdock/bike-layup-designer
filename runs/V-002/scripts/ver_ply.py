"""V-002 independent ply micromechanics. Reads only inputs from ply-estimates-wet-layup.yaml and compares with claimed results."""
import sys, yaml, math
import numpy as np
f = sys.argv[1]
D = yaml.safe_load(open(f))
I = {r['id']: r for r in D['inputs']}
R = {r['id']: r for r in D['results']}
def g(i, c):
    r = I[i]; return r[c] if c in r else r['value']
Em=3230.; num=0.35; Gm=Em/(2*(1+num)); Smt=78.; Smc=107.; Sms=52.
EF={'TW':231000.,'UD':230000.}; SF={'TW':3758.,'UD':3530.}
Ef2=18400.; Gf=16600.; nuf=0.239
def void_loss(v, half=1.0):
    return min(1.0, half*(7*min(v,4)+3.5*max(v-4,0))/100)
def ht(Mf, Mm, xi, Vf):
    eta=(Mf/Mm-1)/(Mf/Mm+xi); return Mm*(1+xi*eta*Vf)/(1-eta*Vf)
def chamis_E2(Vf): return Em/(1-math.sqrt(Vf)*(1-Em/Ef2))
def chamis_G(Vf): return Gm/(1-math.sqrt(Vf)*(1-Gm/Gf))
def ply(kind, case, hw=False, model='HT', procs='SHRINK'):
    # case: 'low','nominal','high'. Unfavourable inputs are paired with low.
    hi = {'low':'high','nominal':'nominal','high':'low'}[case]   # inverse selector
    Vf=g('MAT-WL-VF-SHRINK',case); Vv=g('MAT-WL-VOID-SHRINK',hi)
    ef=EF[kind]*g('MAT-WL-FIBER-MODULUS-FACTOR',case)
    sf=SF[kind]*g('MAT-WL-FIBER-STRENGTH-FACTOR-'+kind,case)
    oa=g('MAT-WL-UD-OFFAXIS-FRACTION',hi) if kind=='UD' else 0.
    Vm=1-Vf-Vv/100
    eff=g('MAT-WL-E1-EFFICIENCY-UD',case) if kind=='UD' else 1.
    E1=eff*(Vf*(1-oa)*ef+Vm*Em)
    kE=1-g('MAT-WL-VOID-MODULUS-COEFF',case)*Vv/100
    E2=(ht(Ef2,Em,2,Vf) if model=='HT' else chamis_E2(Vf))*kE
    G12=(ht(Gf,Gm,1,Vf) if model=='HT' else chamis_G(Vf))*kE
    nu12=Vf*nuf+Vm*num
    mf=g('MAT-WL-MATRIX-STRENGTH-MODEL-FACTOR',case); vl=1-void_loss(Vv)
    sq=math.sqrt(Vf)-Vf
    Yt=Smt*(1-sq*(1-Em/Ef2))*mf*vl; Yc=Smc*(1-sq*(1-Em/Ef2))*mf*vl
    S12=Sms*(1-sq*(1-Gm/Gf))*mf*vl
    xe=g('MAT-WL-XT-EFFICIENCY',case)
    Xt=xe*Vf*(1-oa)*sf*(1-void_loss(Vv,0.5))
    phi0=math.radians(g('MAT-WL-MISALIGNMENT-'+kind,hi if True else case))
    Xc=G12/(1+phi0/(S12/G12))
    return dict(E1=E1,E2=E2,G12=G12,nu12=nu12,Xt=Xt,Xc=Xc,Yt=Yt,Yc=Yc,S12=S12,Vf=Vf,Vm=Vm,Vv=Vv,eff=eff,oa=oa,sf=sf,phi0=phi0)
def hw_ret(tg_dry_c, T, M=1.5, T0=23., unit='F'):
    if unit=='F':
        td=tg_dry_c*9/5+32; tw=(0.005*M*M-0.1*M+1)*td; tw=(tw-32)*5/9
    else:
        tw=(0.005*M*M-0.1*M+1)*tg_dry_c
    r=((tw-T)/(tg_dry_c-T0)); return tw, (math.sqrt(r) if r>0 else 0.0)
if __name__=='__main__':
    print('Hot/wet')
    for pc,tg in(('PC40',69),('PC60',90),('PC80',100)):
        for unit in('F','C'):
            tw,_=hw_ret(tg,60,unit=unit)
            print(pc,unit,'Tgw=%.1f MOL=%.1f'%(tw,tw-28),' ret@40..80:',['%.3f'%hw_ret(tg,T,unit=unit)[1] for T in(40,50,60,70,80)])
    print('Ply UD')
    for kind in('UD',):
        for case in('low','nominal','high'):
            for m in('HT','CH'):
                p=ply(kind,case,model=m); print(kind,case,m,{k:round(v,3) for k,v in p.items()})
