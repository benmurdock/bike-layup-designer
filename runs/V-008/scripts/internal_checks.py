import sys, yaml, re, collections
d = yaml.safe_load(open(sys.argv[1]))
t = d['tubes']
print('tubes', len(t))
ids = [x['id'] for x in t]
print('dup ids', [k for k,v in collections.Counter(ids).items() if v>1])
print('era', collections.Counter(x['era'] for x in t))
print('disc', collections.Counter(tuple(x['discipline']) for x in t))
print('70000 psi ->', 70000*6.894757e-3, 'MPa; 95 ksi ->', 95*6.894757, 'MPa')
print('52 tsi ->', 52*2240*6.894757e-3, ' 85 tsi ->', 85*2240*6.894757e-3, '120000psi ->', 120000*6.894757e-3, '195000psi ->',195000*6.894757e-3)
print('HT BFD wall', (36.4-34.0)/2)
for x in t:
    if x.get('wall_centre') and x.get('wall_end1') and x['wall_centre']>x['wall_end1']: print('wall order', x['id'])
    if x['era']=='current' and x['maker'] if 'maker' in x else False: pass
print('current w/o source SRC in evidence:', [x['id'] for x in t if x['era']=='current' and 'SRC-' not in x['discipline_evidence']])
