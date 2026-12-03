import sys; sys.path.insert(0,'.')
from ver_sweep import worst
print("light(0.35) parked/ride1, 40C ambient, worst geometry, crown C")
cases={'base h_in8':dict(hin=8),'h_in5':dict(hin=5),'I=1100':dict(hin=8,I=1100.),'ground +20K':dict(hin=8,Tg_rise=20.),
 'ground+20,albedo .3':dict(hin=8,Tg_rise=20.,rho_g=0.3),'I1100+g+20+alb.3':dict(hin=8,I=1100.,Tg_rise=20.,rho_g=0.3),
 'same, h_in5':dict(hin=5,I=1100.,Tg_rise=20.,rho_g=0.3),'k=1.9':dict(hin=8,k=1.9),'sky dep 5K':dict(hin=8,dsky=5.),'eps .85':dict(hin=8,eps=0.85)}
for n,kw in cases.items():
    hin=kw.pop('hin')
    out=[]
    for al in (0.35,0.47,0.95):
        for V in (0,1):
            out.append(round(worst(al,V,40,hin,**kw)[0],1))
    print(f"{n:22s} a.35 P/R1 {out[0]}/{out[1]}  a.47 {out[2]}/{out[3]}  a.95 {out[4]}/{out[5]}")
