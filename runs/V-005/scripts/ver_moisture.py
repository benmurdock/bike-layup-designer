"""Independent moisture / wet-Tg / retention (V-005). Chamis: Tgw/Tgd = 0.005 M^2 - 0.10 M + 1 evaluated in degF (as the claim states);
retention = sqrt((Tgw - T)/(Tgd - T0)) (consistent units, ratio of differences => same in C or F differences)."""
import numpy as np
from scipy.optimize import brentq
f2c=lambda f:(f-32)/1.8; c2f=lambda c:c*1.8+32
def tgw(tgd_c,M,units='F'):
    r=0.005*M*M-0.10*M+1
    return f2c(c2f(tgd_c)*r) if units=='F' else tgd_c*r
def ret(tgd,M,T,T0=23.0):
    d=tgw(tgd,M)-T
    return 0.0 if d<=0 else float(np.sqrt(d/(tgd-T0)))
mol=lambda tgd,M: tgw(tgd,M)-28
if __name__=='__main__':
    print("moisture at 85%RH, Henry:", {n:round(m*0.85,3) for n,m in dict(Hassanpour=4.496,Gibhardt=3.0,LeGuen=2.7).items()})
    b=np.log(1.7/1.0)/np.log(0.75/0.5); print("LeGuen exponent",round(b,3),"M85 via power law",round(1.7*(0.85/0.75)**b,2))
    print("Gibhardt Chamis check (dry 89.4, M3.0):",round(tgw(89.4,3.0),2),"measured 61.5-66.7")
    print("Hassanpour slope: Chamis implied slope at LB2 M=3.9:",round((100-tgw(100,3.9))/3.9,2),"C/%")
    for M,name in [(3.9,'design'),(2.6,'nominal'),(1.5,'R-001'),(1.0,'1.0')]:
        print(name,M,"Tgw",round(tgw(100,M),2),"(C-units variant",round(tgw(100,M,'C'),2),") MOL",round(mol(100,M),2),
          "ret@",{T:round(ret(100,M,T),3) for T in (30,40,45,50,55,60,65,70)},
          "T(ret=.5)",round(brentq(lambda T:ret(100,M,T)-0.5,23,tgw(100,M)-1e-9),1),
          "margin survival70:",round(tgw(100,M)-70,2))
    print("Alt linear slope wet Tg at M=3.9/2.6 (slopes 4.4,6.95,9.7,20):",{s:(round(100-s*3.9,1),round(100-s*2.6,1)) for s in (4.4,6.95,9.7,20)})
    # largest moisture for which MOL >= T
    for T in (45,50,55,60,65,70):
        M=brentq(lambda M:mol(100,M)-T,0,5) if mol(100,5)<T else None
        print("max M (resin %) with Tgw-28>=",T,":",None if M is None else round(M,2))
    for T in (60,70):
        M=brentq(lambda M:tgw(100,M)-T,0,8); print("M at which Tgw =",T,":",round(M,2))
    # flat plate Davis-Sakata
    sys_path=None
