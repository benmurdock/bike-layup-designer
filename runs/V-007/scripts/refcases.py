import sys, math, numpy as np
sys.path.insert(0,'/home/claude/worktrees/V-007/runs/V-007/scripts')
from vref import Qmat, Qbar, eff
p=dict(E1=181000.,E2=10300.,G12=7170.,nu12=0.28,t=1.)
Q=Qmat(p); print('Q',Q[0,0],Q[0,1],Q[1,1],Q[2,2])
Qb=Qbar(Q,60); print('Qbar60',Qb[0,0],Qb[0,1],Qb[1,1],Qb[0,2],Qb[1,2],Qb[2,2])
# invariants (Tsai-Hahn): U1=(3Q11+3Q22+2Q12+4Q66)/8, U4=(Q11+Q22+6Q12-4Q66)/8, U5=(Q11+Q22-2Q12+4Q66)/8
Q11,Q22,Q12,Q66=Q[0,0],Q[1,1],Q[0,1],Q[2,2]
U1=(3*Q11+3*Q22+2*Q12+4*Q66)/8; U4=(Q11+Q22+6*Q12-4*Q66)/8; U5=(Q11+Q22-2*Q12+4*Q66)/8
print('U1,U4,U5',U1,U4,U5,'Eqi',U1*(1-(U4/U1)**2),'Gqi',U5)
e=eff([(Q,a,1) for a in (0,45,-45,90,90,-45,45,0)]); print('QI CLT Ex',e['Ex'],'G',e['Gxy'])
# isotropic torsion & Brazier limits, ny=0.3
E,nu,t,R=70000.,0.3,1.0,20.0
tau=E/(3*math.sqrt(2)*(1-nu**2)**0.75)*(t/R)**1.5
print('author-form tau (via 1/(3sqrt2)): coeff on E(t/D)^1.5 =',tau/(E*(t/(2*R))**1.5), ' T&G 0.716 (AISC paper Eq.29)')
