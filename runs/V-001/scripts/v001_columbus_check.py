"""V-001 check 1: compare BM-COL-* rows in metal-tubesets.yaml with the verifier's own
transcription of https://www.columbus1919.com/pages/tube-specifications (retrieved 2026-12-02).
Usage: python3 -I v001_columbus_check.py <path to metal-tubesets.yaml>
REF is typed from the verifier's own WebFetch of the page (not from the author's file).
Main/seat tubes: code -> (OD, length, walls, butt[L1,T1,LC,T2,L2]).
Stays/head tubes: code -> dict of the columns the page gives."""
import sys, yaml

REF_BUTT = {
 'TX317T600C098': (31.7,600,[.6,.4,.6],[70,40,330,40,120]),
 'TX350D670C132': (35,670,[.7,.5,.7],[60,40,385,40,145]),
 'TX380D670C133': (38,670,[.65,.45,.65],[40,40,450,40,100]),
 'TX440D670C139': (44,670,[.6,.45,.6],[75,40,400,40,115]),
 'TX350T600S104': ([35,28.6],600,[.7,.5,.7],[100,40,320,40,100]),
 'TZ380D750C144': (38,750,[1,.5,.8],[270,40,300,40,100]),
 'TZ350D750C150': (35,750,[.8,.5,.8],[120,40,350,40,200]),
 'TZ380D670C151': (38,670,[.7,.5,.7],[60,40,410,40,120]),
 'TZ420D670C157': (42,670,[.7,.5,.7],[60,40,410,40,120]),
 'TZ286T650C105': (28.6,650,[.8,.5,.8],[95,40,320,40,155]),
 'TZ317T650C106': (31.7,650,[.7,.5,.7],[55,40,350,40,165]),
 'TZ440D670C161': (44,670,[.7,.5,.7],[85,40,380,40,125]),
 'TZ440D760C166': (44,770,[.75,.6,.75],[90,40,470,40,130]),
 'TL317T635C112': (31.7,635,[.6,.4,.6],[50,40,370,40,135]),
 'TL317T650C120': (31.7,650,[.75,.45,.75],[100,40,345,40,125]),
 'TL350D650C176': (35,650,[.65,.45,.65],[60,40,385,40,125]),
 'TL380D670C177': (38,670,[.65,.45,.65],[40,40,430,40,120]),
 'TL440D670C171': (44,670,[.6,.45,.6],[70,40,380,40,140]),
 'TX330S650C093': (33,650,[.65,.45,.65],[100,40,260,40,210]),
 'TY317S650C111': (31.7,650,[.9,.7,.9],[65,40,330,40,175]),
 'TY350S650C112': (35,650,[.9,.7,.9],[110,40,220,40,240]),
 'TX286S635C105': (28.6,635,[.8,.6],[145,40,450]),
 'TX317S650C106': (31.7,650,[.7,.5],[150,40,460]),
 'TZ286S635C107': (28.6,635,[.8,.6],[145,40,450]),
 'TZ317S635C108': (31.7,635,[.8,.6],[145,40,450]),
 'TL317S635C110': (31.7,635,[.8,.5],[145,40,450]),
 'TY317S620C113': (31.7,620,[.9,.7],[130,40,450]),
 'TX328S550C094': ([32.8,33.6],550,[.75,.55,.9],[245,40,145,40,80]),
 'TX328S635C095': ([32.8,33.6],635,[.75,.55,.9],[160,40,315,40,80]),
 'TZ286S640C096': ([28.6,29.8],640,[.8,.6,1.2],[245,40,220,40,95]),
 'TZ328S560C098': ([32.8,33.6],560,[.7,.5,.9],[160,40,240,40,80]),
 'TZ286S550C101': ([28.6,29.8],550,[.8,.6,1.2],[245,40,150,40,75]),
 'TL286S520C103': ([28.6,29.4],520,[.8,.6,1],[140,40,220,40,80]),
 'TL286S635C104': ([28.6,29.4],635,[.8,.6,1],[170,40,305,40,80]),
 'TY350T600S127': ([35,28.6],600,[.9,.7,.9],[110,40,220,40,190]),
 'TY400T600S128': ([40,35],600,[.9,.7,.9],[110,40,330,40,80]),
 'TY400D650C188': (40,650,[.9,.7,.9],[110,40,330,40,130]),
 'TY440D670C183': (44,670,[.9,.7,.9],[110,40,330,40,150]),
 'TY500D670C187': (50,670,[.9,.7,.9],[110,40,330,40,150]),
}
# head tubes: (OD, length, wall)
REF_HT = {'TL460H600C044':(46,600,1.1),'TL560H600C045':(56,600,1.0),'TL560H250S059':([56,46],250,1.0),
 'TX460H600C040':(46,600,1.1),'TX560H250S058':([56,46],250,1.0),'TZ360H600C043':(36,600,1.1),
 'TY464H600C054':(46.4,600,1.2),'TY560H250S060':([56,46],250,1.2)}
# stays: code -> (OD, oval, length, wall tuple, cone_len, cone_tip, butted_L1)
REF_STAY = {
 'TL240C410S172':(24,[16,30],410,(.7,.5),80,13.2,130),
 'TL222C500S161':(22.2,[26.5,17],500,(.75,),60,16,None),
 'TL170V560S127':(17,None,560,(.5,),85,11.8,None),
 'TX240C500S150':(24,[28.5,18],500,(.7,),250,13.6,None),
 'TX222C500S151':(22.2,[26.5,17],500,(.75,),70,14.5,None),
 'TX160V560S114':(16,None,560,(.5,),260,12.5,None),
 'TZ240C425S176':(24,[16,30],425,(.8,.6),290,12.5,150),
 'TZ240C500S158':(24,[31,15],500,(.9,),280,12.5,None),
 'TZ222C500S154':(22.2,[26.5,17],500,(.75,),160,16,None),
 'TZ160V560S116':(16,None,560,(.7,),260,12.5,None),
 'TZ190V560S117':(19,None,560,(.6,),290,12.5,None),
 'TY240C500S166':(24,None,500,(.9,),120,16,None),
 'TY240C500S175':(24,[17,30],500,(.9,),120,16,None),
 'TY190V560S129':(19,None,560,(.75,),200,12.5,None),
 'TY160V560C135':(16,None,560,(.75,),None,None,None),
}

def main(path):
    d = yaml.safe_load(open(path))
    rows = d['columbus_tubes']['tubes'] + d['titanium_tubes']['tubes']
    n_ok = n_bad = 0
    seen=set()
    for r in rows:
        code = r['id'].replace('BM-COL-','')
        seen.add(code)
        issues = []
        if code in REF_BUTT:
            od,L,w,b = REF_BUTT[code]
            if r['od'] != od: issues.append(f"od {r['od']} vs {od}")
            if r['length'] != L: issues.append(f"length {r['length']} vs {L}")
            if 'wall' in r and r['wall'] != w: issues.append(f"wall {r['wall']} vs {w}")
            if r['butt_profile'] != b: issues.append(f"butt {r['butt_profile']} vs {b}")
            if sum(b) != L: issues.append(f"REF butt sum {sum(b)} != length {L}")
            if sum(r['butt_profile']) != r['length']: issues.append("author butt sum != length")
        elif code in REF_HT:
            od,L,w = REF_HT[code]
            if r['od']!=od: issues.append(f"od {r['od']} vs {od}")
            if r['length']!=L: issues.append(f"length {r['length']} vs {L}")
            if r.get('wall_uniform')!=w: issues.append(f"wall {r.get('wall_uniform')} vs {w}")
        elif code in REF_STAY:
            od,ov,L,w,cl,ct,bl = REF_STAY[code]
            if r['od']!=od: issues.append(f"od {r['od']} vs {od}")
            if r['length']!=L: issues.append(f"length {r['length']} vs {L}")
            aw = r.get('wall_uniform')
            if aw is not None:
                if (aw,)!=w: issues.append(f"wall {aw} vs {w}")
            else:
                if tuple(r['wall'])!=w: issues.append(f"wall {r['wall']} vs {w}")
            if r.get('oval')!=ov and not (ov is None and 'oval' not in r): issues.append(f"oval {r.get('oval')} vs {ov}")
            if r.get('cone_length')!=cl: issues.append(f"cone {r.get('cone_length')} vs {cl}")
            if r.get('cone_tip_od')!=ct: issues.append(f"tip {r.get('cone_tip_od')} vs {ct}")
            if r.get('butted_length')!=bl: issues.append(f"butted {r.get('butted_length')} vs {bl}")
        else:
            issues.append("NOT IN VERIFIER REF")
        print(("OK   " if not issues else "DIFF ")+code, "; ".join(issues))
        n_ok += not issues; n_bad += bool(issues)
    print(f"rows={len(rows)} ok={n_ok} diff={n_bad}")
    # tubeset row matches
    ref_all = set(REF_BUTT)|set(REF_HT)|set(REF_STAY)
    for s in d['tubesets']:
        for t in s.get('tubes',[]):
            for k in ('matches','matches_section_of'):
                m = t.get(k)
                if m:
                    c = m.replace('BM-COL-','')
                    print(f"{s['id']} {t['type']} {t['code']} {k} -> {c}: in_ref={c in ref_all}")
main(sys.argv[1])
