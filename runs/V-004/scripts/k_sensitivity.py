"""Why is the author's k ~3.6 % above mine? Test sensitivity of my k (front-axle rearward stiffness, base variant) to modelling choices."""
import math, numpy as np
import vframe as vf
g, s = vf.load_geo()
PINFIX = {'RAC': vf.PIN, 'FA': [False, True, True, True, False, True]}
CLFIX = {'RAC': [True]*6, 'FA': [False, True, False, True, False, True]}
def k(fix, rigid=None, **geo):
    gg = dict(g); gg.update(geo)
    m, i = vf.build(gg, s, {})
    if rigid: 
        m.rigid_props = rigid
    out, R, u, ix = m.solve({'FA': [-1.0, 0, 0, 0, 0, 0]}, fix)
    return 1/abs(u[6*ix['FA']])
base = dict(E=5e6, G=5e6, A=1e4, Iy=1e4, Iz=1e4, J=2e4)
for nm, fix in (('pinned', PINFIX), ('clamped', CLFIX)):
    print(nm, 'k base', round(k(fix), 2), ' rigid x10', round(k(fix, dict(base, E=5e7, G=5e7)), 2),
          ' lower_headset_stack 20', round(k(fix, lower_headset_stack=20.0), 2))
