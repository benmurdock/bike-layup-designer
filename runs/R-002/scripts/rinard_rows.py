"""Rinard 1995 frame deflection rows for library/benchmarks/frame-stiffness.yaml (BM-FS-RINARD-1995).
Source: https://www.sheldonbrown.com/rinard/rinard_frametest.html (retrieved 2026-12-02).
`rows` holds normalized labels (as first transcribed in R-002); VERBATIM holds the page's Brand/Model/Material
cells character-for-character (footnote links shown as "(n)"; row 14 contains the page's own mis-encoded quotes).
Converts inches to mm (x 25.4). Run: python3 -I rinard_rows.py > rows.yaml
"""
rows = """1|Cannondale|2.8 road|aluminum|50.0|0.17|0.19
2|Eddy Merckx|753R|lugged steel|51.0|0.44|0.17
3|Litespeed|Ultimate|titanium|52.0|0.27|0.20
4|J. Durso|TIG|AerMet100|52.0|0.47|0.19
5|Cannondale|track|welded aluminum|52.5|0.14|0.12
6|Pinarello|Gavia TSX|lugged steel|52.5|0.37|0.15
7|Holland|#50|db Ti|53.0|0.40|0.18
8|Cannondale|3.0 road|aluminum|53.5|0.15|0.16
9|DeRosa|SLX|lugged steel|53.5|0.40|0.15
10|LeMond|V-2 Boomerang|carbon|54.0|0.20|0.20
11|Bob Jackson|531 C|lugged steel|54.0|0.38|0.14
12|Richard Sachs|-|lugged steel|54.0|0.38|0.16
13|Casati|Gold Line|lugged steel|54.0|0.44|0.15
14|Trek|5200|carbon|54.0|0.35|0.24
15|Holland|#69|Ti|54.5|0.37|0.18
16|Specialized|Allez Comp|lugged steel OS|55.5|0.44|0.18
17|Kestrel|KM40 (650c whls)|carbon|55.5|0.46|0.18
18|Masi|3-V|lugged steel|56.0|0.38|0.12
19|Holland|SL/SP|lugged steel|56.0|0.38|0.13
20|Paramount|OS (Waterford)|steel|56.0|0.37|0.14
21|Litespeed|Classic|Ti|56.0|0.38|0.19
22|Serotta|Colorado Legend|Ti|56.0|0.37|0.21
23|Kestrel|200 SC (700c whls)|carbon|56.0|0.41|0.18
24|Tomasso|SLX|lugged steel|56.0|0.44|0.17
25|Holland|#3792|Genius fillet brazed steel|56.0|0.44|0.18
26|Holland|#80|db Ti|56.0|0.45|0.20
27|Holland|#60|db Ti|56.0|0.45|0.22
28|Trek|2300|lugged Al w/3 main carbon|56.5|0.39|0.18
29|Pinarello|X142|Columbus Air steel|56.5|0.70|0.16
30|Tomasso|Aelle|lugged steel|57.0|0.38|0.14
31|Eddy Merckx|TSX|lugged steel|57.0|0.39|0.14
32|Giubilato|Aelle|lugged steel|57.0|0.41|0.14
33|Hedgehog|EL OS|lugged steel|57.0|0.40|0.17
34|Litespeed|custom|Ti|57.0|0.44|0.23
35|Behringer|lugged|Columbus Record?|57.0|0.60|0.18
36|Medici|531|lugged steel|57.5|0.43|0.16
37|Holland|#1994|Logic Ti|58.0|0.29|0.12
38|Holland|Herrick track|TIG steel|58.0|0.31|0.10
39|Holland|#64|db Ti|58.0|0.32|0.19
40|Kestrel|200 SC (700c whls)|carbon|58.0|0.41|0.17
41|Litespeed|custom|Ti|58.0|0.42|0.22
42|Tesch|S-22|oversized fillet brazed steel|58.0|0.31|0.12
43|Eddy Merckx|653|lugged steel|58.0|0.48|0.20
44|Schwinn|mid 80s|Tange #2 lugged steel|58.5|0.41|0.17
45|Eddy Merckx|-|lugged steel|59.0|0.40|0.14
46|Holland|#63|db Ti|59.0|0.38|0.19
47|Hedgehog|EL OS|lugged steel|59.0|0.44|0.17
48|Guerciotti|SL|lugged steel|59.0|0.45|0.16
49|Serotta|Colorado LT|lugged steel|59.5|0.31|0.14
50|Pinarello|(SL?)|lugged steel|59.5|0.45|0.16
51|Holland|#4092|Genius fillet brazed steel|60.0|0.46|0.17
52|Holland|#3992|Genius fillet brazed steel|60.0|0.46|0.17
53|Rigi|(twin seat tubes)|lugged|60.0|0.49|0.17
54|Holland|#66|db Ti|60.0|0.48|0.19
55|Eddy Merckx|-|lugged steel|60.5|0.39|0.14
56|Holland|#62|Ti|60.5|0.35|0.22
57|Holland|#17|db Ti|60.5|0.43|0.20
58|Holland|#15|Ti|62.0|0.37|0.22
59|Centurion|Ironman|Tange #1 lugged steel|62.0|0.46|0.18
60|Richard Sachs|-|lugged steel|62.5|0.49|0.15
61|Klein|Stage|welded aluminum|63.5|0.27|0.12
62|Merlin|custom|titanium|67.0|0.42|0.18"""
VERBATIM = """1|Cannondale|2.8 road|aluminum
2|Eddy Merckx|753R|lugged steel
3|Litespeed|Ultimate|titanium
4|J. Durso|TIG|AerMet100 (1)
5|Cannonade|track|welded aluminum
6|Pinarello|Gavia TSX|lugged steel
7|Holland|#50|db Ti 31.8/31.8/34.9 (2)
8|Cannondale|3.0 road|aluminum
9|DeRosa|SLX|lugged steel
10|LeMond|V-2 Boomerang|carbon
11|Bob Jackson|531 C|lugged steel
12|Richard Sachs||lugged steel
13|Casati|Gold Line|lugged steel
14|Trek|5200|carbon tubes & lugs \u00ec56 cm\u00ee
15|Holland|#69|Ti 31.8/31.8/34.9 (2)
16|Specialized|Allez Comp|lugged steel OS
17|Kestrel|KM40 (650c whls)|carbon
18|Masi|3-V|lugged True Temper (3)
19|Holland|SL/SP|lugged steel (4)
20|Paramount|OS (Waterford)|steel
21|Litespeed|Classic|Ti (5)
22|Serotta|Colorado Legend|Ti (6)
23|Kestrel|200 SC|carbon (700c whls)
24|Tomasso|SLX|lugged steel
25|Holland|#3792|Genius fillet brazed
26|Holland|#80|db Ti 31.8/31.8/34.9 (2)
27|Holland|#60|db Ti 31.8/31.8/34.9 (2)(7)
28|Trek|2300|lugged Al w/3 main carbon
29|Pinarello|X142|Columbus "Air" (8)
30|Tomasso|Aelle|lugged steel
31|Eddy Merckx|TSX|lugged steel
32|Giubilato|Aelle|lugged steel
33|Hedgehog|EL OS|lugged steel
34|Litespeed|custom|Ti 31.8/31.8/31.8 (2)
35|Behringer|lugged.|Columbus Record?
36|Medici|531|lugged steel
37|Holland|#1994|Logic >31.8/31.8/34.9 (2)
38|Holland|"Herrick" track|TIG steel (9)
39|Holland|#64|db Ti 34.9/34.9/38.1 (2)
40|Kestrel|200 SC|carbon (700c whls)
41|Litespeed|custom|Ti 31.8/31.8/31.8 (2)
42|Tesch|S-22|oversized fillet brazed (6)
43|Eddy Merckx|653|lugged steel
44|Schwinn|mid '80s|Tange #2 lugged
45|Eddy Merckx||lugged steel (10)
46|Holland|#63|db Ti 34.9/34.9/38.1 (2)
47|Hedgehog|EL OS|lugged steel
48|Guerciotti|SL|lugged steel
49|Serotta|Colorado LT|lugged steel (6)
50|Pinarello|(SL?)|lugged steel
51|Holland|#4092|Genius fillet brazed
52|Holland|#3992|Genius fillet brazed
53|Rigi|(twin seat tubes)|lugged
54|Holland|#66|db Ti 34.9/34.9/38.1 (2)
55|Eddy Merckx|(10)|lugged steel
56|Holland|#62|Ti 34.9/34.9/34.9 (2)
57|Holland|#17|db Ti 31.8/31.8/34.9 (2)
58|Holland|#15|Ti 34.9/34.9/38.1 (2)
59|Centurion|Ironman|Tange #1 lugged
60|Richard Sachs||lugged steel
61|Klein|Stage|welded aluminum
62|Merlin|(11)|titanium 34.9/34.9/38.1"""

import json
vb = {int(l.split("|")[0]): l.split("|")[1:] for l in VERBATIM.splitlines()}
print("    rows:")
for r in rows.splitlines():
    n,b,m,mat,s,f,re = r.split("|")
    vbrand, vmodel, vmat = vb[int(n)]
    d = {"n": int(n), "brand": b, "model": m, "material": mat,
         "size_ct_cm": float(s), "front_defl_mm": round(float(f)*25.4,2), "rear_defl_mm": round(float(re)*25.4,2),
         "front_defl_in": float(f), "rear_defl_in": float(re),
         "verbatim": {"brand": vbrand, "model": vmodel, "material": vmat}}
    print("      - " + json.dumps(d, ensure_ascii=False))
