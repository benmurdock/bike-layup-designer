import math, numpy as np, vframe as vf

def test_cantilever():
    m = vf.Model(); m.node('a',(0,0,0)); m.node('b',(1000,0,0))
    p = dict(E=70000,G=26000,A=100,Iy=5000,Iz=5000,J=10000)
    m.beam('x','a','b',p)
    fixed={'a':[True]*6}
    out,R,u,ix = m.solve({'b':[0,100,0,0,0,0]},fixed)
    # tip deflection PL^3/3EI
    d = u[6*ix['b']+1]; assert abs(d-100*1e9/(3*70000*5000))<1e-6
    out,R,u,ix = m.solve({'b':[0,0,100,0,0,0]},fixed)
    d = u[6*ix['b']+2]; assert abs(d-100*1e9/(3*70000*5000))<1e-6
    assert abs(out['x']['M']-1e5)<1e-6
    out,R,u,ix = m.solve({'b':[0,0,0,1e4,0,0]},fixed)
    assert abs(u[6*ix['b']+3]-1e4*1000/(26000*10000))<1e-9

def test_cantilever_inclined():
    m = vf.Model(); m.node('a',(0,0,0)); m.node('b',(600,800,0))
    p = dict(E=70000,G=26000,A=100,Iy=5000,Iz=5000,J=10000)
    m.beam('x','a','b',p)
    out,R,u,ix = m.solve({'b':[0,0,50,0,0,0]},{'a':[True]*6})
    assert abs(out['x']['M']-50*1000)<1e-6

def test_geometry_published():
    g,s = vf.load_geo(); i = vf.geom_checks(g)
    fa=i['fa']; ra=i['ra']
    print('front center', math.hypot(fa[0],fa[2]), 'axle h', fa[2], 'wheelbase', fa[0]-ra[0])
    assert 600 < math.hypot(fa[0],fa[2]) < 630

def test_rigid_insensitivity():
    g,s = vf.load_geo()
    r1,_ = vf.case_horizontal(g,s,{},1250,1)
    old = vf.Model
    import copy
    # scale rigid props by 10 via monkeypatch of build
    orig = vf.build
    def b2(g,secs,fac=None,tie=False):
        m,i = orig(g,secs,fac,tie); m.rigid_props = dict(E=5e7,G=5e7,A=1e4,Iy=1e4,Iz=1e4,J=2e4)
        return m,i
    vf.build = b2
    try:
        r2,_ = vf.case_horizontal(g,s,{},1250,1)
    finally:
        vf.build = orig
    for t in r1:
        assert abs(r1[t]['M']-r2[t]['M'])<0.01*max(r1[t]['M'],1)+50
