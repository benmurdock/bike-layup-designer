import math, vframe as vf
g,s=vf.load_geo(); i=vf.geom_checks(g)
a=g['head_tube_angle']*math.pi/180
R=g['wheel_radius']; o=g['fork_offset']
print('trail (ground, R cos a - o)/sin a =', (R*math.cos(a)-o)/math.sin(a))
print('wheelbase', i['fa'][0]-i['ra'][0], 'front axle x', i['fa'][0], 'z', i['fa'][2])
print('BB height', R-g['bb_drop'])
print('ETT = reach-ish: horizontal STT->HTT', i['ht_top'][0]-i['st_top'][0])
# Checkpoint's own fork 45 offset, 396? n/a
