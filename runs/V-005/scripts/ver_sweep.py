import sys; sys.path.insert(0,'.')
from ver_tube_heat import solve
import itertools
claim={('black',0):[79.5,83.3,87.0,90.7,94.4],('black',1):[62.4,66.7,71.0,75.2,79.5],('black',5):[46.1,50.9,55.7,60.4,65.2],
       ('light',0):[46.7,51.0,55.3,59.6,63.9],('light',1):[38.0,42.7,47.3,52.0,56.7],('light',5):[32.1,37.0,41.9,46.7,51.6]}
amb=[25,30,35,40,45]
def worst(al,V,Ta,hin,k=0.5,**kw):
    best=None
    for OD in (25,35,50,65):
        for t in (0.8,1.5,2.5):
            r=solve(OD,t,k,al,Ta,V,h_in=hin,**kw)
            if best is None or r['crown']>best[0]: best=(r['crown'],OD,t)
    return best
if __name__=='__main__':
    for hin in (8,5,3,0):
        print('h_in',hin)
        for (fin,V),cl in claim.items():
            al=0.95 if fin=='black' else 0.35
            mine=[worst(al,V,Ta,hin) for Ta in amb]
            print(fin,V,[round(m[0],1) for m in mine],'claim',cl,'maxdiff',round(max(m[0]-c for m,c in zip(mine,cl)),1),'geom',mine[3][1:])
