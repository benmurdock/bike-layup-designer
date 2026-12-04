"""Independent verifier reference implementation (V-007). Written from textbook equations
(Jones, Mechanics of Composite Materials; Daniel & Ishai; Timoshenko; NASA SP-8007).
Does NOT import anything from calcs/. Units N, mm, MPa."""
import numpy as np, json, math

# ---- ply data: library/materials/ply-estimates-wet-layup.yaml results MAT-PLY-{TW,UD}-ST-RTD-* (copied by value)
PLY = {
 'TW': dict(E1=dict(low=32600,nom=44860,high=55180), E2=dict(low=32600,nom=44860,high=55180),
            G12=dict(low=1628,nom=2086,high=2567), nu12=dict(low=0.038,nom=0.0351,high=0.0347),
            t=dict(low=0.375,nom=0.296,high=0.25), rho=dict(low=1.24,nom=1.32,high=1.38)),
 'UD': dict(E1=dict(low=57790,nom=82260,high=105200), E2=dict(low=4321,nom=5418,high=6491),
            G12=dict(low=1628,nom=2086,high=2567), nu12=dict(low=0.317,nom=0.308,high=0.30),
            t=dict(low=0.597,nom=0.471,high=0.398), rho=dict(low=1.24,nom=1.32,high=1.38)),
}
def ply(mat, case):
    p = PLY[mat]
    return dict(E1=p['E1'][case],E2=p['E2'][case],G12=p['G12'][case],nu12=p['nu12'][case],t=p['t'][case],rho=p['rho'][case]*1e-3)

def Qmat(p):
    nu21 = p['nu12']*p['E2']/p['E1']
    d = 1-p['nu12']*nu21
    return np.array([[p['E1']/d, p['nu12']*p['E2']/d, 0],[p['nu12']*p['E2']/d, p['E2']/d, 0],[0,0,p['G12']]])

def Qbar(Q, ang):
    th = math.radians(ang); c,s = math.cos(th), math.sin(th)
    T = np.array([[c*c, s*s, 2*c*s],[s*s, c*c, -2*c*s],[-c*s, c*s, c*c-s*s]])   # stress transform (global->local) inverse form below
    # Jones: Qbar = T^-1 Q R T R^-1 ; implement via explicit invariants-free matrix algebra
    Tinv = np.array([[c*c, s*s, -2*c*s],[s*s, c*c, 2*c*s],[c*s, -c*s, c*c-s*s]])
    R = np.diag([1,1,2.0]); Rinv = np.linalg.inv(R)
    return Tinv @ Q @ R @ T @ Rinv

def abd(plies):
    """plies: list of (Q, angle, t) from inside outward. Returns A,B,D"""
    ttot = sum(t for _,_,t in plies); z = -ttot/2
    A=np.zeros((3,3)); B=np.zeros((3,3)); D=np.zeros((3,3))
    for Q,a,t in plies:
        Qb = Qbar(Q,a); z0=z; z1=z+t
        A += Qb*(z1-z0); B += Qb*(z1**2-z0**2)/2; D += Qb*(z1**3-z0**3)/3; z=z1
    return A,B,D,ttot

def eff(plies):
    A,B,D,t = abd(plies); a = np.linalg.inv(A)
    return dict(Ex=1/(t*a[0,0]), Ey=1/(t*a[1,1]), Gxy=1/(t*a[2,2]), nuxy=-a[0,1]/a[0,0], t=t, A=A, B=B, D=D)

def expand(spec, case):
    """spec: [[mat, ang, (n)]...] inside->outside -> list (Q, ang, t, mat, rho)"""
    out=[]
    for s in spec:
        mat, ang = s[0], s[1]; n = s[2] if len(s)>2 else 1
        p = ply(mat, case); Q = Qmat(p)
        for _ in range(n): out.append((Q, ang, p['t'], mat, p['rho'], p))
    return out

# ---------- tube section -------------
def round_section(plies, od_in):
    """returns dict with smeared and ply-by-ply EI, GJ, EA, mass/length; plies expanded list; od_in = mandrel OD"""
    L = [(q,a,t) for q,a,t,*_ in plies]
    e = eff(L); t = e['t']; Di = od_in; Do = od_in+2*t
    I = math.pi*(Do**4-Di**4)/64; J = 2*I; Ar = math.pi*(Do**2-Di**2)/4
    res = dict(Do=Do, Di=Di, t=t, Ex=e['Ex'], Gxy=e['Gxy'], EI_s=e['Ex']*I, GJ_s=e['Gxy']*J, EA_s=e['Ex']*Ar)
    # ply by ply (hoop-constrained Q11 upper bound and hoop-free reduced Qxx*)
    r = Di/2; EI1=EI2=GJ=EA1=EA2=0; mass=0
    for q,a,tt,mat,rho,_ in plies:
        Qb = Qbar(q,a); ro = r+tt
        Ik = math.pi*(2*ro)**4/64 - math.pi*(2*r)**4/64; Ak = math.pi*(ro**2-r**2)
        q11s = Qb[0,0]-Qb[0,1]**2/Qb[1,1]
        EI1 += Qb[0,0]*Ik; EI2 += q11s*Ik; GJ += Qb[2,2]*2*Ik; EA1+=Qb[0,0]*Ak; EA2+=q11s*Ak
        mass += rho*Ak; r = ro
    res.update(EI_p_Q11=EI1, EI_p_Qred=EI2, GJ_p=GJ, EA_p_Q11=EA1, EA_p_Qred=EA2, mass_per_mm=mass)
    return res

def oval_section(plies, width, height, n=4000):
    """elliptical mandrel (semi-axes a=width/2 horizontal, b=height/2 vertical), wall offset outward by thickness.
    returns smeared EI about horizontal axis (vertical bending, long axis vertical), lateral EI, GJ (Bredt), EA, mass/mm."""
    L = [(q,a,t) for q,a,t,*_ in plies]; e = eff(L); t = e['t']
    a0, b0 = width/2, height/2
    s = np.linspace(0, 2*np.pi, n, endpoint=False); ds = 2*np.pi/n
    # inner curve ellipse; outward normal; area integrals over offset band using (1+k u) du dl
    x = a0*np.cos(s); y = b0*np.sin(s)
    dx = -a0*np.sin(s); dy = b0*np.cos(s); sp = np.hypot(dx,dy)
    nx, ny = dy/sp, -dx/sp   # outward
    kap = (a0*b0)/ (a0**2*np.sin(s)**2+b0**2*np.cos(s)**2)**1.5
    um = np.linspace(0, t, 201); wu = np.full(um.size, um[1]-um[0]); wu[[0,-1]]*=0.5
    Ix=Iy=Ar=0.0
    for u,w in zip(um,wu):
        X = x+u*nx; Y = y+u*ny; dA = (1+kap*u)*sp*ds*w
        Ix += np.sum(Y**2*dA); Iy += np.sum(X**2*dA); Ar += np.sum(dA)
    # Bredt with midline offset t/2
    um_=t/2; Xm=x+um_*nx; Ym=y+um_*ny
    Xc=np.append(Xm,Xm[0]); Yc=np.append(Ym,Ym[0])
    Am = 0.5*abs(np.sum(Xc[:-1]*Yc[1:]-Xc[1:]*Yc[:-1]))
    per = np.sum(np.hypot(np.diff(Xc),np.diff(Yc)))
    J = 4*Am**2*t/per
    mass = sum(rho*0 for *_,rho,_ in [(0,0,0,0,p[4],0) for p in plies])  # placeholder
    # mass by ply: area of each ply band
    mass=0; uo=0
    for q,aa,tt,mat,rho,_ in plies:
        us = np.linspace(uo, uo+tt, 101); wu2=np.full(us.size, us[1]-us[0]); wu2[[0,-1]]*=0.5
        Ak = sum(np.sum((1+kap*u)*sp*ds)*w for u,w in zip(us,wu2)); mass+=rho*Ak; uo+=tt
    return dict(t=t, Ex=e['Ex'], Gxy=e['Gxy'], EI_vert=e['Ex']*Ix, EI_lat=e['Ex']*Iy, GJ=e['Gxy']*J, EA=e['Ex']*Ar,
                area=Ar, mass_per_mm=mass, Ix=Ix, Iy=Iy, J_bredt=J, Am=Am, per=per)

# ---------- strength --------------
LIM = {  # SC-RT design strain limits (ult), microstrain, from builds/gravel-01/requirements REQ-G01-STRAIN-SC-RT-*
 'TW': dict(e1t=2520,e1c=1270,g12=4040,e2t=2520,e2c=1270),
 'UD': dict(e1t=2470,e1c=1390,g12=4040,e2t=2200,e2c=3050)}

def strength_round(plies, od_in, N, T, M, fos, lim=LIM, nphi=3601):
    L = [(q,a,t) for q,a,t,*_ in plies]; e = eff(L); t=e['t']; a=np.linalg.inv(e['A'])
    Rm = od_in/2 + t/2
    worst=[]
    for phi in np.linspace(0,2*np.pi,nphi):
        Nx = N/(2*math.pi*Rm) + M*math.cos(phi)/(math.pi*Rm**2); Nxt = T/(2*math.pi*Rm**2)
        eps = a @ np.array([Nx*fos,0.0,Nxt*fos])   # hoop resultant zero
        for k,(q,ang,tt,mat,rho,p) in enumerate(plies):
            th=math.radians(ang); c,s=math.cos(th),math.sin(th)
            e1 = c*c*eps[0]+s*s*eps[1]+c*s*eps[2]
            e2 = s*s*eps[0]+c*c*eps[1]-c*s*eps[2]
            g12= -2*c*s*eps[0]+2*c*s*eps[1]+(c*c-s*s)*eps[2]
            l = lim[mat]
            ratios = {'e1': (e1*1e6/l['e1t'] if e1>=0 else -e1*1e6/l['e1c']),
                      'e2': (e2*1e6/(l['e2t'] if e2>=0 else l['e2c']) if (e2>=0) else -e2*1e6/l['e2c']) if mat=='UD' else
                            (e2*1e6/l['e1t'] if e2>=0 else -e2*1e6/l['e1c']),
                      'g12': abs(g12)*1e6/l['g12']}
            for kk,v in ratios.items(): worst.append((v, phi, k, mat, ang, kk, e1*1e6,e2*1e6,g12*1e6))
    worst.sort(key=lambda r:-r[0])
    return worst[0], e

# ---------- buckling -----------
def gam_axial(R,t): phi=math.sqrt(R/t)/16; return 1-0.901*(1-math.exp(-phi))
def gam_bend(R,t):  phi=math.sqrt(R/t)/16; return 1-0.731*(1-math.exp(-phi))

def ortho_buckle(plies, od_in, Lg, K=1.0):
    L=[(q,a,t) for q,a,t,*_ in plies]; A,B,D,t = abd(L); Rm=od_in/2+t/2
    a=np.linalg.inv(A)
    # classical axisymmetric (Donnell) axial: Ncr(per width) = 2 sqrt(D11 * (A11A22-A12^2)/A11)/R
    kh=(A[0,0]*A[1,1]-A[0,1]**2)/A[0,0]
    Ncl = 2*math.sqrt(D[0,0]*kh)/Rm
    Pcl = Ncl*2*math.pi*Rm
    Mcl = Ncl*math.pi*Rm**2   # peak extreme-fibre N_x = M/(pi R^2)
    ga, gb = gam_axial(Rm,t), gam_bend(Rm,t)
    ex = 1/(t*a[0,0]); ey=1/(t*a[1,1])
    out=dict(Rm=Rm,t=t,Rt=Rm/t,Pcr_cl=Pcl,Pcr=Pcl*ga,Mcr_cl=Mcl,Mcr=Mcl*gb,ga=ga,gb=gb)
    # Brazier (generalised): M_B = (2 sqrt2/9) pi R sqrt(12 (1/a11) D22)  [Ex t = 1/a11]
    out['M_brazier']=(2*math.sqrt(2)/9)*math.pi*Rm*math.sqrt(12*(1/a[0,0])*D[1,1])
    # euler
    Do=od_in+2*t; I_=math.pi*(Do**4-od_in**4)/64
    out['EI_s']=ex*I_; out['Pe']=math.pi**2*ex*I_/(K*Lg)**2
    out['Dxx']=D[0,0]; out['Dyy']=D[1,1]; out['D12']=D[0,1]; out['D66']=D[2,2]; out['A']=A
    # torsion: orthotropic long/moderate cylinder (Simitses / Tennyson-type) - see report: tau = 0.272? vary
    return out
def iso_buckle(E,nu,R,t,L):
    sig=E*t/(R*math.sqrt(3*(1-nu**2))); 
    Z=L**2*math.sqrt(1-nu**2)/(R*t)
    tau_ss=0.85*Z**0.75*math.pi**2*E*t**2/(12*(1-nu**2)*L**2)   # Batdorf simply-supported (moderate)
    tau_long=0.272*E/(1-nu**2)**0.75*(t/R)**1.5
    return dict(sig_ax=sig, tau_ss=tau_ss, tau_long=tau_long, Z=Z, M_brazier=(2*math.sqrt(2)/9)*math.pi*E*R*t**2/math.sqrt(1-nu**2))
