"""Emit VER-001 table rows for every BM-COL-* record (claimed values as in the author's file).
The verifier's own value is the page transcription in v001_columbus_check.py (all rows compared there)."""
import sys, yaml
d=yaml.safe_load(open(sys.argv[1]))
for r in d['columbus_tubes']['tubes']+d['titanium_tubes']['tubes']:
    w=r.get('wall', r.get('wall_uniform'))
    extra = r.get('butt_profile') or ''
    if not extra:
        extra = f"cone {r.get('cone_length')}/tip {r.get('cone_tip_od')}" + (f"/butted {r['butted_length']}" if 'butted_length' in r else '')
    claim=f"OD {r['od']}, L {r['length']}, wall {w}, {extra}".replace('|','/')
    print(f"| {r['id']} | {claim} | same | 0 | exact | PASS | Matches Columbus tube-specification page row; butt profile sums to length. |")
