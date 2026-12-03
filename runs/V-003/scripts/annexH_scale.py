"""Scale check only: TBIS26 Annex H 3700 N vertical at BB. Fixture boundary conditions are NOT known to the verifier;
two assumptions are run: (a) frame+fork, rear pinned/front roller (like VFAT); (b) rear triangle only: rear axle pinned, BB node supported laterally only (cantilevered rear triangle test is not modelled)."""
import vframe as vf
g,s=vf.load_geo(); res=[]
for lab,f in vf.variants(s):
    m,i=vf.build(g,s,f)
    fixed={'RAC':vf.PIN,'FA':[False,True,True,True,False,True]}
    out,R,u,ix=m.solve({'BB':[0,0,-3700,0,0,0]},fixed)
    res.append((lab,vf.merge(out)))
env=vf.envelope(res)
print('3700 N down at BB, rear pinned/front roller; reactions RA/FA (base):')
for t,e in env.items(): print(t, round(e['Np'][0]),round(e['Nn'][0]),round(e['T'][0]),round(e['M'][0]),e['M'][1])
