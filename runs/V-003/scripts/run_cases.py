import vframe as vf, numpy as np, json, sys
g,s = vf.load_geo()
V = vf.variants(s)
def show(name, res, R=None):
    env = vf.envelope(res)
    print('\n==',name)
    print('tube  N+   N-   |T|   M   drivers')
    for t,e in env.items():
        print(f"{t:3s} {e['Np'][0]:7.0f} {e['Nn'][0]:7.0f} {e['T'][0]:8.0f} {e['M'][0]:8.0f}  {e['M'][1]}")
    return env
out = {}
# HFAT
res=[]
for lab,f in V:
    for nm,F,sg in (('forward',1250,1),('rearward',650,-1)):
        r,R = vf.case_horizontal(g,s,f,F,sg); res.append((nm+'|'+lab,r))
out['HFAT']=show('DB-HFAT',res)
r,R = vf.case_horizontal(g,s,{},1250,1); print('HFAT fwd reactions', {k:np.round(v[:3],1) for k,v in R.items()})
r,R = vf.case_horizontal(g,s,{},650,-1); print('HFAT rwd reactions', {k:np.round(v[:3],1) for k,v in R.items()})
# VFAT
res=[]
for lab,f in V:
    r,R = vf.case_vertical_point(g,s,f,1300,vf.vfat_point()); res.append(('down|'+lab,r))
out['VFAT']=show('DB-VFAT',res); print('VFAT reactions',{k:np.round(v[:3],1) for k,v in R.items()})
res=[]
for lab,f in V:
    r,R = vf.case_vertical_point(g,s,f,1500,vf.saddle_point()); res.append(('down|'+lab,r))
out['SADDLE']=show('R-SADDLE',res); print('SADDLE reactions',{k:np.round(v[:3],1) for k,v in R.items()})
for rafix in ('pin','vert'):
    res=[]
    for lab,f in V:
        for side in 'LR':
            for to in (True,False):
                r,R = vf.case_pedal(g,s,f,1300,side,to,ra_fix=rafix); res.append((f"{side}/{'out' if to else 'in'}|{lab}",r))
    out['PEDAL_'+rafix]=show('DB-PEDAL ra='+rafix,res)
    r,R = vf.case_pedal(g,s,{},1300,'L',True,ra_fix=rafix); print({k:np.round(v[:3],1) for k,v in R.items()}, 'rod N',r['ROD']['N'])
