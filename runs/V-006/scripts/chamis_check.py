# Independent Chamis wet-Tg recompute (CMH-17 form: Tgw = (0.005M^2-0.10M+1)*Tgd, degF; retention sqrt((Tgw-T)/(Tgd-Tref)))
import math
f=lambda c:c*9/5+32; c=lambda F:(F-32)*5/9
def run(tgd,M,ride=60,surv=70,tref=23,margin=28):
    tgw=(0.005*M*M-0.10*M+1)*f(tgd)
    r=max(0,(tgw-f(ride))/(f(tgd)-f(tref)))**0.5
    return round(c(tgw),1),round(c(tgw)-margin,1),round(c(tgw)-margin-ride,1),round(r,3),round(c(tgw)-surv,2)
cases={'LB2-PC80':100,'PC60-15H':94,'PC80-8H':112,'PC90-4H':112,'PC100-4H':118,'HTP286':152,'EL160':170}
for k,t in cases.items():
    print(k,'design',run(t,3.9),'nominal',run(t,2.6))
