"""Compare claimed (runs/V-004/claimed-results.md values, retyped) with verifier values parsed from the *_output.txt files."""
import re
def parse(path, header, nsec=1):
    lines = open(path).read().split('\n'); out = {}; on = False
    for ln in lines:
        if ln.startswith('==') and header in ln: on = True; continue
        if on and ln.startswith('=='): break
        if on:
            m = re.match(r'^(HT|TT|DT|ST|SS|CS)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)', ln)
            if m: out[m.group(1)] = tuple(int(x) for x in m.groups()[1:])
    return out
C = {
 'DB-REAR-TRI': {'HT': (0, 408, 0, 224959), 'TT': (0, 1772, 0, 8945), 'DT': (2464, 0, 0, 45320), 'ST': (1893, 0, 0, 8897), 'SS': (0, 1162, 24, 556), 'CS': (616, 0, 36, 1108)},
 'DB-PEDAL': {'HT': (0, 205, 101594, 139717), 'TT': (0, 796, 65660, 115139), 'DT': (1107, 0, 143745, 253816), 'ST': (879, 0, 53412, 141406), 'SS': (0, 1013, 2213, 22501), 'CS': (342, 2025, 22590, 43810)},
 'DB-PEDAL-OVERLOAD': {'HT': (0, 417, 195372, 275082), 'TT': (0, 1624, 126269, 221422), 'DT': (2257, 0, 276433, 488107), 'ST': (1792, 0, 102715, 271934), 'SS': (0, 2031, 4517, 44580), 'CS': (658, 4856, 43997, 90911)},
 'DB-FORK-REACTION': {'HT': (263, 263, 0, 118508), 'TT': (64, 64, 0, 105270), 'DT': (693, 693, 0, 181051), 'ST': (342, 342, 0, 57977), 'SS': (58, 58, 168, 2325), 'CS': (316, 316, 471, 14324)},
 'DB-IMPACT-ENERGY': {'HT': (0, 1871, 0, 804044), 'TT': (290, 112, 0, 759627), 'DT': (0, 4690, 0, 1545146), 'ST': (2552, 0, 0, 440763), 'SS': (0, 584, 1885, 30906), 'CS': (0, 2537, 4523, 81712)},
}
f = 'run_v004_output.txt'
M = {'DB-REAR-TRI': parse(f, 'DB-REAR-TRI 3700 N'), 'DB-PEDAL': parse(f, 'DB-PEDAL (fatigue) both readings'),
     'DB-PEDAL-OVERLOAD': parse(f, 'DB-PEDAL-OVERLOAD (26+45'),
     'DB-FORK-REACTION': parse('run_impact_fork_output.txt', 'perpendicular to steering axis 700'),
     'DB-IMPACT-ENERGY (pinned+roller reading)': parse('run_impact_fork_output.txt', 'TBIS S2 MTB 92.3 J'),
     'DB-IMPACT-ENERGY (clamped reading)': parse('run_impact_clamped_output.txt', 'TBIS S2 MTB 92.3 J')}
rows = []
for name, mine in M.items():
    cl = C[name.split(' (')[0]]
    print('\n##', name, ' rows: tube | claimed [N+,N-,T,M] | mine | worst rel diff (values>=1000 N or N.mm; else abs) ')
    for t in ('HT', 'TT', 'DT', 'ST', 'SS', 'CS'):
        c, m = cl[t], mine[t]
        rel = []
        for a, b in zip(m, c):
            big = max(a, b)
            rel.append(((a-b)/b*100) if b >= 100 and big >= 100 else None)
        w = max([abs(r) for r in rel if r is not None] + [0])
        print(t, c, m, 'rel%', [None if r is None else round(r, 1) for r in rel], 'worst', round(w, 1))
