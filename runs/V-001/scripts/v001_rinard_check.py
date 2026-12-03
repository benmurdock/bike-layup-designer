"""V-001 check 5: BM-FS-RINARD-1995 rows vs verifier's own reading of
https://www.sheldonbrown.com/rinard/rinard_frametest.html (c) 1996, retrieved 2026-12-02.
Usage: python3 -I v001_rinard_check.py <path to frame-stiffness.yaml>
REF: n -> (make, size_cm, front_in, rear_in, material_as_printed)"""
import sys, yaml
REF = {
1:("Cannondale",50.0,.17,.19,"aluminum"),2:("Eddy Merckx",51.0,.44,.17,"lugged steel"),3:("Litespeed",52.0,.27,.20,"titanium"),
4:("J. Durso",52.0,.47,.19,"AerMet100"),5:("Cannonade [sic]",52.5,.14,.12,"welded aluminum"),6:("Pinarello",52.5,.37,.15,"lugged steel"),
7:("Holland",53.0,.40,.18,"db Ti 31.8/31.8/34.9"),8:("Cannondale",53.5,.15,.16,"aluminum"),9:("DeRosa",53.5,.40,.15,"lugged steel"),
10:("LeMond",54.0,.20,.20,"carbon"),11:("Bob Jackson",54.0,.38,.14,"lugged steel"),12:("Richard Sachs",54.0,.38,.16,"lugged steel"),
13:("Casati",54.0,.44,.15,"lugged steel"),14:("Trek",54.0,.35,.24,"carbon tubes & lugs (56 cm)"),15:("Holland",54.5,.37,.18,"Ti 31.8/31.8/34.9"),
16:("Specialized",55.5,.44,.18,"lugged steel OS"),17:("Kestrel",55.5,.46,.18,"carbon"),18:("Masi",56.0,.38,.12,"lugged True Temper"),
19:("Holland",56.0,.38,.13,"lugged steel"),20:("Paramount",56.0,.37,.14,"steel"),21:("Litespeed",56.0,.38,.19,"Ti"),
22:("Serotta",56.0,.37,.21,"Ti"),23:("Kestrel",56.0,.41,.18,"carbon (700c whls)"),24:("Tomasso",56.0,.44,.17,"lugged steel"),
25:("Holland",56.0,.44,.18,"Genius fillet brazed"),26:("Holland",56.0,.45,.20,"db Ti"),27:("Holland",56.0,.45,.22,"db Ti"),
28:("Trek",56.5,.39,.18,"lugged Al w/3 main carbon"),29:("Pinarello",56.5,.70,.16,'Columbus "Air"'),30:("Tomasso",57.0,.38,.14,"lugged steel"),
31:("Eddy Merckx",57.0,.39,.14,"lugged steel"),32:("Giubilato",57.0,.41,.14,"lugged steel"),33:("Hedgehog",57.0,.40,.17,"lugged steel"),
34:("Litespeed",57.0,.44,.23,"Ti"),35:("Behringer",57.0,.60,.18,"Columbus Record?"),36:("Medici",57.5,.43,.16,"lugged steel"),
37:("Holland",58.0,.29,.12,"Logic"),38:("Holland",58.0,.31,.10,"TIG steel"),39:("Holland",58.0,.32,.19,"db Ti"),
40:("Kestrel",58.0,.41,.17,"carbon (700c whls)"),41:("Litespeed",58.0,.42,.22,"Ti"),42:("Tesch",58.0,.31,.12,"oversized fillet brazed"),
43:("Eddy Merckx",58.0,.48,.20,"lugged steel"),44:("Schwinn",58.5,.41,.17,"Tange #2 lugged"),45:("Eddy Merckx",59.0,.40,.14,"lugged steel"),
46:("Holland",59.0,.38,.19,"db Ti"),47:("Hedgehog",59.0,.44,.17,"lugged steel"),48:("Guerciotti",59.0,.45,.16,"lugged steel"),
49:("Serotta",59.5,.31,.14,"lugged steel"),50:("Pinarello",59.5,.45,.16,"lugged steel"),51:("Holland",60.0,.46,.17,"Genius fillet brazed"),
52:("Holland",60.0,.46,.17,"Genius fillet brazed"),53:("Rigi",60.0,.49,.17,"lugged"),54:("Holland",60.0,.48,.19,"db Ti"),
55:("Eddy Merckx",60.5,.39,.14,"lugged steel"),56:("Holland",60.5,.35,.22,"Ti"),57:("Holland",60.5,.43,.20,"db Ti"),
58:("Holland",62.0,.37,.22,"Ti"),59:("Centurion",62.0,.46,.18,"Tange #1 lugged"),60:("Richard Sachs",62.5,.49,.15,"lugged steel"),
61:("Klein",63.5,.27,.12,"welded aluminum"),62:("Merlin",67.0,.42,.18,"titanium")}
d=yaml.safe_load(open(sys.argv[1]))
ds=[x for x in d['datasets'] if x['id']=='BM-FS-RINARD-1995'][0]
print("load N:",ds['load_n'],"expected",round(47.5*4.448,1),"; lever",ds['front_lever_mm'])
nbad=0
for r in ds['rows']:
    n,brand,model,mat,size,f,rr=r
    ref=REF[n]; iss=[]
    if abs(size-ref[1])>1e-9: iss.append(f"size {size} vs {ref[1]}")
    if abs(f-ref[2]*25.4)>0.006: iss.append(f"front {f} vs {ref[2]*25.4:.2f}")
    if abs(rr-ref[3]*25.4)>0.006: iss.append(f"rear {rr} vs {ref[3]*25.4:.2f}")
    if mat.lower()!=ref[4].lower(): iss.append(f"material '{mat}' vs printed '{ref[4]}'")
    if iss: nbad+=1; print(n,brand,model,"; ".join(iss))
print("rows",len(ds['rows']),"rows with any difference",nbad)
