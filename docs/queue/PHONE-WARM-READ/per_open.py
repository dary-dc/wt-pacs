# Per open of the phone's feel rows: decode, battery, and each scroll's held, passed and waits. Run from a checkout of claude/view-feel: python3 PATH/per_open.py
import json, sys
from statistics import median
sys.path.insert(0, 'lab/devices')
from release_read import waits, passed_by, late
rows=[json.loads(l) for l in open('docs/phone-rows/raw/round-3-feel/feel.jsonl')]
print("pair arm  dec  bat | f106: held unp long | b40: heldAtStep firstUnheld unp med long last late | paintsB painted-from(cache/wire) b40_span_ms paint_ms_med")
for r in rows:
    if r.get('kind')!='open' or r['cell']!='F': continue
    ph={p['step']:p for p in r['phases']}
    f=ph['f106']; b=ph['b40']
    wf=waits(f['steps'],f['paints']); wb=waits(b['steps'],b['paints'])
    kn=[w for w in wb if w is not None]
    held=sum(s[2] for s in b['steps'])
    firstun=next((k for k,s in enumerate(b['steps']) if not s[2]),None)
    src=[p[3] for p in b['paints']]
    span=(b['paints'][-1][1]-b['steps'][0][1]) if b['paints'] else None
    print(r['pair'],r['arm'].ljust(4),round(r['decodeMs']),r['device']['batteryC'],'|',sum(s[2] for s in f['steps']),passed_by(f['steps'],f['paints']),round(max(w for w in wf if w is not None)),'|',held,firstun,passed_by(b['steps'],b['paints']),round(median(w if w is not None else max(kn) for w in wb)),round(max(kn)),round(wb[-1] if wb[-1] is not None else max(kn)),late(wb),'|',len(b['paints']),src.count('cache'),src.count('wire'),round(span),round(median(p[2] for p in b['paints'])))
