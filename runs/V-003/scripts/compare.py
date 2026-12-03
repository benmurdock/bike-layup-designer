import re, vframe as vf
g,s=vf.load_geo(); V=vf.variants(s)
CL='/home/claude/worktrees/V-003/runs/V-003/claimed-results.md'
txt=open(CL).read()
def claimed(title):
    i=txt.index('**'+title)
    blk=txt[i:].split('\n\n')
    rows={}
    j=txt.index('**',txt.index('**',i+3)+2)
    for l in txt[i:j].split('\n'):
        m=re.match(r'\| (HT|TT|DT|ST|SS|CS) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \|',l)
        if m: rows[m.group(1)]=[int(x) for x in m.groups()[1:]]
    return rows
def mine(kind):
    res=[]
    for lab,f in V:
        if kind=='HFAT':
            for nm,F,sg in (('fwd',1250,1),('rwd',650,-1)):
                res.append((nm+lab,vf.case_horizontal(g,s,f,F,sg)[0]))
        elif kind=='VFAT': res.append((lab,vf.case_vertical_point(g,s,f,1300,vf.vfat_point())[0]))
        elif kind=='SADDLE': res.append((lab,vf.case_vertical_point(g,s,f,1500,vf.saddle_point())[0]))
        elif kind=='FORK': res.append((lab,vf.case_horizontal(g,s,f,2000,-1)[0]))
        elif kind in('PEDAL','PEDALPIN'):
            for side in 'LR':
                for to in (True,False):
                    res.append((lab,vf.case_pedal(g,s,f,1300,side,to,ra_fix='vert' if kind=='PEDAL' else 'pin')[0]))
    return vf.envelope(res)
cases=[('DB-HFAT (fatigue peak)','HFAT'),('DB-VFAT (fatigue peak)','VFAT'),('R-SADDLE (static)','SADDLE'),('R-FORK-CURB (static)','FORK'),('DB-PEDAL (fatigue peak)','PEDAL')]
print('| Item ID | Claimed | Verifier | Diff | Tolerance | Result |'); print('|---|---|---|---|---|---|')
worst=0
for title,k in cases:
    c=claimed(title); e=mine(k)
    for t in ('HT','TT','DT','ST','SS','CS'):
        mv=[e[t]['Np'][0],e[t]['Nn'][0],e[t]['T'][0],e[t]['M'][0]]
        for nm,cv,v in zip(('N+','N-','|T|','M'),c[t],mv):
            diff=(v-cv); rel=diff/cv*100 if cv>0 else 0
            # absolute floor 15 N or 100 N.mm for tiny values
            floor=15 if nm.startswith('N') else 150
            ok=abs(diff)<=max(0.10*cv,floor)
            res='PASS' if ok else 'FAIL'
            if abs(rel)>2 and abs(diff)>floor: pass
            print(f"| {k}.{t}.{nm} | {cv} | {v:.0f} | {diff:+.0f} ({rel:+.1f}%) | 10% or floor {floor} | {res} |")
            if cv>0: worst=max(worst,abs(rel) if abs(diff)>floor else 0)
print('\nworst rel diff above floor %.2f%%'%worst)
print('\nSensitivity: pedal with rear axle pinned (x,y,z fixed)')
c=claimed('DB-PEDAL (fatigue peak)'); e=mine('PEDALPIN')
for t in ('HT','TT','DT','ST','SS','CS'):
    print(t,[round(e[t]['Np'][0]),round(e[t]['Nn'][0]),round(e[t]['T'][0]),round(e[t]['M'][0])],'claimed',c[t])
