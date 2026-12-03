import vframe as vf
g,s=vf.load_geo(); res=[]
for lab,f in vf.variants(s):
    r,R=vf.case_horizontal(g,s,f,2000,-1); res.append(('rearward|'+lab,r))
env=vf.envelope(res)
print('R-FORK-CURB (2000 N rearward at front axle, ISO horizontal rig)')
for t,e in env.items(): print(t, round(e['Np'][0]), round(e['Nn'][0]), round(e['T'][0]), round(e['M'][0]), e['M'][1])
