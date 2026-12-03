"""Rework-2: claimed (retyped from runs/V-004/claimed-results-rework2.md) vs verifier envelopes."""
import re
def parse(path, header):
    out = {}; on = False
    for ln in open(path):
        if ln.startswith('==') and header in ln: on = True; continue
        if on and ln.startswith('=='): break
        if on:
            m = re.match(r'^(HT|TT|DT|ST|SS|CS)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)', ln)
            if m: out[m.group(1)] = tuple(int(x) for x in m.groups()[1:])
    return out
T = ('HT', 'TT', 'DT', 'ST', 'SS', 'CS')
C = {
 'DB-PEDAL-OVERLOAD': dict(zip(T, [(0, 281, 255927, 319285), (0, 1076, 230897, 296882), (1496, 0, 394386, 1038719), (1195, 0, 163193, 365097), (456, 1877, 5292, 56701), (1605, 960, 57688, 109958)])),
 'DB-IMPACT-ENERGY': dict(zip(T, [(0, 1871, 0, 833322), (464, 112, 0, 764412), (0, 5015, 0, 1580608), (2552, 0, 0, 440763), (0, 584, 1885, 30906), (0, 2685, 4523, 101564)])),
 'DB-FMASS': dict(zip(T, [(0, 1736, 0, 773063), (430, 104, 0, 709136), (0, 4653, 0, 1466311), (2367, 0, 0, 408891), (0, 542, 1748, 28671), (0, 2491, 4196, 94220)])),
}
def env(*ds):
    return {t: tuple(max(d[t][k] for d in ds) for k in range(4)) for t in T}
M = {
 'DB-PEDAL-OVERLOAD': parse('run_overload_lateral_output.txt', '6 o clock, lateral 26 deg, 2500 N, both'),
 'DB-IMPACT-ENERGY': env(parse('run_impact_fork_output.txt', 'TBIS S2 MTB 92.3 J'), parse('run_impact_clamped_output.txt', 'TBIS S2 MTB 92.3 J')),
 'DB-FMASS': env(parse('run_impact_fork_output.txt', 'ISO MTB 360 mm drop'), parse('run_impact_clamped_output.txt', 'ISO MTB 360 mm (79.4 J)')),
}
for n in C:
    print('\n##', n, '[N+, N-, T, M]: claimed | mine | rel %')
    for t in T:
        c, m = C[n][t], M[n][t]
        rel = [None if max(a, b) < 100 else round((a-b)/b*100, 1) if b else 'n/a(0)' for a, b in zip(m, c)]
        print(t, c, m, rel)
