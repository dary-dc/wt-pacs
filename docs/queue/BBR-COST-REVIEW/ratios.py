"""BBR-COST-REVIEW: A / AB median ratios per cell and form (RANKED-LEVERS rows), void and errored visits left out."""
import json, statistics as st, sys
rows = [json.loads(l) for l in open(sys.argv[1])]
def med(form, cell, lab, f):
    v = [r[f] for r in rows if r['form'] == form and r['cell'] == cell and r['label'] == lab
         and not r.get('void') and not r.get('error') and r.get(f) is not None]
    return st.median(v) if v else None
for form in ('LOSS', 'DEEP18', 'CLEAN', 'LTE', 'DEEP103'):
    for cell in ('J1', 'J3', 'K'):
        out = []
        for f in ('fillMs', 'jumpMs'):
            a, ab = med(form, cell, 'A', f), med(form, cell, 'AB', f)
            out.append(f"{f} A {a:.0f} AB {ab:.0f} x{a/ab:.2f}")
        print(form, cell, ' | '.join(out))
