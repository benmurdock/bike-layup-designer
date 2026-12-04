import sys, json, math
sys.path.insert(0,'/home/claude/worktrees/V-007')
import numpy as np
from calcs.laminate import clt, materials as mats
from calcs.tube import design as dsg, section as sc, buckling as bk, checks as ck, evaluate as ev
R=json.load(open('/home/claude/worktrees/V-007/runs/V-007/scripts/vref_results.json'))
out=[]
def row(i,c,v,tol,note=''):
    d=(v-c)/c if c else 0
    out.append((i,c,v,d,tol,'PASS' if abs(d)<=tol else 'DISCREPANCY',note))
# 1 CLT generic
gen=clt.Ply(E1=126000.,E2=11000.,G12=6600.,nu12=0.28,t=0.125,kind='UD')
sets={'[0]8':[0]*8,'[±45]2s':[45,-45,45,-45,-45,45,-45,45],'QI [0/±45/90]s':[0,45,-45,90,90,-45,45,0]}
for k,v in sets.items():
    lam=clt.laminate([gen]*len(v),v); e=clt.effective(lam)
    for a,b in (('Ex','Ex'),('Ey','Etheta'),('Gxy','Gxtheta'),('nuxy','nu_xtheta')):
        row(f'CLT {k} {a}',R['clt'][k][a],e[b],0.02 if a!='nuxy' else 0.02)
    row(f'CLT {k} A11',np.array(R['clt'][k]['A'])[0,0],lam.A[0,0],1e-9)
    row(f'CLT {k} A66',np.array(R['clt'][k]['A'])[2,2],lam.A[2,2],1e-9)
    row(f'CLT {k} D11',np.array(R['clt'][k]['D'])[0,0],lam.D[0,0],1e-9)
    row(f'CLT {k} D16',np.array(R['clt'][k]['D'])[0,2]+1e-6,lam.D[0,2]+1e-6,1e-3)
row('Qbar45 A?',R['clt']['Qbar45_gen'][0][0],clt.qbar(gen,45)[0,0],1e-9)
row('Qbar45 16',R['clt']['Qbar45_gen'][0][2],clt.qbar(gen,45)[0,2],1e-9,'sign check of Q16')
# 2 sections via engine, SC-RT
des=dsg.load('/home/claude/worktrees/V-007/builds/gravel-01/designs/example-01.yaml')
scn=des['scenario_definitions']['SC-RT']
cmap={'low':'low','nom':'nominal','high':'high'}
eng={}
for tube,key in (('DT','DT'),('CS','CS'),('TT','TT'),('SS','SS')):
    td=des['tubes'][tube]
    for c in ('low','nom','high'):
        pl=[ev.make_ply(des['materials'],m,scn,cmap[c]) for m,_ in td['plies_expanded']]
        s=sc.build_section(td['mandrel'],pl,[a for _,a in td['plies_expanded']])
        eng[(tube,c)]=(s,pl)
        if tube in('DT','CS'):
            r=R[tube][c]
            tag=f'{tube} {c}'
            sm=s.stiffness_detail['smeared']; pw=s.stiffness_detail['plywise']
            row(tag+' wall t',r['t'],s.t,1e-6)
            row(tag+' Ex',r['Ex'],s.eff['Ex'],0.02); row(tag+' Gxt',r['Gxy'],s.eff['Gxtheta'],0.02)
            row(tag+' mass g/mm',r['mass_per_mm'],s.mass_per_mm,0.02)
            if tube=='DT':
                row(tag+' EI smeared',r['EI_s'],sm['EIy'],0.02); row(tag+' GJ smeared',r['GJ_s'],sm['GJ'],0.02); row(tag+' EA smeared',r['EA_s'],sm['EA'],0.02)
                row(tag+' EI plywise (vs my Qred)',r['EI_p_Qred'],pw['EIy'],0.02,'different ply-by-ply definition; mine hoop-free Qxx*')
                row(tag+' EI plywise (vs my Q11)',r['EI_p_Q11'],pw['EIy'],0.02)
                row(tag+' GJ plywise',r['GJ_p'],pw['GJ'],0.02); row(tag+' EA plywise (vs Qred)',r['EA_p_Qred'],pw['EA'],0.02)
            else:
                row(tag+' EI vert smeared',r['EI_vert'],sm['EIy'],0.02,'long axis vertical'); row(tag+' EI lat smeared',r['EI_lat'],sm['EIz'],0.02)
                row(tag+' GJ smeared (Bredt)',r['GJ'],sm['GJ'],0.02); row(tag+' EA smeared',r['EA'],sm['EA'],0.02)
                row(tag+' Iy area-I',r['Ix'],s.Iy,0.02)
                print(tag,'plywise',pw)
# 4 buckling
KD=dict(phi_div=16,axial_c=0.901,bending_c=0.731,torsion=0.67)
for tube,L in (('TT',561.7),('SS',523.1),('DT',632.4)):
    for c in ('low','nom','high'):
        s,_=eng[(tube,c)]; r=R['buck'][tube][c]; tag=f'{tube} {c}'
        cap=ck.stability_capacities(s,L,KD)
        row(tag+' Ncr(kd)',r['Pcr'],cap['Ncr'],0.05,'Ncr eng uses mid R & min-of-modes (n>=4)')
        row(tag+' Mcr(kd)',r['Mcr'],cap['Mcr'],0.05)
        row(tag+' Brazier(kd)',r['M_brazier']*r['gb'],cap['M_brazier'],0.05)
        row(tag+' Euler',r['Pe'],cap['P_euler'],0.02,'pinned K=1; EI min of smeared/plywise')
        print(tag,'R/t',cap['R_over_t'],'mode',cap['classical_mode'],'Tcr',cap['Tcr'])
for o in out: print(f'{o[0]:42s} claimed(eng)? ref={o[1]:.6g} eng={o[2]:.6g} diff={o[3]*100:+.2f}% tol={o[4]*100:g}% {o[5]} {o[6]}')
json.dump(out,open('/home/claude/worktrees/V-007/runs/V-007/scripts/compare_out.json','w'),default=float,indent=0)
