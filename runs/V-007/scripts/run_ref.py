import json, sys, numpy as np
sys.path.insert(0,'/home/claude/worktrees/V-007/runs/V-007/scripts')
from vref import *
R={}
# ---- 1 CLT: generic textbook ply (Daniel&Ishai AS4/3501-6-like) and library plies
gen = dict(E1=126000.,E2=11000.,G12=6600.,nu12=0.28,t=0.125,rho=1.6e-3)
Qg=Qmat(gen)
def lam(spec):  # spec list of angles inside->out
    return [(Qg,a,gen['t']) for a in spec]
sets = {'[0]8':[0]*8, '[±45]2s':[45,-45,45,-45,-45,45,-45,45], 'QI [0/±45/90]s':[0,45,-45,90,90,-45,45,0]}
R['clt']={}
for k,v in sets.items():
    e=eff(lam(v)); R['clt'][k]=dict(Ex=e['Ex'],Ey=e['Ey'],Gxy=e['Gxy'],nuxy=e['nuxy'],t=e['t'],
        A=e['A'].tolist(),B=np.abs(e['B']).max(),D=e['D'].tolist())
R['clt']['Qbar45_gen']=Qbar(Qg,45).tolist(); R['clt']['Q_gen']=Qg.tolist()
# ---- 2 tube sections for DT and CS, three cases
DT=[['TW',0],['TW',45],['UD',0,3],['TW',45],['TW',0]]
CS=[['TW',0],['TW',45],['UD',0,2],['TW',45],['TW',0]]
R['DT']={}; R['CS']={}
for c in ('low','nom','high'):
    R['DT'][c]=round_section(expand(DT,c),36.0)
    R['CS'][c]=oval_section(expand(CS,c),12.0,24.0)
# ---- 3 strength DT, DB-PEDAL-OVERLOAD, SC-RT, low
w,e=strength_round(expand(DT,'low'),36.0,1500,410000,1050000,1.5)
R['strength_DT']=dict(worst_ratio=w[0],phi_deg=math.degrees(w[1]),ply_index=w[2],mat=w[3],angle=w[4],comp=w[5],e1=w[6],e2=w[7],g12=w[8],
                      MS=1/w[0]-1)
# coarse (4-point) version for the corner-logic check
pts=strength_round.__defaults__
R['tube_t_low']=e['t']
# ---- 4 buckling TT, SS (round) at low case; lengths from requirements
TT=[['TW',0],['TW',45],['UD',0,2],['TW',45],['TW',0]]
SS=[['TW',0],['TW',45],['UD',0],['TW',45],['TW',0]]
R['buck']={}
for name,spec,od,Lg in (('TT',TT,27.0,561.7),('SS',SS,11.0,523.1),('DT',DT,36.0,632.4)):
    R['buck'][name]={c:ortho_buckle(expand(spec,c),od,Lg) for c in ('low','nom','high')}
    ob=R['buck'][name]['low']
    # isotropic equivalent check
    ex=ob['EI_s']
json.dump(R,open('/home/claude/worktrees/V-007/runs/V-007/scripts/vref_results.json','w'),indent=1,default=lambda o: o.tolist() if hasattr(o,'tolist') else str(o))
print(json.dumps(R,indent=1,default=lambda o: o.tolist() if hasattr(o,'tolist') else str(o))[:9000])
